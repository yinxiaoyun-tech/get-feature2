"""Batch jobs shared by the send and accept skills: local records, lock and recovery."""
import json
import os
import sys
import tempfile
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

import inbox
from dashboard_status import load_submitted, write_dashboard_status
from github_api import DispatchRejected, MissingReceipt
from protocol import (Problem, check_batch_receipt, check_saved, fields, loads, positive,
                      require, sha)

ROOT = Path(__file__).resolve().parents[2]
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


def guarded(route, *, dry_run=False):
    """Run one command under the writer lock unless it only reads or previews."""
    try:
        if dry_run:
            return route()
        with writer():
            return route()
    except Problem as exc:
        print("操作失败，" + str(exc), file=sys.stderr)
    except (OSError, ValueError, TypeError, RecursionError):
        print("操作失败，请检查本地文件、凭证配置和网络", file=sys.stderr)
    return 1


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


def advance(job, client, *, command, wait, redispatch=False):
    """Persist before each uncertain side effect. status never pushes or dispatches.

    Returns the exit code, the failed keys and whether the dashboard was refreshed.
    """
    doc = job["request"]
    uid, rows = doc["batch_id"], doc["items"]
    path = job_path(uid)
    status = command == "status"
    retry = command == "retry"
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
            require(retry and redispatch, "未查到匹配运行，请稍后查询。确认未调度后可用 retry --redispatch")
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
        if not wait:
            print(f"后续核验请用 status --batch-id {uid} --wait")
            return 0, set(), True
    run = job["run_id"]
    if "receipt" not in job:
        done = client.wait_run(run, batch=True, wait=wait)
        if not done:
            print(f"批次 {uid} 运行 {run} 处理中，待确认 {len(rows)}")
            return 0, set(), True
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
            if not retry or not redispatch:
                raise
            # A terminal run with no usable result. Never repeat a running request.
            for field in ("run_id", "run_attempt"):
                del job[field]
            return advance(job, client, command="submit", wait=wait)
        # Keep overlap protection active until deduplication data is durable.
        record_batch(receipt)
        job["receipt"] = receipt
        save(path, job)
    else:
        record_batch(job["receipt"])
    refreshed = refresh_dashboard()
    counts = Counter(row["result"] for row in job["receipt"]["items"])
    failed = {row["tracking_key"] for row in job["receipt"]["items"] if row["result"] == "failed"}
    for result in job["receipt"]["items"]:
        print(result["tracking_key"], result["result"], result.get("error", ""))
    print(f"批次 {uid}，运行 {run}，新建 {counts['created']}，已有 {counts['existing']}，"
          f"已闭环 {counts['closed']}，失败 {len(failed)}")
    if counts["closed"]:
        print("闭环结论请通过 sync 确认")
    return int(bool(failed) or not refreshed), failed, refreshed
