"""Workflow eligibility, evidence and ranking for adaptation priority v6."""
import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".agents/skills/upstream-feature-radar/scripts"))
from build_report import PERFORMANCE_SCORES, default_pr_status
from score_priorities import score_analysis, score_pr


def candidate(number=1, difficulty="中难度", grade="待验证"):
    return dict(repo="vllm-project/vllm", number=number, category="performance", status="待评估",
                feature_types=["框架侧：调度 / 批处理"], applicable_models=["Llama / Llama-4"],
                adaptation=dict(grade=difficulty), performance=dict(grade=grade))


class PriorityTests(unittest.TestCase):
    def test_all_grades_are_ranked_and_upstream_scores_are_independent(self):
        rows = [candidate(n, difficulty, grade) for n, (difficulty, grade) in enumerate(
            ((d, g) for d in ("待复核", "低难度") for g in PERFORMANCE_SCORES), 1)]
        report = dict(pr_applicability_schema=dict(version=2), prs=rows)
        score_analysis(report)
        self.assertEqual(report["adaptation_priority_schema"]["counts"],
                         dict(eligible=len(rows), pending=0, excluded=0))
        for row in rows:
            priority = row["adaptation_priority"]
            easy = row["adaptation"]["grade"] == "低难度"
            penalized = row["performance"]["grade"] in ("无直接收益", "负收益")
            expected = (-2.8 if easy else -7) if penalized else (4.2 if easy else 0)
            self.assertEqual(priority["penalty"], 7 if penalized else 0)
            self.assertEqual(priority["score"], expected)
            self.assertEqual(priority["rank"], {4.2: 1, 0: 6, -2.8: 11, -7: 13}[expected])
            self.assertEqual(row["performance"]["score"], PERFORMANCE_SCORES[row["performance"]["grade"]])
        snapshot = deepcopy(report)
        score_analysis(report)
        self.assertEqual(report, snapshot)

    def test_deduct_once_from_total_using_pr_grade_only(self):
        proof = [dict(label="评测", url="https://example.org/test")]
        for upstream, target, expected in (
                ("无直接收益", "无直接收益", -3.1), ("负收益", "待验证", -3.1),
                ("高收益", "无直接收益", 3.9), ("收益混合", "负收益", 3.9)):
            with self.subTest(upstream=upstream, target=target):
                row = candidate(difficulty="中难度", grade=upstream)
                row["adaptation_priority"] = dict(review=dict(
                    performance=dict(grade=target, reason="复核", evidence=proof),
                    small_model_validation=dict(model="Qwen", total_parameters_b=7,
                                                result="通过", evidence=proof)))
                self.assertEqual(score_pr(row)["score"], expected)

    def test_workflow_defaults_and_later_decisions(self):
        row = candidate()
        del row["status"]
        self.assertEqual(score_pr(row)["state"], "eligible")  # framework, outside model families
        row["feature_types"] = ["模型侧：Attention / GQA"]
        self.assertEqual(score_pr(row)["state"], "excluded")
        self.assertEqual(score_pr(row, ["Llama"])["state"], "eligible")
        row["applicable_models"] = ["待确认"]
        self.assertEqual(score_pr(row)["state"], "eligible")
        row["operator_implementations"] = [dict(language="Triton")]
        self.assertEqual(score_pr(row)["state"], "excluded")
        del row["operator_implementations"]
        for status in ("已覆盖", "已合入", "暂缓追踪", "暂不追踪", "不适配"):
            row["status"] = status
            self.assertEqual(score_pr(row)["state"], "excluded")
        row["status"] = "待评估"
        self.assertEqual(score_pr(row)["state"], "eligible")

    def test_no_adaptation_is_excluded_from_priority(self):
        row = candidate(difficulty="无需适配")
        del row["status"]
        self.assertEqual(score_pr(row)["state"], "excluded")
        row["status"] = "待评估"
        self.assertEqual(score_pr(row)["state"], "excluded")
        row["status"] = "暂不追踪"
        priority = score_pr(row)
        self.assertEqual(priority["state"], "excluded")
        self.assertIn("无需适配", priority["reason"])
        proof = [dict(label="评测", url="https://example.org/test")]
        row["adaptation"]["grade"] = "中难度"
        row["status"] = "待评估"
        row["adaptation_priority"] = dict(review=dict(
            difficulty=dict(grade="无需适配", reason="复核", evidence=proof)))
        self.assertEqual(score_pr(row)["state"], "excluded")

    def test_unadaptable_is_excluded_from_priority(self):
        row = candidate(difficulty="无法适配（原实现）")
        del row["status"]
        self.assertEqual(score_pr(row)["state"], "excluded")
        row["status"] = "待评估"
        self.assertEqual(score_pr(row)["state"], "excluded")
        row["status"] = "暂不追踪"
        priority = score_pr(row)
        self.assertEqual(priority["state"], "excluded")
        self.assertIn("无法适配（原实现）", priority["reason"])
        proof = [dict(label="评测", url="https://example.org/test")]
        row["adaptation"]["grade"] = "中难度"
        row["status"] = "待评估"
        row["adaptation_priority"] = dict(review=dict(
            difficulty=dict(grade="无法适配（原实现）", reason="复核", evidence=proof)))
        self.assertEqual(score_pr(row)["state"], "excluded")

    def test_non_difficulty_grades_default_to_not_tracked(self):
        for grade in ("无需适配", "无法适配（原实现）"):
            with self.subTest(grade=grade):
                self.assertEqual(default_pr_status(candidate(difficulty=grade)), "暂不追踪")

    def test_target_evidence_and_closure(self):
        row = candidate(grade="高收益")
        self.assertEqual(score_pr(row)["performance_grade"], "待验证")
        proof = [dict(label="评测", url="https://example.org/test")]
        review = dict(performance=dict(grade="中收益", reason="同路径对照", evidence=proof),
                      small_model_validation=dict(model="Qwen", total_parameters_b=150,
                                                  result="通过", evidence=proof))
        row["adaptation_priority"] = dict(review=review)
        report = dict(pr_applicability_schema=dict(version=2), prs=[row])
        score_analysis(report)
        self.assertEqual(row["adaptation_priority"]["score"], 5.4)
        row["status"] = "已覆盖"
        score_analysis(report)
        self.assertEqual(row["adaptation_priority"]["review"], review)
        self.assertNotIn("rank", row["adaptation_priority"])
        self.assertNotIn("score", row["adaptation_priority"])
        self.assertEqual(row["performance"]["score"], 100)
