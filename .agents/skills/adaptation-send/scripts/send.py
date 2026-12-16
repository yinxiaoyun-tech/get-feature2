"""Send selected upstream PRs to the organization tracker. Local, explicit entry point."""
import argparse
import json
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from uuid import uuid4

# Keep offline previews and exports read-only even when importing the shared modules.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tracking/lib"))
import jobs
from github_api import GitHub, MissingReceipt
from protocol import (Problem, check_receipt, check_saved, compact, fields, key_parts, positive,
                      project, require)


def find_reports(keys, day=None):
    """Scan each analysis once, opening capture only for the selected dates."""
    matches = defaultdict(list)
    if day is None:
        paths = sorted(jobs.REPORTS.glob("????-??-??/analysis.json"))
    else:
        paths = [jobs.REPORTS / day / "analysis.json"]
    for path in paths:
        try:
            report = jobs.read(path)
            require(isinstance(report, dict) and isinstance(report.get("prs"), list))
            selected = []
            for row in report["prs"]:
                if isinstance(row, dict):
                    key = f"{row.get('repo')}#{row.get('number')}"
                    if key in keys:
                        selected.append((key, row))
        except (OSError, Problem):
            print(f"警告：无法读取日报 {path.parent.name}/analysis.json", file=sys.stderr)
            continue
        if not selected:
            continue
        try:
            capture = jobs.read(path.parent / "capture.json")
            require(isinstance(capture, dict) and isinstance(capture.get("repositories"), list))
            sources = defaultdict(list)
            for group in capture["repositories"]:
                require(isinstance(group, dict) and isinstance(group.get("prs"), list))
                for pr in group["prs"]:
                    if isinstance(pr, dict):
                        key = f"{group.get('repo')}#{pr.get('number')}"
                        if key in keys:
                            sources[key].append(pr)
        except (Problem, OSError):
            sources = defaultdict(list)
        for key, row in selected:
            matches[key].append((path.parent.name, sources[key], row, report.get("baseline")))
    return matches


def from_report(key, matches):
    rows = matches.get(key, [])
    require(rows, "未在历史日报中找到该 PR")
    require(len(rows) == 1, "日报重复匹配，请复核")
    day, sources, row, baseline = rows[0]
    require(positive(row.get("number")) and len(sources) == 1, "采集记录缺失、重复或编号无效")
    return project(key, day, sources[0], row, {} if baseline is None else baseline)


def report_keys(day):
    """Every PR of one report, in report order and without duplicates."""
    report = jobs.read(jobs.REPORTS / day / "analysis.json")
    require(isinstance(report, dict) and isinstance(report.get("prs"), list), "未找到该日期的日报")
    keys = []
    for row in report["prs"]:
        require(isinstance(row, dict) and isinstance(row.get("repo"), str) and positive(row.get("number")),
                "日报 PR 缺少有效的仓库或编号")
        keys.append(f"{row['repo']}#{row['number']}")
    return list(dict.fromkeys(keys))


def pending_path(key):
    repo, number = key_parts(key)
    return jobs.LOCAL / f"{repo.split('/')[1]}-{number}.json"


def load_pending(key):
    path = pending_path(key)
    if not path.exists():
        return None
    state = jobs.read(path)
    fields(state, "payload", "workflow_run_id run_attempt retryable")
    check_saved(state["payload"], key)
    for field in ("workflow_run_id", "run_attempt"):
        if field in state:
            require(positive(state[field]), "本地运行编号无效")
    require(type(state.get("retryable", False)) is bool)
    return state


class Rejected(Problem):
    """The organization returned a verified failed receipt."""


def verified_receipt(client, run, attempt, payload):
    raw = client.receipt(run, attempt)
    try:
        return check_receipt(raw, payload)
    except Problem as exc:
        raise MissingReceipt(str(exc)) from None


def deliver(client, state):
    payload = state["payload"]
    path = pending_path(payload["tracking_key"])
    # A later explicit retry may replace a confirmed terminal failure once,
    # but only after rechecking the saved run (it may have been rerun).
    retryable = state.get("retryable", False)
    while True:
        if "workflow_run_id" not in state:
            jobs.save(path, state)
            state["workflow_run_id"] = client.dispatch(payload)
            jobs.save(path, state)
        run = state["workflow_run_id"]
        attempt, conclusion = client.wait_run(run)
        state["run_attempt"] = attempt
        jobs.save(path, state)
        try:
            receipt = verified_receipt(client, run, attempt, payload)
        except MissingReceipt as exc:
            failure = MissingReceipt("运行取消，未收到正式回执" if conclusion == "cancelled" else str(exc))
        else:
            jobs.save(jobs.LOCAL / "receipts" / payload["request_id"] / f"{run}-{attempt}.json", receipt)
            if receipt["result"] == "failed":
                failure = Rejected(receipt["error"])
            elif conclusion == "success":
                return receipt
            else:
                failure = Problem("运行未成功，不能确认立项")
        if not retryable:
            state["retryable"] = True
            jobs.save(path, state)
            raise failure
        state = {"payload": payload}
        retryable = False


def batch(args):
    """The original per-PR wire protocol, still waiting for each receipt."""
    dry = args.dry_run
    retry = args.command == "retry"
    last = jobs.LOCAL / "last-batch.json"
    keys = jobs.read(last) if retry else args.pr
    require(isinstance(keys, list) and keys and all(isinstance(k, str) for k in keys),
            "没有可恢复的上批记录，请明确指定 PR")
    known = jobs.submitted()
    counts = Counter()
    queued = {}
    unique = list(dict.fromkeys(keys))
    valid = []
    for index, key in enumerate(unique, 1):
        try:
            key_parts(key)
        except Problem as exc:
            print(f"第 {index} 项 失败，{exc}")
            counts["失败"] += 1
            continue
        valid.append(key)
        if key in known["items"]:
            print(key, "跳过，已确认立项")
            counts["跳过"] += 1
            continue
        try:
            queued[key] = load_pending(key)
        except (Problem, OSError, ValueError, RecursionError) as exc:
            print(key, "失败，", exc if isinstance(exc, Problem) else "读取待处理记录失败")
            counts["失败"] += 1
    client = None
    if not dry and not retry and valid:
        jobs.save(last, valid)
    needed = {key for key, state in queued.items() if state is None}
    matches = find_reports(needed) if needed else {}
    for key, state in queued.items():
        sending = False
        try:
            if state is None:
                state = {"payload": from_report(key, matches)}
            if dry:
                print(key, "预览", json.dumps(state["payload"], ensure_ascii=False, indent=2))
                counts["预览"] += 1
                continue
            if client is None:
                client = GitHub()
            sending = True
            receipt = deliver(client, state)
            record = jobs.submission(receipt)
            updated = {"schema_version": 1, "items": {**known["items"], key: record}}
            jobs.save(jobs.DATA / "submitted.json", updated)
            known = updated
            counts["成功"] += 1
            detail = "，闭环结论请通过 sync 获取" if receipt["result"] == "closed" else ""
            print(key, "成功", receipt["result"] + detail)
            try:
                pending_path(key).unlink(missing_ok=True)
            except OSError:
                print(key, "已确认，未能清理临时请求")
        except (Problem, OSError, ValueError, TypeError, RecursionError) as exc:
            status = "待确认" if sending else "失败"
            message = str(exc) if isinstance(exc, Problem) else "文件、数据或网络异常"
            if isinstance(exc, Rejected):
                status = "失败"
            counts[status] += 1
            print(key, status, message)
    print(f"汇总：去重 {len(keys) - len(unique)}，" +
          "，".join(f"{name} {counts[name]}" for name in ("成功", "失败", "待确认", "跳过", "预览")))
    if counts["成功"] and not jobs.refresh_dashboard():
        return 1
    return int(bool(counts["失败"] or counts["待确认"]))


def start_job(rows, args):
    require(1 <= len(rows) <= 500, "单批最多 500 条，请拆分提交")
    for row in rows:
        key = row["tracking_key"]
        require(not pending_path(key).exists(), "存在旧版待处理请求，请用 submit --legacy 恢复 " + key)
    jobs.check_overlap({r["tracking_key"] for r in rows})
    if args.dry_run:
        for row in rows:
            print(row["tracking_key"], "预览", compact(row))
        print("预览", len(rows))
        return 0
    client = GitHub()
    uid = str(uuid4())
    job = dict(request=dict(schema_version=1, batch_id=uid, items=rows))
    jobs.save(jobs.job_path(uid), job)
    jobs.save(jobs.LOCAL / "last-batch.json", {"batch_id": uid})
    print("批次", uid, "共", len(rows), "条", flush=True)
    return jobs.advance(job, client, command="submit", wait=args.wait)[0]


def submit_job(args):
    keys = list(dict.fromkeys(args.pr))
    known = jobs.submitted()["items"]
    for key in keys:
        key_parts(key)
    needed = [key for key in keys if key not in known]
    print(f"去重 {len(args.pr) - len(keys)}，跳过 {len(keys) - len(needed)}")
    if not needed:
        return 0
    matches = find_reports(set(needed))
    return start_job([from_report(key, matches) for key in needed], args)


def resume(job, args):
    """Finish an existing batch, then resend only its failed and unconfirmed PRs."""
    code, failed, refreshed = jobs.advance(
        job, GitHub() if "receipt" not in job else None,
        command="retry", wait=args.wait, redispatch=args.redispatch)
    if not failed:
        return code
    known = jobs.submitted()["items"]
    remaining = [row for row in job["request"]["items"]
                 if row["tracking_key"] in failed and row["tracking_key"] not in known]
    if remaining:
        return max(int(not refreshed), start_job(remaining, args))
    return int(not refreshed)


def export(args):
    """Write one batch request for an offline contract check. No credentials, no network."""
    if args.date:
        try:
            require(date.fromisoformat(args.date).isoformat() == args.date, "日报日期无效")
        except ValueError:
            raise Problem("日报日期无效") from None
        keys = report_keys(args.date)
    else:
        keys = list(dict.fromkeys(args.pr))
    for key in keys:
        key_parts(key)
    require(1 <= len(keys) <= 500, "单批最多 500 条，请拆分导出")
    matches = find_reports(set(keys), args.date)
    doc = dict(schema_version=1, batch_id=str(uuid4()),
               items=[from_report(key, matches) for key in keys])
    target = Path(args.out)
    jobs.save(target, doc)
    print(f"已导出 {len(keys)} 条请求到 {target}")
    return 0


def route(args):
    if args.command == "export":
        return export(args)
    if args.command == "submit":
        if args.legacy:
            jobs.check_overlap(set(args.pr))
            return batch(args)
        return submit_job(args)
    if args.batch_id:
        uid = args.batch_id
    else:
        last = jobs.read(jobs.LOCAL / "last-batch.json")
        if isinstance(last, list):
            jobs.check_overlap(set(last))
            return batch(args)
        require(isinstance(last, dict), "没有可恢复的 Git 批次")
        uid = last.get("batch_id")
    job = jobs.load_job(uid)
    if args.dry_run:
        known = jobs.submitted()["items"]
        for row in job["request"]["items"]:
            if row["tracking_key"] not in known:
                print(row["tracking_key"], "预览", compact(row))
        return 0
    return resume(job, args)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    submit = commands.add_parser("submit", help="只推送明确指定的上游 PR", allow_abbrev=False)
    submit.add_argument("--pr", required=True, action="extend", nargs="+", metavar="OWNER/REPO#N")
    submit.add_argument("--dry-run", action="store_true", help="仅离线预览")
    submit.add_argument("--legacy", action="store_true", help="兼容原有逐条调度")
    retry = commands.add_parser("retry", help="恢复上一批失败或未确认的 PR", allow_abbrev=False)
    retry.add_argument("--dry-run", action="store_true", help="仅离线预览上批待处理项")
    retry.add_argument("--redispatch", action="store_true", help="核对运行后允许重发无法确认的批次")
    retry.add_argument("--batch-id", help="指定已有批次 UUID，默认最近一次")
    for parser_ in (submit, retry):
        parser_.add_argument("--wait", action=argparse.BooleanOptionalAction, default=True,
                             help="默认等待正式回执并刷新本地看板，--no-wait 仅调度 Git 批次")
    export_ = commands.add_parser("export", help="只读导出请求文件，供组织仓库离线校验", allow_abbrev=False)
    source = export_.add_mutually_exclusive_group(required=True)
    source.add_argument("--pr", action="extend", nargs="+", metavar="OWNER/REPO#N", help="导出指定的 PR")
    source.add_argument("--date", metavar="YYYY-MM-DD", help="导出该日期日报中的全部 PR")
    export_.add_argument("--out", required=True, help="输出文件路径")
    args = parser.parse_args(argv)
    if args.command == "submit" and args.legacy and not args.wait:
        parser.error("逐条协议需要等待回执，不能与 --no-wait 一起使用")
    return jobs.guarded(lambda: route(args),
                        dry_run=args.command == "export" or args.dry_run)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
