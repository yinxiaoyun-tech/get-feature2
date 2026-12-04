#!/usr/bin/env python3
"""Validate PR assessment coverage and render a Chinese Markdown report."""

import argparse
import json
from collections import Counter
from pathlib import Path

from collect_prs import write_atomic

CATEGORIES = {
    "feature": "特性", "performance": "性能增强", "bugfix": "修复",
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
    "无需适配", "低难度", "中难度", "高难度", "无法适配（原实现）", "待复核",
)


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
        label = require_text(link, "label").replace("[", r"\[").replace("]", r"\]")
        url = require_text(link, "url")
        if not url.startswith("https://") or any(c in url for c in "<>\r\n"):
            raise ValueError(f"invalid evidence URL: {url!r}")
        rendered.append(f"[{label}](<{url}>)")
    return "、".join(rendered)


def validate(capture, analysis):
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
        features = row.get("features", [])
        if not isinstance(features, list) or bool(features) != (category == "feature"):
            raise ValueError(f"feature assessments must match the category for {key}")
        if category == "feature":
            adaptation = row.get("adaptation")
            if not isinstance(adaptation, dict):
                raise ValueError(f"missing PR adaptation grade for {key}")
            if adaptation.get("grade") not in ADAPTATION_GRADES:
                raise ValueError(f"invalid adaptation grade for {key}")
            require_text(adaptation, "reason")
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
    if "report_title" in analysis:
        require_text(analysis, "report_title")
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


def adaptation_summary(features):
    lines = ["", "### 特性 PR 适配分级汇总", ""]
    if not features:
        return lines + ["本次没有特性 PR 需要分级。"]
    lines += [
        "以下按本报告指定的 Ascend 基线评估，每个特性 PR 一行。分级来自本节证据的静态分析，"
        "不代表目标环境实测；混合 PR 按接通完整能力所需的最高难度归级，单独可复用的部分在表中说明。", "",
        "“无需适配”表示已有同类能力可复用，仍须核对模型、芯片、镜像和配置；"
        "“低难度”主要涉及上游版本同步、配置及设备无关接口；"
        "“中难度”涉及局部接口、元数据、权重格式或已有 NPU 路径的对接；"
        "“高难度”涉及算子、执行器、分布式通信、内存生命周期或缺失模型/管线的较大改造。"
        "“无法适配（原实现）”限于绑定其他设备后端的原实现，同类能力可另行设计 NPU 方案；"
        "缺少模型或管线不能单独作为无法适配的依据。“待复核”表示现有证据不足以判断难度。"
        "低难度项仍需升级或回移，不能视为报告日基线已支持。", "",
        "| 特性 PR | 特性 | 适配等级 | 主要依据与边界 |",
        "| --- | --- | --- | --- |",
    ]
    counts = Counter()
    for pr, row in sorted(
        features, key=lambda item: ADAPTATION_GRADES.index(item[1]["adaptation"]["grade"])
    ):
        adaptation = row["adaptation"]
        counts[adaptation["grade"]] += 1
        ident = f"[{pr['repo']}#{pr['number']}]({pr['url']})"
        cols = [ident, "；".join(f["name"] for f in row["features"]),
                adaptation["grade"], adaptation["reason"]]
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
    lines += adaptation_summary(features)
    for title, group in (("性能增强", performance), ("排除与待复核", other)):
        lines += ["", f"## {title}", ""]
        if not group:
            lines.append("无。")
            continue
        lines.extend(["| PR | 分类 | 理由 |", "| --- | --- | --- |"])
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
    try:
        capture = json.loads(args.capture.read_text(encoding="utf-8-sig"))
        analysis = json.loads(args.analysis.read_text(encoding="utf-8-sig"))
        report = render(capture, analysis)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(str(exc))
    out = args.out or args.capture.with_name("report.md")
    if out.resolve() in (args.capture.resolve(), args.analysis.resolve()):
        parser.error("report output must differ from its inputs")
    write_atomic(out, report.encode())
    print(out)


if __name__ == "__main__":
    main()
