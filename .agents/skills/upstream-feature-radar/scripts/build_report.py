#!/usr/bin/env python3
"""Validate PR assessment coverage and render a Chinese Markdown report."""

import argparse
import json
import sys
from collections import Counter
from datetime import datetime
from math import inf
from pathlib import Path

from collect_prs import write_atomic, write_json

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tracking/lib"))
from project_status import apply_project_status_flags, load_closed_snapshot
from protocol import Problem

CATEGORIES = {
    "feature": "特性", "performance": "特性优化", "bugfix": "修复",
    "maintenance": "维护", "refactor": "重构", "removal": "移除", "uncertain": "待复核",
}
CHOICES = {
    "support": ("已支持", "部分支持", "未发现支持", "无法确认"),
    "integration": (
        "已有等价能力", "随上游版本接入", "小范围适配", "较大改造", "目标基线不可用", "证据不足",
    ),
    "verification": ("静态分析", "已有测试证据", "目标环境实测"),
}
FEATURE_FIELDS = ("name", "value", "assessment", "blocker", "next_step")
ADAPTATION_GRADES = (
    "低难度", "中难度", "高难度", "待复核", "无需适配", "无法适配（原实现）",
)
PERFORMANCE_SCORES = {
    "高收益": 100, "中收益": 75, "低收益": 50, "收益混合": 25,
    "负收益": 0, "待验证": None, "无直接收益": 10,
}
PERFORMANCE_GRADES = tuple(PERFORMANCE_SCORES)
PERFORMANCE_SCORE_SCHEMA = {"version": 1, "grade_scores": PERFORMANCE_SCORES}
PRIORITY_PENALTIES = {"无直接收益": 7, "负收益": 7}
PERFORMANCE_METRICS = {
    "ttft": "TTFT",
    "tpot": "TPOT",
    "tps_per_device": "TPS（每卡每秒 Token 数）",
    "memory": "显存/内存占用",
}
PERFORMANCE_SOURCES = ("上游实测", "目标环境实测")
PLATFORM_VALUES = (
    "通用", "NVIDIA-GPU", "AMD-GPU", "Huawei-NPU", "Google-TPU", "Intel-GPU", "CPU",
    "T-HEAD-PPU", "Cambricon-MLU", "MooreThreads-GPU", "待确认",
)
LEGACY_PR_STATUSES = ("暂不追踪", "无法适配", "追踪中")
WORKFLOW_PR_STATUSES_V2 = (
    "待评估", "待适配", "适配中", "验证中", "待合入", "已合入", "已覆盖", "暂不追踪", "不适配",
)
WORKFLOW_PR_STATUSES_V3 = (*WORKFLOW_PR_STATUSES_V2, "暂缓追踪")
PR_STATUSES = ("待评估", "评估中", *WORKFLOW_PR_STATUSES_V3[1:])
STATUS_VALUES_BY_VERSION = {
    1: LEGACY_PR_STATUSES,
    2: WORKFLOW_PR_STATUSES_V2,
    3: WORKFLOW_PR_STATUSES_V3,
    4: PR_STATUSES,
}
TRACKED_MODEL_FAMILIES = ("DeepSeek", "Qwen", "GLM", "Kimi", "MiniMax")
MODEL_SCOPE_VALUES = ("通用", "待确认")


def require_text(row, field):
    value = row.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"missing text field: {field}")
    return value


def evidence_links(links):
    if not isinstance(links, list) or not links:
        raise ValueError("at least one evidence link is required")
    rendered = []
    for link in links:
        if not isinstance(link, dict):
            raise ValueError("evidence links must be objects")
        label = require_text(link, "label").replace("[", r"\[").replace("]", r"\]")
        url = require_text(link, "url")
        if not url.startswith("https://") or any(c in url for c in "<>\r\n"):
            raise ValueError(f"invalid evidence URL: {url!r}")
        rendered.append(f"[{label}](<{url}>)")
    return "、".join(rendered)


def text_list(value, field):
    if not isinstance(value, list) or not value or any(
        not isinstance(item, str) or not item.strip() for item in value
    ):
        raise ValueError(f"expected a nonempty text list: {field}")
    if len(value) != len(set(value)):
        raise ValueError(f"duplicated values: {field}")
    return value


def validate_feature_types(row, key, strict):
    types = text_list(row.get("feature_types"), f"feature_types for {key}")
    if any(not value.startswith(("框架侧：", "模型侧：", "算子侧："))
           or not value.split("：", 1)[1].strip() for value in types):
        raise ValueError(f"invalid feature_types for {key}")
    if not strict:
        return
    if len(types) > 2:
        raise ValueError(f"expected one main and at most one secondary type for {key}")
    for value in types:
        side, path = value.split("：", 1)
        parts = path.split(" / ")
        if len(parts) != 2 or not all(part.strip() for part in parts):
            raise ValueError(f"expected category / subcategory for {key}")
        main_type, subcategory = parts
        if (side, main_type) in (("模型侧", "Attention"), ("算子侧", "Attention计算")):
            forbidden = {"Prefill", "Decode", "Verify", "FlashInfer", "CAKE",
                         "Attention", "稀疏Attention", "线性Attention", "混合Attention"}
            if any(name.strip() in forbidden for name in subcategory.split("、")):
                raise ValueError(f"use concrete attention types for {key}")
    is_operator = any(value.startswith("算子侧：") for value in types)
    implementations = row.get("operator_implementations", [])
    if not isinstance(implementations, list) or bool(implementations) != is_operator:
        raise ValueError(f"operator implementations must match operator classification for {key}")
    for implementation in implementations:
        if not isinstance(implementation, dict):
            raise ValueError(f"invalid operator implementation for {key}")
        for field in ("language", "target", "scope"):
            require_text(implementation, field)
        evidence_links(implementation.get("evidence"))


def default_pr_status(row, model_families=TRACKED_MODEL_FAMILIES, status_version=4, *, applicability_version=2):
    adaptation = row.get("adaptation", {})
    if status_version == 1 and isinstance(adaptation, dict) and str(
        adaptation.get("grade", "")
    ).startswith("无法适配"):
        return "无法适配"
    grade = adaptation.get("grade") if isinstance(adaptation, dict) else None
    if grade in ("无需适配", "无法适配（原实现）"):
        return "暂不追踪"
    if status_version >= 3:
        review = row.get("adaptation_priority", {}).get("review", {})
        if row.get("operator_implementations") or review.get("operator_change"):
            return "暂缓追踪"
    if row["category"] not in ("feature", "performance"):
        return "暂不追踪"
    types, models = row["feature_types"], row["applicable_models"]
    pure_model = bool(types) and all(value.startswith("模型侧：") for value in types)
    families = tuple(value.casefold() for value in model_families)
    if applicability_version == 2:
        outside_models = all(
            value not in MODEL_SCOPE_VALUES and value.split(" / ", 1)[0].casefold() not in families
            for value in models
        )
    else:
        outside_models = all(
            value not in MODEL_SCOPE_VALUES and not value.casefold().startswith(families)
            for value in models
        )
    return "暂不追踪" if pure_model and models and outside_models else (
        "追踪中" if status_version == 1 else "待评估"
    )


def status_timestamp(value, field):
    if not isinstance(value, str) or "T" not in value:
        raise ValueError(f"expected ISO 8601 timestamp: {field}")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"invalid timestamp: {field}") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"timestamp must include timezone: {field}")
    return parsed


def validate_owner(row):
    if "owner" not in row or (
        row["owner"] is not None and (not isinstance(row["owner"], str) or not row["owner"].strip())
    ):
        raise ValueError("owner must be a nonempty string or null")


def validate_status_workflow(row, key, statuses):
    reason = require_text(row, "status_reason")
    updated_at = status_timestamp(row.get("status_updated_at"), "status_updated_at")
    validate_owner(row)
    for field in ("adaptation_prs", "blockers", "status_history"):
        if not isinstance(row.get(field), list):
            raise ValueError(f"expected {field} list for {key}")
    for pr in row["adaptation_prs"]:
        evidence_links([pr])
        if pr.get("state") not in ("open", "closed", "merged"):
            raise ValueError(f"invalid adaptation PR state for {key}")
        if pr["state"] == "merged":
            require_text(pr, "merge_commit")
    for blocker in row["blockers"]:
        if not isinstance(blocker, dict):
            raise ValueError(f"invalid blocker for {key}")
        require_text(blocker, "description")
        require_text(blocker, "resolution_condition")
        validate_owner(blocker)
    history = row["status_history"]
    if not history:
        raise ValueError(f"status_history must include initialization for {key}")
    previous = None
    previous_at = None
    for index, entry in enumerate(history):
        if not isinstance(entry, dict) or "from" not in entry:
            raise ValueError(f"invalid status history entry for {key}")
        if entry.get("to") not in statuses:
            raise ValueError(f"invalid history status for {key}")
        if index == 0:
            if entry["from"] is not None and entry["from"] not in LEGACY_PR_STATUSES:
                raise ValueError(f"history must start with initialization or legacy migration for {key}")
        elif entry["from"] != previous:
            raise ValueError(f"discontinuous status history for {key}")
        at = status_timestamp(entry.get("at"), "status_history.at")
        if previous_at is not None and at < previous_at:
            raise ValueError(f"status history must be chronological for {key}")
        require_text(entry, "reason")
        if not isinstance(entry.get("evidence"), list):
            raise ValueError(f"expected history evidence list for {key}")
        if entry["evidence"]:
            evidence_links(entry["evidence"])
        previous, previous_at = entry["to"], at
    if (previous != row["status"] or previous_at != updated_at
            or history[-1]["reason"] != reason):
        raise ValueError(f"current status differs from latest history for {key}")
    if row["status"] in ("已合入", "已覆盖") and not history[-1]["evidence"]:
        raise ValueError(f"completed status requires evidence for {key}")
    if row["status"] == "已合入" and not any(
        pr["state"] == "merged" for pr in row["adaptation_prs"]
    ):
        raise ValueError(f"merged status requires a merged adaptation PR for {key}")
    if row["status"] == "待合入" and not any(
        pr["state"] == "open" for pr in row["adaptation_prs"]
    ):
        raise ValueError(f"pending merge requires an open adaptation PR for {key}")


def metadata_contract(analysis):
    schemas = ("pr_applicability_schema", "pr_status_schema")
    fields = ("applicable_platforms", "applicable_models", "applicability_notes",
              "applicability_evidence", "status", "status_reason", "status_updated_at", "owner",
              "adaptation_prs", "blockers", "status_history")
    enabled = any(name in analysis for name in schemas) or any(
        any(field in row for field in fields) for row in analysis["prs"]
    )
    if not enabled:
        return None
    for name, versions in zip(schemas, ((1, 2), STATUS_VALUES_BY_VERSION)):
        schema = analysis.get(name)
        if not isinstance(schema, dict) or schema.get("version") not in versions:
            raise ValueError(f"unsupported or missing {name}.version; expected one of {tuple(versions)}")
    applicability_schema = analysis[schemas[0]]
    platforms = text_list(applicability_schema.get("platform_values"), "platform_values")
    if any(value not in PLATFORM_VALUES for value in platforms):
        raise ValueError("use canonical vendor-hardware platform values")
    status_schema = analysis[schemas[1]]
    status_version = status_schema["version"]
    statuses = STATUS_VALUES_BY_VERSION[status_version]
    if set(text_list(status_schema.get("values"), "status values")) != set(statuses):
        raise ValueError("invalid status values")
    families = text_list(status_schema.get("model_families"), "model_families")
    if len({value.casefold() for value in families}) != len(families):
        raise ValueError("duplicated model families")
    return platforms, families, status_version, applicability_schema["version"]


def validate_pr_metadata(row, key, contract):
    platforms, families, status_version, applicability_version = contract
    validate_feature_types(row, key, strict=True)
    values = text_list(row.get("applicable_platforms"), f"applicable_platforms for {key}")
    if any(value not in platforms for value in values):
        raise ValueError(f"invalid applicable_platforms for {key}")
    models = text_list(row.get("applicable_models"), f"applicable_models for {key}")
    if applicability_version == 2:
        for value in models:
            parts = value.split(" / ")
            if len(parts) > 2 or any(
                not part or part != part.strip() or " /" in part or "/ " in part for part in parts
            ):
                raise ValueError(f"expected model family or family / model for {key}: {value!r}")
            if len(parts) == 2:
                family, model = parts
                if family in MODEL_SCOPE_VALUES or model in MODEL_SCOPE_VALUES or family.casefold() == model.casefold():
                    raise ValueError(f"invalid model family / model for {key}: {value!r}")
    notes = row.get("applicability_notes")
    if not isinstance(notes, dict):
        raise ValueError(f"missing applicability_notes for {key}")
    for field in ("platforms", "models"):
        require_text(notes, field)
    evidence_links(row.get("applicability_evidence"))
    status = require_text(row, "status")
    if (status_version >= 2 and isinstance(row.get("adaptation"), dict)
            and row["adaptation"].get("grade") in ("无需适配", "无法适配（原实现）")
            and status != "暂不追踪"):
        raise ValueError(f"无需适配或无法适配（原实现） PR 必须为暂不追踪状态: {key}")
    if status_version == 1:
        expected = default_pr_status(row, families, status_version=1, applicability_version=applicability_version)
        if status not in LEGACY_PR_STATUSES or status != expected:
            raise ValueError(f"invalid status for {key}: expected {expected!r}, got {status!r}")
    else:
        statuses = STATUS_VALUES_BY_VERSION[status_version]
        if status not in statuses:
            raise ValueError(f"invalid workflow status for {key}: {status!r}")
        validate_status_workflow(row, key, statuses)


def improvement_percentage(metric, comparison):
    throughput = metric == "tps_per_device"
    if "improvement_pct" in comparison:
        if {"baseline", "current", "unit"} & comparison.keys():
            raise ValueError(f"{metric} needs either raw values or a reported percentage")
        change = comparison["improvement_pct"]
    else:
        baseline = comparison.get("baseline")
        current = comparison.get("current")
        if (type(baseline) not in (int, float) or not 0 < baseline < inf
                or type(current) not in (int, float) or not 0 <= current < inf):
            raise ValueError(f"{metric} needs a positive baseline and a nonnegative current value")
        unit = require_text(comparison, "unit")
        if throughput and unit != "tok/s/卡":
            raise ValueError("TPS values must use tok/s/卡")
        change = (current / baseline - 1) * 100
        if not throughput:
            change = -change
    if (type(change) not in (int, float) or not -inf < change < inf
            or (throughput and change < -100) or (not throughput and change > 100)):
        raise ValueError(f"invalid improvement percentage for {metric}")
    return change


def validate_quantified_performance(performance):
    metrics = performance.get("metrics")
    if not isinstance(metrics, dict) or metrics.keys() != PERFORMANCE_METRICS.keys():
        raise ValueError("performance metrics must include ttft, tpot, tps_per_device and memory")
    for metric, comparisons in metrics.items():
        if isinstance(comparisons, str) and comparisons.strip():
            continue
        if not isinstance(comparisons, list) or not comparisons:
            raise ValueError(f"{metric} needs at least one comparison or a reason it cannot be quantified")
        for comparison in comparisons:
            require_text(comparison, "scenario")
            if comparison.get("source") not in PERFORMANCE_SOURCES:
                raise ValueError(f"invalid measurement source for {metric}")
            evidence_links(comparison.get("evidence"))
            improvement_percentage(metric, comparison)

    fallback = performance.get("fallback", [])
    if not isinstance(fallback, list):
        raise ValueError("performance fallback must be a list")
    for result in fallback:
        require_text(result, "result")
        evidence_links(result.get("evidence"))
    if (not fallback and all(isinstance(value, str) for value in metrics.values())
            and performance["grade"] not in ("待验证", "无直接收益")):
        raise ValueError("performance grade requires quantified evidence")


def validate(capture, analysis):
    taxonomy_v2 = analysis.get("classification_version") == 2
    if "classification_version" in analysis and not taxonomy_v2:
        raise ValueError("unsupported classification_version")
    metrics_version = analysis.get("performance_metrics_version")
    quantified = type(metrics_version) is int and metrics_version == 1
    if "performance_metrics_version" in analysis and not quantified:
        raise ValueError("unsupported performance_metrics_version")
    scored = "performance_score_schema" in analysis
    if scored and analysis["performance_score_schema"] != PERFORMANCE_SCORE_SCHEMA:
        raise ValueError("unsupported performance_score_schema")
    priority_schema = analysis.get("adaptation_priority_schema", {})
    priority_version = priority_schema.get("version")
    priority_max = priority_schema.get("max_score", 100)
    priority_score_types = (int, float) if priority_max == 10 else (int,)
    contract = metadata_contract(analysis)
    captured = {}
    for repo in capture["repositories"]:
        for pr in repo["prs"]:
            key = (repo["repo"], pr["number"])
            if key in captured or repo["repo"] != pr["repo"]:
                raise ValueError(f"invalid or duplicated capture record: {key}")
            captured[key] = pr
    reviewed = {}
    for row in analysis["prs"]:
        key = (row["repo"], row["number"])
        if key not in captured or key in reviewed:
            raise ValueError(f"unexpected or duplicated analysis record: {key}")
        category = row["category"]
        if category not in CATEGORIES:
            raise ValueError(f"unexpected category {category!r} for {key}")
        require_text(row, "reason")
        steps = row.get("adaptation_record", [])
        if not isinstance(steps, list):
            raise ValueError(f"adaptation_record must be a list for {key}")
        if steps:
            text_list(steps, f"adaptation_record for {key}")
        if contract is not None:
            validate_pr_metadata(row, key, contract)
        penalty = 0
        if priority_version == 6 and isinstance(row.get("performance"), dict):
            penalty = PRIORITY_PENALTIES.get(row["performance"].get("grade"), 0)
        if priority_version in (5, 6) and row.get("status") == "待评估":
            priority = row.get("adaptation_priority") or {}
            score, rank = priority.get("score"), priority.get("rank")
            if (priority.get("state") != "eligible" or type(score) not in (int, float)
                    or not -penalty <= score <= 10 - penalty or type(rank) is not int or rank < 1):
                raise ValueError(f"待评估 PR 必须有适配优先级分数和排名: {key}")
        features = row.get("features", [])
        if not isinstance(features, list) or bool(features) != (category == "feature"):
            raise ValueError(f"feature assessments must match the category for {key}")
        enriched_performance = category == "performance" and (
            taxonomy_v2 or quantified or scored or any(
                field in row for field in ("feature_types", "adaptation", "performance", "operator_implementations")
            )
        )
        if category == "feature" or enriched_performance:
            adaptation = row.get("adaptation")
            if not isinstance(adaptation, dict):
                raise ValueError(f"missing PR adaptation grade for {key}")
            if adaptation.get("grade") not in ADAPTATION_GRADES:
                raise ValueError(f"invalid adaptation grade for {key}")
            require_text(adaptation, "reason")
            if taxonomy_v2 or quantified or scored or enriched_performance or "feature_types" in row or "performance" in row:
                if contract is None:
                    validate_feature_types(row, key, strict=taxonomy_v2)
                perf = row.get("performance")
                if not isinstance(perf, dict):
                    raise ValueError(f"missing performance assessment for {key}")
                require_text(perf, "assessment")
                require_text(perf, "ascend_assessment")
                evidence_links(perf.get("evidence"))
                if quantified or "grade" in perf or "summary" in perf:
                    if perf.get("grade") not in PERFORMANCE_GRADES:
                        raise ValueError(f"invalid performance grade for {key}")
                    require_text(perf, "summary")
                    if "qualifier" in perf:
                        require_text(perf, "qualifier")
                if quantified:
                    try:
                        validate_quantified_performance(perf)
                    except (AttributeError, TypeError, ValueError) as exc:
                        raise ValueError(f"performance metrics for {key}: {exc}") from exc
                elif {"metrics", "fallback"} & perf.keys():
                    raise ValueError(f"performance metrics for {key} require performance_metrics_version: 1")
                if scored:
                    score = perf.get("score")
                    if (perf.get("grade") not in PERFORMANCE_SCORES or "score" not in perf
                            or (score is not None and type(score) is not int)
                            or score != PERFORMANCE_SCORES[perf["grade"]]):
                        raise ValueError(f"performance score must match the assessed grade for {key}")
                    priority = row.get("adaptation_priority")
                    if not isinstance(priority, dict) or priority.get("state") not in ("eligible", "pending", "excluded"):
                        raise ValueError(f"missing adaptation priority decision for {key}")
                    priority_score = priority.get("score")
                    if priority["state"] == "eligible":
                        if (type(priority_score) not in priority_score_types
                                or not -penalty <= priority_score <= priority_max - penalty):
                            raise ValueError(f"missing or invalid adaptation priority score for {key}")
                        if priority_version == 6 and priority.get("penalty") != penalty:
                            raise ValueError(f"adaptation penalty must match the PR performance grade for {key}")
                    elif priority_score is not None:
                        raise ValueError(f"adaptation score requires eligibility for {key}")
        for feature in features:
            for field in FEATURE_FIELDS:
                require_text(feature, field)
            for field, choices in CHOICES.items():
                if feature.get(field) not in choices:
                    raise ValueError(f"invalid {field} for {key}: {feature.get(field)!r}")
            evidence_links(feature["evidence"])
        reviewed[key] = row
    if captured.keys() != reviewed.keys():
        raise ValueError(f"missing PR assessments: {sorted(captured.keys() - reviewed.keys())}")
    feature_rows = [row for row in reviewed.values() if row["category"] == "feature"]
    if any("feature_types" in row for row in feature_rows) and any(
        "feature_types" not in row for row in feature_rows
    ):
        raise ValueError("feature types and performance must cover all feature PRs")
    if any("grade" in row.get("performance", {}) for row in feature_rows) and any(
        "grade" not in row.get("performance", {}) for row in feature_rows
    ):
        raise ValueError("performance grades must cover all feature PRs")
    performance_rows = [row for row in reviewed.values() if row["category"] == "performance"]
    if any("feature_types" in row for row in performance_rows) and any(
        not all(field in row for field in ("feature_types", "adaptation", "performance"))
        or "grade" not in row.get("performance", {}) for row in performance_rows
    ):
        raise ValueError("enriched assessments must cover all performance PRs")
    if "report_title" in analysis:
        require_text(analysis, "report_title")
    if "show_feature_details" in analysis and not isinstance(analysis["show_feature_details"], bool):
        raise ValueError("show_feature_details must be a boolean")
    if "baseline_comparison" in analysis:
        comparisons = analysis["baseline_comparison"]
        if not isinstance(comparisons, list):
            raise ValueError("baseline_comparison must be a list")
        compared = set()
        for item in comparisons:
            key = (item["repo"], item["number"])
            if key in compared or key not in reviewed or reviewed[key]["category"] != "feature":
                raise ValueError(f"invalid or duplicate baseline comparison: {key}")
            if item.get("old_grade") not in ADAPTATION_GRADES:
                raise ValueError(f"invalid old adaptation grade for {key}")
            if item.get("new_grade") != reviewed[key]["adaptation"]["grade"]:
                raise ValueError(f"comparison grade differs from assessment for {key}")
            compared.add(key)
        expected = {key for key, row in reviewed.items() if row["category"] == "feature"}
        if compared != expected:
            raise ValueError("baseline comparison must cover all feature PRs")
    return reviewed


def cell(value):
    return " ".join(str(value).splitlines()).replace("|", "&#124;")


def render_feature_types(row, taxonomy_v2):
    types = []
    for feature_type in row["feature_types"]:
        if taxonomy_v2 and feature_type.startswith("算子侧："):
            implementations = row["operator_implementations"]
            languages = "；".join(
                f"{item['language']} · {item['target']}" for item in implementations
            )
            sources = [dict(link, label=f"{item['language']}实现")
                       for item in implementations for link in item["evidence"]]
            feature_type += f"（{languages}） " + evidence_links(sources)
        types.append(feature_type)
    return "；".join(types)


def render_performance(perf):
    if "grade" in perf:
        grade = perf["grade"]
        if perf.get("qualifier"):
            grade += f"（{perf['qualifier']}）"
        conclusion = f"**{grade}**：{perf['summary']} " + evidence_links(perf["evidence"])
        if "metrics" not in perf:
            return conclusion

        lines = []
        for metric, label in PERFORMANCE_METRICS.items():
            comparisons = perf["metrics"][metric]
            if isinstance(comparisons, str):
                lines.append(f"**{label}** {comparisons}")
                continue
            results = []
            for comparison in comparisons:
                change = improvement_percentage(metric, comparison)
                values = ""
                if "baseline" in comparison:
                    values = f"（{comparison['baseline']:g} → {comparison['current']:g} {comparison['unit']}）"
                percentage = f"{change:+.4g}%" if change else "0%"
                results.append(f"{percentage}{values}，{comparison['source']} · {comparison['scenario']} "
                               + evidence_links(comparison["evidence"]))
            lines.append(f"**{label}** " + "；".join(results))
        for result in perf.get("fallback", []):
            lines.append(f"**补充量化** {result['result']} " + evidence_links(result["evidence"]))
        lines.append(f"**{grade}** {perf['summary']} " + evidence_links(perf["evidence"]))
        return "<br>".join(lines)
    return (f"{perf['assessment']} Ascend：{perf['ascend_assessment']} "
            + evidence_links(perf["evidence"]))


def adaptation_summary(features, classification_version=None, *, show_feature_details=False):
    heading = "###" if show_feature_details else "##"
    lines = ["", f"{heading} 特性 PR 适配分级汇总", ""]
    if not features:
        return lines + ["本次没有特性 PR 需要分级。"]
    enriched = any("feature_types" in row for _, row in features)
    taxonomy_v2 = classification_version == 2
    graded_performance = any("grade" in row.get("performance", {}) for _, row in features)
    grading_basis = "分级来自本节证据的静态分析" if show_feature_details else "分级依据归档中的静态分析"
    lines += [
        f"以下按本报告指定的 Ascend 基线评估，每个特性 PR 一行。{grading_basis}，"
        "不代表目标环境实测；混合 PR 按接通完整能力所需的最高难度归级，单独可复用的部分在表中说明。", "",
        "“低难度”主要涉及小范围源码、补丁、配置接线或独立依赖变更；"
        "“中难度”涉及局部接口、元数据、权重格式或已有 NPU 路径的对接；"
        "“高难度”涉及算子、执行器、分布式通信、内存生命周期或缺失模型/管线的较大改造。"
        "“待复核”表示现有证据不足以判断难度。"
        "“无需适配”表示原修改可在目标 NPU 直接执行或仅升级配套 vLLM 即可获得；"
        "“无法适配（原实现）”表示上游原修改无法在目标 NPU 执行，Ascend 的独立等价能力另记，"
        "缺少模型或管线不能单独作为无法适配的依据。"
        "以上两类默认列为「暂不追踪」，不参与适配优先级评分。"
        "需升版的条目按报告日实际基线记录覆盖状态。", "",
    ]
    if enriched:
        if taxonomy_v2:
            lines += [
                "分类采用“侧别：一级分类 / 二级分类”，第一项为主分类，最多补一个次分类。"
                "框架侧描述服务与执行组织，模型侧描述模型能力接入，算子侧描述实际计算实现。"
                "模型侧 Attention、算子侧 Attention计算的二级分类直接写 MHA/GQA/MLA/DSA/GDN/KDA 等具体类别；"
                "模型名、后端与 Prefill/Decode 阶段在特性名称或说明中补充。", "",
                "算子语言/DSL 与目标平台在算子侧分类后用括号注明，依据本 PR 修改的 kernel 或 PyTorch 组合计算；"
                "仅为具体模型接通已有能力时只标模型侧，同时修改通用框架逻辑时可加框架侧。FlashInfer/AITER/CANN 为库，"
                "CUDA Graph/AclGraph 为执行机制，均不作为语言。完整范围见技能的 "
                "[三侧特性分类](../../.agents/skills/upstream-feature-radar/references/feature-taxonomy.md)。", "",
            ]
        else:
            lines += [
                "特性类型按实际改动标注为“框架侧：类别”或“模型侧：模型/算子”，允许多标签。"
                "长序列类细分 CP/PCP/DCP/CPP，投机推理类细分 MTP/Eagle3/D-Flash；"
                "模型侧注明具体 attention 后端或 MoE/FFN 路径。量化、LoRA、模型接入、扩散图执行"
                "等另列实际类别；CUDA graph 归为图执行，NPU AclGraph 收益需另行验证。", "",
            ]
        if any("metrics" in row.get("performance", {}) for _, row in features):
            lines += [
                "性能评估依次列出 TTFT、TPOT、每卡 TPS、显存/内存占用及综合分级。"
                "百分比统一以正值表示改善，并逐项注明测试场景和来源。"
                "四项缺少可比数据时，补充已知的绝对量或原始指标。", "",
            ]
        elif graded_performance:
            lines += [
                "性能评估先分级，再简述依据。正向收益按所述场景主要指标的相对改善幅度分为："
                "**高收益 ≥20%**、**中收益 5%～<20%**、**低收益 >0%～<5%**；"
                "吞吐、降时、内存/容量分别注明，档位不能跨指标直接比较。另列**收益混合**"
                "（同一主要指标随场景有升有降）、**负收益**（所测主要指标退化）、**待验证**"
                "（缺有效对照、仅历史或模拟数据）和**无直接收益**（主要是接入、兼容或观测能力）。"
                "场景受限项在说明中保留退化与代价。分级依据归档上游证据，不代表本报告vLLM-Ascend"
                "基线实测；完整数据保留在 analysis.json，来源见各项链接。", "",
            ]
        else:
            lines += [
                "性能评估以归档 capture.json 的 PR 正文和 diff 为证据，标明上游报告实测、历史结果、"
                "机制推断或无直接收益。数值保留硬件、负载、比较对象及退化边界；无对照的数据不计算提升率。"
                "上游 NPU 测试也仅代表其 SGLang 环境，不能视为本报告 vLLM-Ascend 基线实测。", "",
            ]
        columns = ["PR 简述", "特性", "特性类型"]
        columns += ["适配等级", "主要依据与边界", "性能提升评估"]
        lines += ["| " + " | ".join(columns) + " |",
                  "| " + " | ".join("---" for _ in columns) + " |"]
    else:
        lines += ["| PR 简述 | 特性 | 适配等级 | 主要依据与边界 |",
                  "| --- | --- | --- | --- |"]
    counts = Counter()
    for pr, row in sorted(
        features, key=lambda item: ADAPTATION_GRADES.index(item[1]["adaptation"]["grade"])
    ):
        adaptation = row["adaptation"]
        counts[adaptation["grade"]] += 1
        ident = f"[{pr['repo']}#{pr['number']}]({pr['url']})"
        cols = [f"{ident}<br>{row['reason']}", "；".join(f["name"] for f in row["features"])]
        if enriched:
            cols.append(render_feature_types(row, taxonomy_v2))
        cols += [adaptation["grade"], adaptation["reason"]]
        if enriched:
            cols.append(render_performance(row["performance"]))
        lines.append("| " + " | ".join(map(cell, cols)) + " |")
    totals = "、".join(f"{grade} **{counts[grade]}** 个" for grade in ADAPTATION_GRADES)
    lines += ["", f"共 **{len(features)} 个特性 PR**：{totals}。"]
    return lines


def render(capture, analysis):
    reviewed = validate(capture, analysis)
    date_range = capture["first_date"]
    if capture["last_date"] != date_range:
        date_range += " 至 " + capture["last_date"]
    title = analysis.get("report_title", f"上游推理特性日报 · {date_range}")
    lines = [
        f"# {title}", "",
        f"统计时区为 `{capture['timezone']}`。GitHub 合入时间窗口为 "
        f"`[{capture['utc_start']}, {capture['utc_end_exclusive']})`（UTC）。", "",
        require_text(analysis["baseline"], "description"), "",
        evidence_links(analysis["baseline"]["evidence"]), "",
    ]
    if analysis.get("scope_notes"):
        lines += [f"- {item}" for item in analysis["scope_notes"]] + [""]
    lines += [
        "| 仓库 | 查询状态 | 合入 | 差异可读 | 元数据缺失 | "
        + " | ".join(CATEGORIES.values()) + " |",
        "| --- " + "| ---: " * (4 + len(CATEGORIES)) + "|",
    ]
    features, performance, other = [], [], []
    for repo in capture["repositories"]:
        counts = Counter()
        for pr in repo["prs"]:
            row = reviewed[(pr["repo"], pr["number"])]
            category = row["category"]
            counts[category] += 1
            target = features if category == "feature" else performance if category == "performance" else other
            target.append((pr, row))
        statuses = {"complete": "完成", "partial": "部分完成", "failed": "失败"}
        cols = [
            f"`{repo['repo']}`", statuses[repo["listing_status"]],
            repo.get("merged_count", "—"), repo.get("diffs_available", "—"),
            repo.get("missing_details", "—"),
            *(counts[key] if repo["listing_status"] != "failed" else "—" for key in CATEGORIES),
        ]
        lines.append("| " + " | ".join(map(cell, cols)) + " |")
    for repo in capture["repositories"]:
        if repo.get("error"):
            lines += ["", f"- {repo['repo']} 的查询失败。{repo['error']}"]
    if analysis.get("highlights"):
        lines += ["", "## 适配优先项", ""] + [f"- {item}" for item in analysis["highlights"]]
    changes = [item for item in analysis.get("baseline_comparison", [])
               if item["old_grade"] != item["new_grade"]]
    if changes:
        lines += ["", "## 相对原报告的分级变化", "",
                  "仅列出适配等级变化；未列出的项目仍按下文最新基线结论评估。", "",
                  "| 特性 PR | 特性 | 原分级 | 本次分级 |",
                  "| --- | --- | --- | --- |"]
        for item in changes:
            key = (item["repo"], item["number"])
            pr = next(pr for pr, _ in features if (pr["repo"], pr["number"]) == key)
            ident = f"[{pr['repo']}#{pr['number']}]({pr['url']})"
            names = "；".join(f["name"] for f in reviewed[key]["features"])
            cols = [ident, names, item["old_grade"], item["new_grade"]]
            lines.append("| " + " | ".join(map(cell, cols)) + " |")
    show_feature_details = analysis.get("show_feature_details", False)
    if show_feature_details:
        lines += ["", "## 特性与 Ascend 评估", ""]
        if not features:
            lines.append("在本次已审查范围内没有确认的特性。")
        for pr, row in features:
            for feature in row["features"]:
                lines += [
                    f"### {feature['name']} · [{pr['repo']}#{pr['number']}]({pr['url']})", "",
                    feature["value"], "",
                    f"**{feature['support']} · {feature['integration']} · {feature['verification']}**。"
                    f"{feature['assessment']}", "",
                    f"- 依赖或阻塞。{feature['blocker']}",
                    f"- 下一步。{feature['next_step']}",
                    f"- 证据。{evidence_links(feature['evidence'])}", "",
                ]
    lines += adaptation_summary(
        features, analysis.get("classification_version"), show_feature_details=show_feature_details,
    )
    for category, group in (("performance", performance), ("other", other)):
        title = CATEGORIES["performance"] if category == "performance" else "排除与待复核"
        lines += ["", f"## {title}", ""]
        if not group:
            lines.append("无。")
            continue
        if category == "performance" and any("feature_types" in row for _, row in group):
            lines += [
                f"以下仍计为{title} PR，特性类型、算子语言与收益分级沿用上表口径。"
                "适配难度为相对本报告历史 Ascend 基线的静态改造成本估算；"
                "尚未逐项核对配套提交包含性及等价 NPU 路径，不表示报告日已支持或目标环境实测。"
                "表中保留算子/阶段与端到端收益的区别；同场景优化不可直接相加。", "",
                f"| {title} PR | PR 简述 | 特性类型 | 适配等级 | 主要依据与边界 | 性能提升评估 |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
            for pr, row in group:
                ident = f"[{pr['repo']}#{pr['number']}]({pr['url']})"
                cols = [ident, row["reason"], render_feature_types(row, analysis.get("classification_version") == 2),
                        row["adaptation"]["grade"], row["adaptation"]["reason"],
                        render_performance(row["performance"])]
                lines.append("| " + " | ".join(map(cell, cols)) + " |")
            adaptation_counts = Counter(row["adaptation"]["grade"] for _, row in group)
            benefit_counts = Counter(row["performance"]["grade"] for _, row in group)
            lines += ["", f"共 **{len(group)} 个{title} PR**。适配等级："
                      + "、".join(f"{grade} **{adaptation_counts[grade]}** 个" for grade in ADAPTATION_GRADES) + "。",
                      "", "性能收益分级："
                      + "、".join(f"{grade} **{benefit_counts[grade]}** 个" for grade in PERFORMANCE_GRADES) + "。"]
            continue
        summary_header = "PR 简述" if category == "performance" else "理由"
        lines.extend([f"| PR | 分类 | {summary_header} |", "| --- | --- | --- |"])
        for pr, row in group:
            ident = f"[{pr['repo']}#{pr['number']}]({pr['url']})"
            lines.append(f"| {ident} | {CATEGORIES[row['category']]} | {cell(row['reason'])} |")
    return "\n".join(lines).rstrip() + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    parser.add_argument("analysis", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    out = args.out or args.capture.with_name("report.md")
    if out.resolve() in (args.capture.resolve(), args.analysis.resolve()):
        parser.error("report output must differ from its inputs")
    try:
        capture = json.loads(args.capture.read_text(encoding="utf-8-sig"))
        analysis = json.loads(args.analysis.read_text(encoding="utf-8-sig"))
        report = render(capture, analysis)
        snapshot = load_closed_snapshot(ROOT / "tracking")
        if apply_project_status_flags(analysis, snapshot):
            write_json(args.analysis, analysis)
    except (OSError, KeyError, TypeError, ValueError, Problem) as exc:
        parser.error(str(exc))
    write_atomic(out, report.encode())
    print(out)


if __name__ == "__main__":
    main()
