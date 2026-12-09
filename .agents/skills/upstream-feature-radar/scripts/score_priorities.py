#!/usr/bin/env python3
"""Score assessed performance and adaptation priority in analysis.json."""

import argparse
import json
from collections import Counter
from itertools import groupby
from math import inf
from pathlib import Path

from build_report import PERFORMANCE_SCORES, PERFORMANCE_SCORE_SCHEMA, evidence_links, require_text
from collect_prs import write_json


MODEL_FAMILIES = ("DeepSeek", "Qwen", "GLM", "Kimi", "MiniMax", "Step")
CATEGORIES = ("feature", "performance")
DIFFICULTY_POINTS = {"无需适配": 80, "低难度": 55, "中难度": 30, "高难度": 5}
PERFORMANCE_POINTS = {"高收益": 8, "中收益": 5, "低收益": 2}
SMALL_MODEL_TIERS = ((150, 12), (600, 8), (1000, 4))


def eligibility(row, review, difficulty):
    if row["category"] not in CATEGORIES:
        return "excluded", "类别不属于新增特性或特性优化。"
    if "operator_change" in review:
        change = review["operator_change"]
        evidence_links(change["evidence"])
        return "excluded", require_text(change, "reason")
    if row.get("operator_implementations") or any(
        label.startswith("算子侧：") for label in row["feature_types"]
    ):
        return "excluded", "涉及算子实现改动。"

    families = {model.partition(" /")[0].strip().casefold() for model in row["applicable_models"]}
    if not families.intersection({"通用", *(name.casefold() for name in MODEL_FAMILIES)}):
        if "待确认" in families:
            return "pending", "尚待确认是否适用于目标模型系列或模型通用路径。"
        return "excluded", "已知适用模型均在目标系列范围之外。"
    if difficulty == "无法适配（原实现）":
        return "excluded", "上游原修改无法在目标 NPU 执行。"
    if difficulty == "待复核":
        return "pending", "适配难度待复核。"
    return "eligible", "符合类别、算子及模型范围，可纳入验证或适配排序。"


def score_pr(row):
    review = row.get("adaptation_priority", {}).get("review", {})
    difficulty = row.get("adaptation", {}).get("grade")
    if difficulty != "无法适配（原实现）" and "difficulty" in review:
        override = review["difficulty"]
        evidence_links(override["evidence"])
        require_text(override, "reason")
        difficulty = override["grade"]
        if difficulty not in DIFFICULTY_POINTS:
            raise ValueError(f"invalid reviewed difficulty: {difficulty!r}")

    state, reason = eligibility(row, review, difficulty)
    priority = {"state": state, "reason": reason}
    if review:
        priority["review"] = review
    if state != "eligible":
        return priority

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

    performance = review.get("performance")
    grade = row["performance"]["grade"]
    if performance is not None:
        grade = performance["grade"]
        require_text(performance, "reason")
        evidence_links(performance["evidence"])
    elif grade in PERFORMANCE_POINTS:
        raise ValueError("positive upstream performance requires a target applicability review")
    if grade not in PERFORMANCE_SCORES:
        raise ValueError(f"invalid performance grade: {grade!r}")

    points = {
        "difficulty": DIFFICULTY_POINTS[difficulty],
        "small_model_validation": validation_points,
        "performance": PERFORMANCE_POINTS.get(grade, 0),
    }
    priority.update(difficulty_grade=difficulty, performance_grade=grade, points=points, score=sum(points.values()))
    return priority


def score_analysis(analysis):
    if analysis.get("pr_applicability_schema", {}).get("version") != 2:
        raise ValueError("priority scoring requires PR applicability schema version 2")
    priorities = []
    for row in analysis["prs"]:
        try:
            if row["category"] in CATEGORIES:
                performance = row["performance"]
                performance["score"] = PERFORMANCE_SCORES[performance["grade"]]
            priority = score_pr(row)
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"{row['repo']}#{row['number']}: {exc}") from exc
        row["adaptation_priority"] = priority
        priorities.append(priority)

    eligible = sorted((p for p in priorities if p["state"] == "eligible"), key=lambda p: -p["score"])
    rank = 1
    for _, group in groupby(eligible, key=lambda p: p["score"]):
        tie_count = 0
        for priority in group:
            priority["rank"] = rank
            tie_count += 1
        rank += tie_count

    counts = Counter(p["state"] for p in priorities)
    analysis["adaptation_priority_schema"] = {
        "version": 3,
        "categories": list(CATEGORIES),
        "model_families": list(MODEL_FAMILIES),
        "include_general_models": True,
        "exclude_operator_changes": True,
        "difficulty_points": DIFFICULTY_POINTS,
        "small_model_validation_tiers": [
            {"max_total_parameters_b": ceiling, "points": points} for ceiling, points in SMALL_MODEL_TIERS
        ],
        "performance_points": PERFORMANCE_POINTS,
        "counts": {state: counts[state] for state in ("eligible", "pending", "excluded")},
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
