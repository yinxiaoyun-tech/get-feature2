#!/usr/bin/env python3
"""Score assessed performance and adaptation priority in analysis.json."""

import argparse
import json
from collections import Counter
from itertools import groupby
from math import inf
from pathlib import Path

from build_report import (PERFORMANCE_SCORES, PERFORMANCE_SCORE_SCHEMA, PRIORITY_PENALTIES,
                          TRACKED_MODEL_FAMILIES, default_pr_status, evidence_links, require_text)
from collect_prs import write_json


CATEGORIES = ("feature", "performance")
EXCLUDED_STATUSES = ("已覆盖", "已合入", "暂缓追踪", "暂不追踪", "不适配")
NON_DIFFICULTY_GRADES = ("无需适配", "无法适配（原实现）")
DIFFICULTY_POINTS = {"低难度": 7, "中难度": 4, "高难度": 1, "待复核": 0}
PERFORMANCE_POINTS = {"高收益": 10, "中收益": 6, "低收益": 3, "待验证": 0,
                      "收益混合": 0, "无直接收益": 0, "负收益": 0}
SMALL_MODEL_TIERS = ((150, 10), (750, 7), (1000, 3))
WEIGHT_PERCENTAGES = {"difficulty": 60, "performance": 25, "small_model_validation": 15}


def score_pr(row, model_families=TRACKED_MODEL_FAMILIES, status_version=4):
    review = row.get("adaptation_priority", {}).get("review", {})
    priority = {"state": "excluded"}
    if review:
        priority["review"] = review
    if "operator_change" in review:
        change = review["operator_change"]
        evidence_links(change["evidence"])
        require_text(change, "reason")
    # Respect later workflow decisions, including explicit reopening.
    status = row.get("status")
    adaptation_grade = row.get("adaptation", {}).get("grade")
    if status in EXCLUDED_STATUSES:
        priority["reason"] = f"追踪状态为{status}，排除适配优先级计分和排名。"
        if adaptation_grade in NON_DIFFICULTY_GRADES:
            priority["reason"] = (
                f"适配等级为「{adaptation_grade}」，默认暂不追踪，不参与适配优先级计分和排名。"
            )
        elif status == "暂不追踪" and row["category"] not in CATEGORIES:
            priority["reason"] = "类别不属于新增特性或特性优化。"
        elif status == "暂缓追踪":
            if "operator_change" in review:
                priority["reason"] = review["operator_change"]["reason"]
            elif row.get("operator_implementations"):
                priority["reason"] = "涉及算子实现改动。"
        return priority
    if status != "待评估":
        initial = default_pr_status(row, model_families, status_version)
        if initial != "待评估":
            priority["reason"] = f"默认追踪状态为{initial}，不参与适配优先级排名。"
            return priority

    if adaptation_grade in NON_DIFFICULTY_GRADES:
        priority["reason"] = (
            f"适配等级为「{adaptation_grade}」，不参与适配优先级计分和排名。"
        )
        return priority

    difficulty = row.get("adaptation", {}).get("grade", "待复核")
    if "difficulty" in review:
        override = review["difficulty"]
        evidence_links(override["evidence"])
        require_text(override, "reason")
        difficulty = override["grade"]
        if difficulty in NON_DIFFICULTY_GRADES:
            priority["reason"] = (
                f"复核适配难度为「{difficulty}」，不参与适配优先级计分和排名。"
            )
            return priority
        if difficulty not in DIFFICULTY_POINTS:
            raise ValueError(f"invalid reviewed difficulty: {difficulty!r}")

    performance = review.get("performance")
    pr_grade = row.get("performance", {}).get("grade", "待验证")
    grade = pr_grade
    unreviewed_gain = performance is None and PERFORMANCE_POINTS.get(grade, 0) > 0
    if performance is not None:
        grade = performance["grade"]
        require_text(performance, "reason")
        evidence_links(performance["evidence"])
    elif unreviewed_gain:
        grade = "待验证"
    if grade not in PERFORMANCE_SCORES:
        raise ValueError(f"invalid performance grade: {grade!r}")

    validation = review.get("small_model_validation")
    validation_points = 0
    if validation is not None:
        total = validation["total_parameters_b"]
        if type(total) not in (int, float) or not 0 < total < inf:
            raise ValueError(f"invalid small model parameter count: {total!r}")
        require_text(validation, "model")
        require_text(validation, "result")
        evidence_links(validation["evidence"])
        validation_points = next((points for ceiling, points in SMALL_MODEL_TIERS if total <= ceiling), 0)

    points = {
        "difficulty": DIFFICULTY_POINTS[difficulty],
        "small_model_validation": validation_points,
        "performance": PERFORMANCE_POINTS[grade],
    }
    weighted = sum(points[item] * weight for item, weight in WEIGHT_PERCENTAGES.items())
    # Deduct once from the total in hundredths, independently of the Ascend review.
    penalty = PRIORITY_PENALTIES.get(pr_grade, 0)
    score = (weighted - penalty * 100) / 100
    benefit = "上游正收益尚待 Ascend 复核" if unreviewed_gain else grade
    reason = (f"适配难度「{difficulty}」{points['difficulty']} 分，"
              f"Ascend 性能「{benefit}」{points['performance']} 分，"
              f"模型验证规模 {validation_points} 分，按权重合计 {weighted / 100:g} 分。")
    if penalty:
        reason += f"PR 性能为「{pr_grade}」，总分扣 {penalty} 分，最终 {score:g} 分。"
    priority.update(state="eligible", reason=reason, difficulty_grade=difficulty,
                    performance_grade=grade, points=points, penalty=penalty, score=score)
    return priority


def rank_priorities(priorities):
    """Rank existing scores without reassessing historical performance or difficulty."""
    eligible = sorted((p for p in priorities if p["state"] == "eligible"), key=lambda p: -p["score"])
    rank = 1
    for _, group in groupby(eligible, key=lambda p: p["score"]):
        tie_count = 0
        for priority in group:
            priority["rank"] = rank
            tie_count += 1
        rank += tie_count

    counts = Counter(p["state"] for p in priorities)
    return {state: counts[state] for state in ("eligible", "pending", "excluded")}


def score_analysis(analysis):
    if analysis.get("pr_applicability_schema", {}).get("version") != 2:
        raise ValueError("priority scoring requires PR applicability schema version 2")
    workflow = analysis.get("pr_status_schema", {})
    families = workflow.get("model_families", TRACKED_MODEL_FAMILIES)
    status_version = workflow.get("version", 4)
    priorities = []
    for row in analysis["prs"]:
        try:
            if row["category"] in CATEGORIES:
                performance = row["performance"]
                performance["score"] = PERFORMANCE_SCORES[performance["grade"]]
            priority = score_pr(row, families, status_version)
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"{row['repo']}#{row['number']}: {exc}") from exc
        row["adaptation_priority"] = priority
        priorities.append(priority)

    analysis["adaptation_priority_schema"] = {
        "version": 6,
        "min_score": -max(PRIORITY_PENALTIES.values()),
        "max_score": 10,
        "pr_performance_penalties": PRIORITY_PENALTIES,
        "weights": {item: weight / 100 for item, weight in WEIGHT_PERCENTAGES.items()},
        "default_status": "待评估",
        "model_families": list(families),
        "excluded_statuses": list(EXCLUDED_STATUSES),
        "difficulty_points": DIFFICULTY_POINTS,
        "small_model_validation_tiers": [
            {"max_total_parameters_b": ceiling, "points": points} for ceiling, points in SMALL_MODEL_TIERS
        ],
        "performance_points": PERFORMANCE_POINTS,
        "counts": rank_priorities(priorities),
    }
    analysis["performance_score_schema"] = PERFORMANCE_SCORE_SCHEMA


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis", type=Path)
    args = parser.parse_args()
    try:
        analysis = json.loads(args.analysis.read_text(encoding="utf-8-sig"))
        score_analysis(analysis)
        write_json(args.analysis, analysis)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
