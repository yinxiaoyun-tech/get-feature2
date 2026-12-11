#!/usr/bin/env python3
"""Prepare, preview and apply evidence-backed reviews of pending archive entries."""

import argparse
import hashlib
import json
import re
from datetime import datetime
from functools import lru_cache
from pathlib import Path, PurePosixPath
from urllib.parse import quote

from build_report import CHOICES, require_text, validate
from collect_prs import get_bytes, get_json, write_json, zone_for
from score_priorities import rank_priorities, score_pr

ASCEND = "vllm-project/vllm-ascend"
VLLM = "vllm-project/vllm"
PAIR_FILE = ".github/vllm-main-verified.commit"
PENDING, COVERED = "待评估", "已覆盖"


def sha(value):
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{40}", value):
        raise ValueError(f"需要完整的提交 SHA，收到 {value!r}")
    return value


def latest_snapshot():
    ascend = sha(get_json(f"/repos/{ASCEND}/commits/main")["sha"])
    raw = get_bytes(f"https://raw.githubusercontent.com/{ASCEND}/{ascend}/{PAIR_FILE}")
    paired = sha(raw.decode().strip())
    return {"ascend_main_sha": ascend, "paired_vllm_sha": paired}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def inventory(root):
    archives, candidates = {}, {}
    if not root.is_dir():
        raise ValueError(f"找不到报告目录 {root}")
    for path in sorted(root.rglob("analysis.json")):
        raw = path.read_bytes()
        analysis = json.loads(raw)
        archive = path.parent.relative_to(root).as_posix()
        if not any(row.get("status") == PENDING for row in analysis["prs"]):
            continue
        capture = read_json(path.with_name("capture.json"))
        rows = validate(capture, analysis)
        archives[archive] = (path, capture, analysis, hashlib.sha256(raw).digest())
        for repo in capture["repositories"]:
            for pr in repo["prs"]:
                row = rows[pr["repo"], pr["number"]]
                if row.get("status") != PENDING:
                    continue
                key = f"{archive}::{row['repo']}#{row['number']}"
                context = json.dumps([row, pr, analysis.get("baseline")], sort_keys=True).encode()
                candidates[key] = (row, {
                    "archive": archive, "summary": row["reason"], "merge_sha": pr.get("merge_sha"),
                    "diff_path": pr.get("diff_path"), "fingerprint": hashlib.sha256(context).hexdigest(),
                })
    return archives, candidates


def prepare(root, plan):
    if plan.exists() or root.resolve() in plan.resolve().parents:
        raise ValueError("请在报告目录外为本轮复核指定新的清单文件")
    _, candidates = inventory(root)
    if not candidates:
        print("没有待评估的 PR，未生成清单")
        return
    reviews = {key: dict(meta, decision=None, reason="", verification=None, files=[])
               for key, (_, meta) in candidates.items()}
    snapshot = latest_snapshot()
    write_json(plan, {"snapshot": snapshot, "reviews": reviews})
    print(f"待复核 {len(reviews)} 条，快照 {snapshot}")


@lru_cache(maxsize=2)
def source_files(repo, commit):
    tree = get_json(f"/repos/{repo}/git/trees/{commit}", recursive=1)
    if tree.get("truncated"):
        raise ValueError(f"{repo} 文件树不完整，无法核实代码证据")
    return {item["path"] for item in tree["tree"] if item["type"] == "blob"}


@lru_cache(maxsize=None)
def check_ancestry(merged, paired):
    if merged != paired:
        comparison = get_json(f"/repos/{VLLM}/compare/{merged}...{paired}", per_page=1)
        if comparison["merge_base_commit"]["sha"] != merged:
            raise ValueError(f"配套 vLLM 未包含上游提交 {merged}")


def coverage_evidence(row, review, snapshot):
    ascend, paired = snapshot["ascend_main_sha"], snapshot["paired_vllm_sha"]
    links = [{"label": "Ascend 快照与配套 vLLM",
              "url": f"https://github.com/{ASCEND}/blob/{ascend}/{PAIR_FILE}"}]
    if review["decision"] == "上游已覆盖":
        if row["repo"] != VLLM:
            raise ValueError("跨仓库能力必须核实等价实现")
        merged = sha(review["merge_sha"])
        check_ancestry(merged, paired)
        links.append({"label": "vLLM 提交包含性",
                      "url": f"https://github.com/{VLLM}/compare/{merged}...{paired}"})
    files = review["files"]
    if not isinstance(files, list) or not files:
        raise ValueError("需要固定快照中的实现文件")
    implementations = set()
    for source in files:
        repo, path = source["repo"], source["path"]
        commit = {ASCEND: ascend, VLLM: paired}[repo]
        if path == PAIR_FILE or path not in source_files(repo, commit):
            raise ValueError(f"快照中缺少有效实现文件 {repo}/{path}")
        file = PurePosixPath(path)
        if (not {"docs", "tests", "test", ".github"}.intersection(file.parts)
                and file.suffix.lower() not in {".md", ".rst", ".txt", ".ipynb"}
                and not file.name.startswith("test_") and not file.name.endswith("_test.py")):
            implementations.add(repo)
        links.append({"label": f"{repo.split('/')[-1]} · {path}",
                      "url": f"https://github.com/{repo}/blob/{commit}/{quote(path)}"})
    if not implementations:
        raise ValueError("文档、测试或版本说明不能单独作为覆盖证据")
    if review["decision"] == "上游已覆盖" and VLLM not in implementations:
        raise ValueError("需要配套 vLLM 的实现文件")
    return links


def update_row(row, review, snapshot, at):
    reason = require_text(review, "reason").strip()
    if review["decision"] == "保留":
        return False
    if review["decision"] not in ("上游已覆盖", "等价已覆盖"):
        raise ValueError("缺少明确的复核结论")
    verification = review["verification"]
    if verification not in CHOICES["verification"]:
        raise ValueError("缺少有效的验证程度")
    evidence = coverage_evidence(row, review, snapshot)
    reason = f"{verification}，{reason}"
    row["status_history"].append({
        "from": PENDING, "to": COVERED, "at": at, "reason": reason,
        "review_snapshot": snapshot, "evidence": evidence,
    })
    row.update(status=COVERED, status_reason=reason, status_updated_at=at)
    row.setdefault("adaptation_record", []).append(
        f"[状态刷新] {at} {PENDING} → {COVERED} · Ascend {snapshot['ascend_main_sha'][:12]} "
        f"· vLLM {snapshot['paired_vllm_sha'][:12]} · {reason}")
    if "adaptation_priority" in row:
        row["adaptation_priority"] = score_pr(row)
    return True


def review_plan(root, plan, *, apply=False):
    data = read_json(plan)
    snapshot, reviews = data["snapshot"], data["reviews"]
    archives, candidates = inventory(root)
    if not isinstance(reviews, dict) or reviews.keys() != candidates.keys():
        raise ValueError("待评估清单已变化或不完整，请重新准备")
    for key, (_, meta) in candidates.items():
        if any(reviews[key][name] != value for name, value in meta.items()):
            raise ValueError(f"{key} 的复核依据已变化，请重新准备")
    if snapshot != latest_snapshot():
        raise ValueError("官方 main 或配套提交已变化，请按最新快照重新复核")
    at = datetime.now(zone_for("Asia/Shanghai")).isoformat(timespec="seconds")
    changed = {}
    for key, (row, meta) in candidates.items():
        try:
            if update_row(row, reviews[key], snapshot, at):
                changed.setdefault(meta["archive"], []).append(key)
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"{key} 复核结论无效，{exc}") from exc

    # Validate the entire batch before replacing any archive.
    for archive in changed:
        path, capture, analysis, digest = archives[archive]
        if "adaptation_priority_schema" in analysis:
            priorities = [row["adaptation_priority"] for row in analysis["prs"]]
            analysis["adaptation_priority_schema"]["counts"] = rank_priorities(priorities)
        validate(capture, analysis)
        if apply and (hashlib.sha256(path.read_bytes()).digest() != digest
                      or read_json(path.with_name("capture.json")) != capture):
            raise ValueError(f"{archive} 在复核期间已变化，请重新检查")
    for archive, keys in changed.items():
        path, _, analysis, _ = archives[archive]
        if apply:
            write_json(path, analysis)
        for key in keys:
            print(f"{key} 待评估 → 已覆盖 · {reviews[key]['reason']}")
    count = sum(map(len, changed.values()))
    print(f"{'已写入' if apply else '预览'} {count} 条，保留 {len(candidates) - count} 条，涉及 {len(changed)} 份归档")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=Path("reports"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("prepare").add_argument("plan", type=Path)
    review = commands.add_parser("review")
    review.add_argument("plan", type=Path)
    review.add_argument("--apply", action="store_true", help="写入通过校验的状态变更，默认仅预览")
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            prepare(args.reports, args.plan)
        else:
            review_plan(args.reports, args.plan, apply=args.apply)
    except (KeyError, ValueError, TypeError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
