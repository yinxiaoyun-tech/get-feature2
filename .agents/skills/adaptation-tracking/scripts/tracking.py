"""Explicit, local-only entry point for adaptation tracking."""
import argparse
import json
import os
import sys
import tempfile
from collections import Counter, defaultdict
from contextlib import contextmanager
from pathlib import Path

# Keep offline previews read-only even when importing sibling modules.
sys.dont_write_bytecode = True
from github_api import GitHub, MissingReceipt, SNAPSHOT
from protocol import (Problem, check_receipt, check_saved, fields, key_parts, loads,
                      merge_snapshot, positive, project, require, timestamp)

ROOT = Path(__file__).resolve().parents[4]
REPORTS = ROOT / "reports"
DATA = ROOT / "tracking"
LOCAL = DATA / ".local"


def read(path, default=None):
    try:
        return loads(path.read_bytes())
    except FileNotFoundError:
        return default


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                      dir=path.parent, delete=False)
    name = Path(tmp.name)
    try:
        with tmp:
            json.dump(value, tmp, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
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
    data = read(DATA / "submitted.json", {"schema_version": 1, "items": {}})
    fields(data, "schema_version items")
    require(isinstance(data["items"], dict))
    for key, record in data["items"].items():
        key_parts(key)
        fields(record, "submitted_at")
        timestamp(record["submitted_at"])
    return data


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
            record = {"submitted_at": receipt["submitted_at"]}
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
    return int(bool(counts["失败"] or counts["待确认"]))


def sync():
    path = DATA / "closed-results.json"
    previous = read(path)
    require(previous is not None or not path.exists(), "本地闭环文件无效")
    snapshot = loads(GitHub(read_only=True).fetch(SNAPSHOT))
    result, stats = merge_snapshot(previous, snapshot)
    if result != previous:
        save(path, result)
    print("闭环同步：新增 {}，更新 {}，撤销 {}，未变化 {}".format(*stats))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    submit = commands.add_parser("submit", help="只推送明确指定的上游 PR", allow_abbrev=False)
    submit.add_argument("--pr", required=True, action="extend", nargs="+", metavar="OWNER/REPO#N")
    submit.add_argument("--dry-run", action="store_true", help="仅离线预览")
    retry = commands.add_parser("retry", help="恢复上一批失败或未确认的 PR", allow_abbrev=False)
    retry.add_argument("--dry-run", action="store_true", help="仅离线预览上批待处理项")
    commands.add_parser("sync", help="只同步经审核的适配闭环")
    args = parser.parse_args(argv)
    try:
        if getattr(args, "dry_run", False):
            return batch(args)
        with writer():
            return sync() if args.command == "sync" else batch(args)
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
