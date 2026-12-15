"""Explicit, local-only entry point for adaptation tracking."""
import argparse
import json
import os
import sys
import tempfile
from collections import Counter, defaultdict
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

# Keep offline previews read-only even when importing sibling modules.
sys.dont_write_bytecode = True
import inbox
from dashboard_status import load_submitted, write_dashboard_status
from github_api import DispatchRejected, GitHub, MissingReceipt, SNAPSHOT
from project_status import apply_project_status_flags
from protocol import (Problem, check_batch_receipt, compact, sha, check_receipt, check_saved, fields, key_parts, loads,
                      merge_snapshot, positive, project, require)

ROOT = Path(__file__).resolve().parents[4]
REPORTS = ROOT / "reports"
DATA = ROOT / "tracking"
LOCAL = DATA / ".local"


def read(path, default=None):
    try:
        return loads(path.read_bytes())
    except FileNotFoundError:
        return default


def save(path, value, *, sort_keys=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                      dir=path.parent, delete=False)
    name = Path(tmp.name)
    try:
        with tmp:
            json.dump(value, tmp, ensure_ascii=False, indent=2, sort_keys=sort_keys, allow_nan=False)
            tmp.write("\n")
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(name, path)
    finally:
        name.unlink(missing_ok=True)


@contextmanager
def writer():
    """Serialize read/modify/replace operations. OS releases the lock on exit."""
    LOCAL.mkdir(parents=True, exist_ok=True)
    with (LOCAL / "writer.lock").open("a+b") as handle:
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Problem("另一个适配追踪操作正在写入，请稍后重试") from None
        yield


def find_reports(keys):
    """Scan each analysis once, opening capture only for the selected dates."""
    matches = defaultdict(list)
    for path in sorted(REPORTS.glob("????-??-??/analysis.json")):
        try:
            report = read(path)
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
            capture = read(path.parent / "capture.json")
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


def pending_path(key):
    repo, number = key_parts(key)
    return LOCAL / f"{repo.split('/')[1]}-{number}.json"


def load_pending(key):
    path = pending_path(key)
    if not path.exists():
        return None
    state = read(path)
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
            save(path, state)
            state["workflow_run_id"] = client.dispatch(payload)
            save(path, state)
        run = state["workflow_run_id"]
        attempt, conclusion = client.wait_run(run)
        state["run_attempt"] = attempt
        save(path, state)
        try:
            receipt = verified_receipt(client, run, attempt, payload)
        except MissingReceipt as exc:
            failure = MissingReceipt("运行取消，未收到正式回执" if conclusion == "cancelled" else str(exc))
        else:
            save(LOCAL / "receipts" / payload["request_id"] / f"{run}-{attempt}.json", receipt)
            if receipt["result"] == "failed":
                failure = Rejected(receipt["error"])
            elif conclusion == "success":
                return receipt
            else:
                failure = Problem("运行未成功，不能确认立项")
        if not retryable:
            state["retryable"] = True
            save(path, state)
            raise failure
        state = {"payload": payload}
        retryable = False


def submitted():
    return load_submitted(DATA)


def refresh_dashboard():
    try:
        if write_dashboard_status(DATA):
            print("已刷新本地看板状态")
        else:
            print("未找到 analysis-dashboard 目录，已跳过看板刷新", file=sys.stderr)
    except (Problem, OSError, ValueError, TypeError, RecursionError):
        print("追踪数据已保存，看板更新失败。请检查 tracking 文件并运行 "
              "python analysis-dashboard/build_archive.py，无需重新推送。", file=sys.stderr)
        return False
    return True


def submission(receipt):
    return {field: receipt[field] for field in ("submitted_at", "result")}


def record_batch(receipt):
    # Cached, validated receipts can enrich old timestamp-only records offline.
    data = submitted()
    changed = False
    for row in receipt["items"]:
        if row["result"] == "failed":
            continue
        key = row["tracking_key"]
        current = data["items"].get(key)
        if current is None or current == {"submitted_at": row["submitted_at"]}:
            data["items"][key] = submission(row)
            changed = True
    if changed:
        save(DATA / "submitted.json", data)


def batch(args):
    dry = args.dry_run
    retry = args.command == "retry"
    last = LOCAL / "last-batch.json"
    keys = read(last) if retry else args.pr
    require(isinstance(keys, list) and keys and all(isinstance(k, str) for k in keys),
            "没有可恢复的上批记录，请明确指定 PR")
    known = submitted()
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
        save(last, valid)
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
            record = submission(receipt)
            updated = {"schema_version": 1, "items": {**known["items"], key: record}}
            save(DATA / "submitted.json", updated)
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
    if counts["成功"] and not refresh_dashboard():
        return 1
    return int(bool(counts["失败"] or counts["待确认"]))



def job_path(uid):
    return LOCAL / "jobs" / (inbox.batch_id(uid) + ".json")


def load_job(uid):
    job = read(job_path(uid))
    require(job is not None, "找不到指定批次")
    fields(job, "request", "commit_sha dispatching run_id run_attempt receipt")
    doc = job["request"]
    fields(doc, "schema_version batch_id items")
    rows = doc["items"]
    require(doc["batch_id"] == uid and isinstance(rows, list) and 1 <= len(rows) <= 500)
    for row in rows:
        require(isinstance(row, dict) and isinstance(row.get("tracking_key"), str))
        check_saved(row, row["tracking_key"])
    for field in ("tracking_key", "request_id"):
        require(len({row[field] for row in rows}) == len(rows), "批次包含重复请求")
    if "commit_sha" in job:
        sha(job["commit_sha"])
    if "dispatching" in job:
        require(job["dispatching"] is True and "commit_sha" in job and "run_id" not in job)
    if "run_id" in job:
        require(positive(job["run_id"]) and "commit_sha" in job)
    if "run_attempt" in job:
        require(positive(job["run_attempt"]) and "run_id" in job)
    if "receipt" in job:
        require("run_attempt" in job)
        check_batch_receipt(job["receipt"], doc, job["commit_sha"])
    return job


def check_overlap(keys):
    for path in (LOCAL / "jobs").glob("*.json"):
        job = read(path)
        require(isinstance(job, dict), "批次文件损坏")
        if "receipt" not in job:
            job = load_job(path.stem)
            if any(row["tracking_key"] in keys for row in job["request"]["items"]):
                raise Problem("存在尚未确认的请求，请先用 status 或 retry --batch-id " + path.stem)


def start_job(rows, args):
    require(1 <= len(rows) <= 500, "单批最多 500 条，请拆分提交")
    for row in rows:
        key = row["tracking_key"]
        require(not pending_path(key).exists(), "存在旧版待处理请求，请用 submit --legacy 恢复 " + key)
    check_overlap({r["tracking_key"] for r in rows})
    if args.dry_run:
        for row in rows:
            print(row["tracking_key"], "预览", compact(row))
        print("预览", len(rows))
        return 0
    client = GitHub()
    uid = str(uuid4())
    job = dict(request=dict(schema_version=1, batch_id=uid, items=rows))
    save(job_path(uid), job)
    save(LOCAL / "last-batch.json", {"batch_id": uid})
    print("批次", uid, "共", len(rows), "条", flush=True)
    return advance(job, client, args)


def submit_job(args):
    keys = list(dict.fromkeys(args.pr))
    known = submitted()["items"]
    for key in keys:
        key_parts(key)
    needed = [key for key in keys if key not in known]
    print(f"去重 {len(args.pr) - len(keys)}，跳过 {len(keys) - len(needed)}")
    if not needed:
        return 0
    matches = find_reports(set(needed))
    return start_job([from_report(key, matches) for key in needed], args)


def advance(job, client, args):
    """Persist before each uncertain side effect. status never pushes or dispatches."""
    doc = job["request"]
    uid, rows = doc["batch_id"], doc["items"]
    path = job_path(uid)
    status = args.command == "status"
    retry = args.command == "retry"
    if "commit_sha" not in job:
        require(not status, "上传未确认，请用 retry 恢复")
        job["commit_sha"] = inbox.publish(doc)
        save(path, job)
    commit = job["commit_sha"]
    if job.get("dispatching"):
        run = client.find_batch(uid, commit)
        if run:
            job["run_id"] = run
            del job["dispatching"]
            save(path, job)
        else:
            require(retry and args.redispatch, "未查到匹配运行，请稍后查询。确认未调度后可用 retry --redispatch")
    if "run_id" not in job:
        require(not status, "数据已上传，尚未触发，请用 retry 恢复")
        retry = False
        job["dispatching"] = True
        save(path, job)
        try:
            job["run_id"] = client.dispatch_batch(uid, commit, len(rows))
        except DispatchRejected:
            del job["dispatching"]
            save(path, job)
            raise
        del job["dispatching"]
        save(path, job)
        print(f"已调度 {uid}，运行 {job['run_id']}，待确认 {len(rows)}", flush=True)
        if not args.wait:
            print(f"后续核验请用 status --batch-id {uid} --wait")
            return 0
    run = job["run_id"]
    if "receipt" not in job:
        done = client.wait_run(run, batch=True, wait=args.wait)
        if not done:
            print(f"批次 {uid} 运行 {run} 处理中，待确认 {len(rows)}")
            return 0
        attempt, conclusion = done
        job["run_attempt"] = attempt
        save(path, job)
        try:
            if conclusion != "success":
                raise MissingReceipt("工作流未成功，请排查后用 retry --redispatch")
            raw = client.receipt(run, attempt, batch=True)
            try:
                receipt = check_batch_receipt(raw, doc, commit)
            except Problem as exc:
                raise MissingReceipt(str(exc)) from None
        except MissingReceipt:
            if not retry or not args.redispatch:
                raise
            # A terminal run with no usable result. Never repeat a running request.
            for field in ("run_id", "run_attempt"):
                del job[field]
            args.command = "submit"
            args.redispatch = False
            return advance(job, client, args)
        # Keep overlap protection active until deduplication data is durable.
        record_batch(receipt)
        job["receipt"] = receipt
        save(path, job)
    else:
        record_batch(job["receipt"])
    refreshed = refresh_dashboard()
    counts = Counter(row["result"] for row in job["receipt"]["items"])
    failed = set()
    for result in job["receipt"]["items"]:
        key = result["tracking_key"]
        if result["result"] == "failed":
            failed.add(key)
        print(key, result["result"], result.get("error", ""))
    print(f"批次 {uid}，运行 {run}，新建 {counts['created']}，已有 {counts['existing']}，"
          f"已闭环 {counts['closed']}，失败 {len(failed)}")
    if counts["closed"]:
        print("闭环结论请通过 sync 确认")
    if retry and failed:
        known = submitted()["items"]
        remaining = [r for r in rows if r["tracking_key"] in failed and r["tracking_key"] not in known]
        if remaining:
            args.command = "submit"
            return max(int(not refreshed), start_job(remaining, args))
        return int(not refreshed)
    return int(bool(failed) or not refreshed)


def route(args):
    if args.command == "sync":
        return sync()
    if args.command == "submit":
        if args.legacy:
            check_overlap(set(args.pr))
            return batch(args)
        return submit_job(args)
    if args.batch_id:
        uid = args.batch_id
    else:
        last = read(LOCAL / "last-batch.json")
        if isinstance(last, list) and args.command == "retry":
            check_overlap(set(last))
            return batch(args)
        require(isinstance(last, dict), "没有可恢复的 Git 批次")
        uid = last.get("batch_id")
    job = load_job(uid)
    if getattr(args, "dry_run", False):
        known = submitted()["items"]
        for row in job["request"]["items"]:
            if row["tracking_key"] not in known:
                print(row["tracking_key"], "预览", compact(row))
        return 0
    return advance(job, GitHub() if "receipt" not in job else None, args)


def sync():
    path = DATA / "closed-results.json"
    previous = read(path)
    require(previous is not None or not path.exists(), "本地闭环文件无效")
    snapshot = loads(GitHub(read_only=True).fetch(SNAPSHOT))
    result, stats = merge_snapshot(previous, snapshot)
    if result != previous:
        save(path, result)
    print("闭环同步：新增 {}，更新 {}，撤销 {}，未变化 {}".format(*stats))
    update_report_project_status(result)
    return int(not refresh_dashboard())


def update_report_project_status(snapshot):
    for path in sorted(REPORTS.rglob("analysis.json")):
        try:
            analysis = read(path)
            if apply_project_status_flags(analysis, snapshot):
                save(path, analysis, sort_keys=False)
        except (Problem, OSError) as exc:
            raise Problem(f"无法更新 {path.relative_to(REPORTS)} 的组织项目同步标记，请检查文件后重试 sync") from exc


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
    status = commands.add_parser("status", help="查询并核验批量回执，不调度", allow_abbrev=False)
    for parser_ in (retry, status):
        parser_.add_argument("--batch-id", help="指定已有批次 UUID，默认最近一次")
    for parser_ in (submit, retry):
        parser_.add_argument("--wait", action=argparse.BooleanOptionalAction, default=True,
                             help="默认等待正式回执并刷新本地看板，--no-wait 仅调度 Git 批次")
    status.add_argument("--wait", action="store_true", help="持续等待批次完成，默认只查一次")
    commands.add_parser("sync", help="只同步组织项目已确认的闭环")
    args = parser.parse_args(argv)
    if args.command == "submit" and args.legacy and not args.wait:
        parser.error("逐条协议需要等待回执，不能与 --no-wait 一起使用")
    try:
        if getattr(args, "dry_run", False):
            return route(args)
        with writer():
            return route(args)
    except Problem as exc:
        print("操作失败，" + str(exc), file=sys.stderr)
    except (OSError, ValueError, TypeError, RecursionError):
        print("操作失败，请检查本地文件、凭证配置和网络", file=sys.stderr)
    return 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
