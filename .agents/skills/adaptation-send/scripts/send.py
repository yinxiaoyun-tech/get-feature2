"""Send selected upstream PRs to the organization tracker. Local, explicit entry point."""
import argparse
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from uuid import uuid4

# Keep offline previews and exports read-only even when importing the shared modules.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tracking/lib"))
import jobs
from github_api import GitHub
from protocol import Problem, compact, key_parts, positive, project, require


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


def start_job(rows, args):
    require(1 <= len(rows) <= 500, "单批最多 500 条，请拆分提交")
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
        return submit_job(args)
    if args.batch_id:
        uid = args.batch_id
    else:
        last = jobs.read(jobs.LOCAL / "last-batch.json")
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
    return jobs.guarded(lambda: route(args),
                        dry_run=args.command == "export" or args.dry_run)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
