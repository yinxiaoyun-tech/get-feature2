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
    return reviewed


def cell(value):
    return " ".join(str(value).splitlines()).replace("|", "&#124;")


def render(capture, analysis):
    reviewed = validate(capture, analysis)
    date_range = capture["first_date"]
    if capture["last_date"] != date_range:
        date_range += " 至 " + capture["last_date"]
    lines = [
        f"# 上游推理特性日报 · {date_range}", "",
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
