"""Exercise the status refresh workflow with synthetic reports and offline GitHub responses."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".agents/skills/upstream-feature-radar/scripts"))
import refresh_status as refresh
from build_report import PR_STATUSES
from score_priorities import score_analysis

A, V, MERGE = "a" * 40, "b" * 40, "c" * 40
SGLANG = "sgl-project/sglang"
TIME = "2020-01-01T00:00:00+08:00"
PROOF = [{"label": "原评估", "url": "https://example.org/source"}]


def candidate(repo, number, status="待评估"):
    return dict(
        repo=repo, number=number, status=status, category="performance", reason="降低调度开销",
        status_reason="原结论", status_updated_at=TIME, owner="测试人员",
        blockers=[dict(owner=None, description="需验证", resolution_condition="测试通过")],
        adaptation_prs=[], adaptation_record=["原验证计划"],
        status_history=[{"from": None, "to": status, "at": TIME, "reason": "原结论", "evidence": []}],
        applicable_models=["通用"], applicable_platforms=["通用"], feature_types=["框架侧：调度 / 批处理"],
        applicability_notes=dict(platforms="通用", models="通用"), applicability_evidence=PROOF,
        paired_vllm_contains_merge_commit=False, adaptation=dict(grade="中难度", reason="旧版缺少接口"),
        performance=dict(grade="中收益", assessment="原评估", ascend_assessment="需验证",
                         summary="原性能", evidence=PROOF),
        adaptation_priority=dict(review=dict(performance=dict(grade="中收益", reason="原判断", evidence=PROOF))),
    )


def archive(folder, rows):
    analysis = dict(pr_status_schema=dict(version=4, values=list(PR_STATUSES), model_families=["Qwen"]),
                    pr_applicability_schema=dict(version=2, platform_values=["通用"]),
                    baseline=dict(ascend_main_sha="d" * 40, paired_vllm_sha="e" * 40), prs=rows)
    score_analysis(analysis)
    capture = {"repositories": [
        dict(repo=row["repo"], prs=[dict(repo=row["repo"], number=row["number"], merge_sha=MERGE)])
        for row in rows
    ]}
    refresh.write_json(folder / "capture.json", capture)
    refresh.write_json(folder / "analysis.json", analysis)
    return folder / "analysis.json"


class RefreshTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "reports"
        self.plan = self.root.parent / "review.json"
        self.first = archive(self.root / "day", [candidate(refresh.VLLM, 1), candidate(refresh.VLLM, 2),
                                                 candidate(refresh.VLLM, 3, "评估中")])
        self.other = archive(self.root / "nested" / "day", [candidate(SGLANG, 1), candidate(refresh.VLLM, 1)])
        self.before = self.contents()
        self.base = MERGE
        for function in (refresh.check_ancestry, refresh.source_files):
            self.addCleanup(function.cache_clear)
        with patch.object(refresh, "get_json", side_effect=self.github), patch.object(
                refresh, "get_bytes", return_value=(V + "\n").encode()) as raw:
            refresh.prepare(self.root, self.plan)
            raw.assert_called_once_with(f"https://raw.githubusercontent.com/{refresh.ASCEND}/{A}/{refresh.PAIR_FILE}")
        self.data = refresh.read_json(self.plan)
        self.reviews = self.data["reviews"]
        self.assertEqual(len(self.reviews), 4)
        for key, entry in self.reviews.items():
            if key.endswith("#2"):
                entry.update(decision="保留", reason="仅支持部分场景")
            else:
                repo = refresh.ASCEND if SGLANG in key else refresh.VLLM
                entry.update(decision="等价已覆盖" if SGLANG in key else "上游已覆盖",
                             reason="调度入口已接通 NPU", verification="静态分析",
                             files=[dict(repo=repo, path="scheduler.py")])

    def github(self, path, **kwargs):
        if path == f"/repos/{refresh.ASCEND}/commits/main":
            return {"sha": A}
        if path == f"/repos/{refresh.VLLM}/compare/{MERGE}...{V}":
            return {"merge_base_commit": {"sha": self.base}}
        if path in (f"/repos/{refresh.ASCEND}/git/trees/{A}", f"/repos/{refresh.VLLM}/git/trees/{V}"):
            return {"tree": [{"type": "blob", "path": path} for path in
                             ("scheduler.py", "README.md", "tests/test_scheduler.py")]}
        self.fail(path)

    def contents(self):
        return {path: path.read_bytes() for path in self.root.rglob("*.json")}

    def review(self, apply=True):
        refresh.write_json(self.plan, self.data)
        with patch.object(refresh, "get_json", side_effect=self.github), patch.object(
                refresh, "get_bytes", return_value=V.encode()):
            refresh.review_plan(self.root, self.plan, apply=apply)

    def test_preview_apply_and_repeat(self):
        self.review(apply=False)
        self.assertEqual(self.before, self.contents())
        before = refresh.read_json(self.first)
        self.review()
        after = refresh.read_json(self.first)
        self.assertEqual(before["baseline"], after["baseline"])
        row, kept, other = after["prs"]
        original = before["prs"][0]
        for key in ("owner", "blockers", "adaptation_prs", "paired_vllm_contains_merge_commit",
                    "adaptation", "performance", "reason"):
            self.assertEqual(row[key], original[key])
        self.assertEqual(row["status"], "已覆盖")
        self.assertEqual(row["status_history"][:-1], original["status_history"])
        event = row["status_history"][-1]
        self.assertEqual(event["review_snapshot"], self.data["snapshot"])
        self.assertEqual(event["from"], "待评估")
        self.assertIn(A, event["evidence"][0]["url"])
        self.assertIn(V, event["evidence"][-1]["url"])
        self.assertEqual(row["adaptation_record"][0], "原验证计划")
        self.assertIn(f"[状态刷新] {event['at']} 待评估 → 已覆盖", row["adaptation_record"][1])
        self.assertEqual(row["adaptation_priority"]["state"], "excluded")
        self.assertEqual(row["adaptation_priority"]["review"], original["adaptation_priority"]["review"])
        self.assertEqual(after["adaptation_priority_schema"]["counts"]["excluded"], 1)
        self.assertEqual(kept, before["prs"][1])
        self.assertEqual(other, before["prs"][2])
        self.assertEqual([r["status"] for r in refresh.read_json(self.other)["prs"]], ["已覆盖"] * 2)
        for path, content in self.before.items():
            if path.name == "capture.json":
                self.assertEqual(path.read_bytes(), content)
        once = self.contents()
        with self.assertRaisesRegex(ValueError, "清单"):
            self.review()
        self.assertEqual(self.contents(), once)
        self.assertEqual(len(refresh.inventory(self.root)[1]), 1)

    def test_bad_evidence_in_last_archive_prevents_all_writes(self):
        entry = self.reviews[f"nested/day::{SGLANG}#1"]
        for invalid in (dict(files=[]), dict(files=[dict(repo=refresh.ASCEND, path="missing.py")]),
                        dict(files=[dict(repo=refresh.ASCEND, path="README.md"),
                                    dict(repo=refresh.ASCEND, path="tests/test_scheduler.py")]),
                        dict(decision="上游已覆盖"), dict(decision=None), dict(verification=None)):
            saved = entry.copy()
            entry.update(invalid)
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.review()
            self.assertEqual(self.contents(), self.before)
            entry.update(saved)

    def test_keep_all_does_not_rewrite_reports(self):
        for entry in self.reviews.values():
            entry.update(decision="保留", reason="证据不足")
        self.review()
        self.assertEqual(self.contents(), self.before)

    def test_stale_or_incomplete_review(self):
        self.data["snapshot"]["ascend_main_sha"] = "f" * 40
        with self.assertRaisesRegex(ValueError, "快照"):
            self.review()
        self.data["snapshot"]["ascend_main_sha"] = A
        key, item = self.reviews.popitem()
        with self.assertRaisesRegex(ValueError, "清单"):
            self.review()
        self.reviews[key] = item
        item["merge_sha"] = "f" * 40
        with self.assertRaisesRegex(ValueError, "依据"):
            self.review()
        self.assertEqual(self.contents(), self.before)

    def test_ancestor_required_for_upstream(self):
        self.base = "f" * 40
        with self.assertRaisesRegex(ValueError, "未包含"):
            self.review()
        self.assertEqual(self.contents(), self.before)

    def test_concurrent_edit_is_not_overwritten(self):
        original = refresh.source_files

        def edit_while_checking(*args):
            analysis = refresh.read_json(self.other)
            analysis["baseline"]["description"] = "并发编辑"
            refresh.write_json(self.other, analysis)
            return original(*args)

        with patch.object(refresh, "source_files", side_effect=edit_while_checking):
            with self.assertRaisesRegex(ValueError, "复核期间"):
                self.review()
        self.assertEqual(self.first.read_bytes(), self.before[self.first])
        self.assertEqual(refresh.read_json(self.other)["baseline"]["description"], "并发编辑")
