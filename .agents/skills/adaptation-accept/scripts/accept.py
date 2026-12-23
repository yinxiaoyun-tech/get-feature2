"""Accept verified results from the organization tracker. Local, explicit entry point."""
import argparse
import sys
from pathlib import Path

# Keep offline reads read-only even when importing the shared modules.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tracking/lib"))
import jobs
from github_api import RECORDS, SNAPSHOT, GitHub, MissingRecords
from project_status import apply_project_status_flags
from protocol import Problem, loads, merge_snapshot, require


def update_report_project_status(snapshot):
    for path in sorted(jobs.REPORTS.rglob("analysis.json")):
        try:
            analysis = jobs.read(path)
            if apply_project_status_flags(analysis, snapshot):
                jobs.save(path, analysis, sort_keys=False)
        except (Problem, OSError) as exc:
            raise Problem(f"无法更新 {path.relative_to(jobs.REPORTS)} 的组织项目同步标记，请检查文件后重试 sync") from exc


def sync_snapshot(gh, *, records=False):
    path = jobs.DATA / ("adaptation-records.json" if records else "closed-results.json")
    label = "适配记录" if records else "闭环"
    previous = jobs.read(path)
    require(previous is not None or not path.exists(), f"本地{label}文件无效")
    snapshot = loads(gh.fetch(RECORDS if records else SNAPSHOT))
    result, stats = merge_snapshot(previous, snapshot, records=records)
    if result != previous:
        jobs.save(path, result)
    print(label + "同步：新增 {}，更新 {}，撤销 {}，未变化 {}".format(*stats))
    return result


def sync():
    gh = GitHub(read_only=True)
    failed = False
    # A stale or unavailable snapshot must not prevent withdrawals in the other one.
    for records, label in ((False, "闭环"), (True, "适配记录")):
        try:
            result = sync_snapshot(gh, records=records)
            if not records:
                update_report_project_status(result)
        except MissingRecords as exc:
            if failed or (jobs.DATA / "adaptation-records.json").exists():
                failed = True
                print(f"{exc}，保留原记录", file=sys.stderr)
            else:
                print(f"{exc}，本次仅同步闭环", file=sys.stderr)
        except (Problem, OSError) as exc:
            failed = True
            reason = str(exc) if isinstance(exc, Problem) else "本地读写失败"
            print(f"{label}同步失败，{reason}", file=sys.stderr)
    return int(not jobs.refresh_dashboard() or failed)


def route(args):
    if args.command == "sync":
        return sync()
    if args.batch_id:
        uid = args.batch_id
    else:
        last = jobs.read(jobs.LOCAL / "last-batch.json")
        require(isinstance(last, dict), "没有可恢复的 Git 批次")
        uid = last.get("batch_id")
    job = jobs.load_job(uid)
    return jobs.advance(job, GitHub() if "receipt" not in job else None,
                        command="status", wait=args.wait)[0]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    status = commands.add_parser("status", help="查询并核验批量回执，不调度", allow_abbrev=False)
    status.add_argument("--batch-id", help="指定已有批次 UUID，默认最近一次")
    status.add_argument("--wait", action="store_true", help="持续等待批次完成，默认只查一次")
    commands.add_parser("sync", help="同步已发布的闭环和实际适配记录")
    args = parser.parse_args(argv)
    return jobs.guarded(lambda: route(args))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
