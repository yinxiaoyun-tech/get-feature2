#!/usr/bin/env python3
"""Collect merged GitHub PRs and cache source diffs for a local date range."""

import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, time as midnight, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from uuid import uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

API = "https://api.github.com"
DEFAULT_REPOS = ("vllm-project/vllm", "sgl-project/sglang")
SECOND = timedelta(seconds=1)
PAGE_SIZE = 100
SEARCH_LIMIT = 1000
DIFF_LIMIT = 8 * 1024 * 1024


def get_bytes(url, *, api=False, accept="application/vnd.github+json", limit=None):
    headers = {"User-Agent": "upstream-feature-radar"}
    if api:
        headers["Accept"] = accept
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers=headers), timeout=25) as response:
                data = response.read(limit + 1) if limit is not None else response.read()
            if limit is not None and len(data) > limit:
                raise ValueError(f"response exceeds {limit} bytes")
            return data
        except HTTPError as exc:
            if exc.code not in (403, 429, 500, 502, 503, 504) or attempt == 2:
                raise
            retry_after = exc.headers.get("Retry-After", "")
            if exc.headers.get("X-RateLimit-Remaining") == "0":
                raise
            if exc.code == 403 and not retry_after:
                raise
            delay = int(retry_after) if retry_after.isdecimal() else 2 ** attempt
            if delay > 15:
                raise
            time.sleep(delay)
        except (TimeoutError, URLError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def get_json(path, **query):
    suffix = "?" + urlencode(query) if query else ""
    return json.loads(get_bytes(API + path + suffix, api=True))


def timestamp(dt):
    return dt.isoformat(timespec="seconds").replace("+00:00", "Z")


def zone_for(name):
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError:
        if name == "Asia/Shanghai":
            # Supported PR history is after Shanghai stopped changing its offset.
            return timezone(timedelta(hours=8))
        if name == "UTC":
            return timezone.utc
        raise


def window(first, last, zone):
    start = datetime.combine(first, midnight.min, zone).astimezone(timezone.utc)
    end = datetime.combine(last + timedelta(days=1), midnight.min, zone)
    return start, end.astimezone(timezone.utc)


def merged_search(repo, start, stop):
    query = f"repo:{repo} is:pr is:merged merged:{timestamp(start)}..{timestamp(stop - SECOND)}"
    first = get_json("/search/issues", q=query, per_page=PAGE_SIZE, page=1)
    total = first["total_count"]
    if total >= SEARCH_LIMIT or first["incomplete_results"]:
        seconds = int((stop - start).total_seconds())
        if seconds <= 1:
            raise ValueError(f"GitHub search remains incomplete for {query}")
        middle = start + timedelta(seconds=seconds // 2)
        return {**merged_search(repo, start, middle), **merged_search(repo, middle, stop)}

    rows = list(first["items"])
    for page in range(2, (total + PAGE_SIZE - 1) // PAGE_SIZE + 1):
        data = get_json("/search/issues", q=query, per_page=PAGE_SIZE, page=page)
        if data["incomplete_results"] or data["total_count"] != total:
            raise ValueError(f"GitHub search changed during pagination for {query}")
        rows.extend(data["items"])
    items = {row["number"]: row for row in rows}
    if len(items) != total or len(rows) != total:
        raise ValueError(f"GitHub search returned {len(items)} distinct PRs of {total}")
    return items


def pull_details(repo, pending, start, stop):
    details = {}
    # Use the recent-updates list for bulk enrichment on daily runs. For older
    # backfills, fetching the found PRs directly avoids scanning months of updates.
    recent = datetime.now(timezone.utc) - stop <= timedelta(days=3)
    if recent:
        for page in range(1, 9):
            if pending <= details.keys():
                break
            rows = get_json(f"/repos/{repo}/pulls", state="closed", sort="updated",
                            direction="desc", per_page=PAGE_SIZE, page=page)
            for row in rows:
                if row["number"] in pending:
                    details[row["number"]] = row
            if len(rows) < PAGE_SIZE or rows[-1]["updated_at"] < timestamp(start):
                break
    for number in sorted(pending - details.keys()):
        try:
            details[number] = get_json(f"/repos/{repo}/pulls/{number}")
        except (HTTPError, URLError, TimeoutError, ValueError) as exc:
            details[number] = {"detail_error": str(exc)}
            if isinstance(exc, HTTPError) and exc.code in (403, 429):
                break
    return details


def write_atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    try:
        temp.write_bytes(data)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def write_json(path, data):
    write_atomic(path, (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())


def download_diff(repo, number):
    try:
        return get_bytes(f"https://patch-diff.githubusercontent.com/raw/{repo}/pull/{number}.diff",
                         limit=DIFF_LIMIT)
    except (HTTPError, URLError, TimeoutError):
        return get_bytes(f"{API}/repos/{repo}/pulls/{number}", api=True,
                         accept="application/vnd.github.diff", limit=DIFF_LIMIT)


def cache_diff(output, row):
    repo, number = row["repo"], row["number"]
    revision = row.get("merge_sha")
    file_key = f"{number}-{revision}.diff" if revision else f"{number}.diff"
    path = output / "diffs" / repo / file_key
    try:
        raw = path.read_bytes() if revision and path.is_file() else download_diff(repo, number)
        files = []
        for line in raw.decode("utf-8", errors="replace").splitlines():
            if line.startswith("diff --git "):
                files.append(line.removeprefix("diff --git "))
        expected = row.get("changed_files")
        if not files and expected != 0:
            raise ValueError("no file headers in diff")
        if not path.is_file() or not revision:
            write_atomic(path, raw)
        row.update(diff_path=path.relative_to(output).as_posix(), diff_file_headers=files,
                   diff_status="partial" if expected is not None and len(files) != expected
                   else "available")
    except (HTTPError, URLError, TimeoutError, OSError, ValueError) as exc:
        row.update(diff_status="unavailable", diff_error=str(exc))
    return row


def collect_repo(repo, start, stop, output, workers):
    items = merged_search(repo, start, stop)
    detail_error = None
    try:
        details = pull_details(repo, set(items), start, stop)
    except (HTTPError, URLError, TimeoutError, ValueError) as exc:
        details = {}
        detail_error = str(exc)
    prs, unresolved = [], []
    for number, item in items.items():
        detail = details.get(number, {})
        merged_at = detail.get("merged_at") or item["pull_request"].get("merged_at")
        if not merged_at:
            unresolved.append(number)
            continue
        if not timestamp(start) <= merged_at < timestamp(stop):
            continue
        prs.append({
            "repo": repo, "number": number, "url": f"https://github.com/{repo}/pull/{number}",
            "title": detail.get("title", item["title"]),
            "body": detail.get("body", item.get("body")) or "",
            "labels": [label["name"] for label in detail.get("labels", item["labels"])],
            "merged_at": merged_at, "base": (detail.get("base") or {}).get("ref"),
            "merge_sha": detail.get("merge_commit_sha"),
            "head_sha": (detail.get("head") or {}).get("sha"),
            "changed_files": detail.get("changed_files"),
            "detail_error": detail.get("detail_error", detail_error if not detail else None),
        })
    prs.sort(key=lambda row: (row["merged_at"], row["number"]))
    with ThreadPoolExecutor(max_workers=workers) as executor:
        prs = list(executor.map(lambda row: cache_diff(output, row), prs))
    summary = {
        "repo": repo, "listing_status": "partial" if len(prs) != len(items) else "complete",
        "search_matches": len(items), "merged_count": len(prs),
        "unresolved": unresolved, "missing_details": sum(not pr["merge_sha"] for pr in prs),
        "diffs_available": sum(pr["diff_status"] == "available" for pr in prs), "prs": prs,
    }
    if detail_error:
        summary["detail_error"] = detail_error
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat, help="First local date, default yesterday")
    parser.add_argument("--through", type=date.fromisoformat, help="Last local date, inclusive")
    parser.add_argument("--timezone", default="Asia/Shanghai")
    parser.add_argument("--repo", action="append", help="GitHub OWNER/REPO, repeatable")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    try:
        zone = zone_for(args.timezone)
    except ZoneInfoNotFoundError:
        parser.error("timezone not available in the local IANA database; install tzdata")
    first = args.date or (datetime.now(zone).date() - timedelta(days=1))
    last = args.through or first
    if last < first:
        parser.error("--through must be on or after --date")
    repos = tuple(dict.fromkeys(args.repo or DEFAULT_REPOS))
    if any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+", repo)
           or repo.split("/")[1] in (".", "..") for repo in repos):
        parser.error("--repo must use OWNER/REPO")
    start, stop = window(first, last, zone)
    manifest = {
        "schema_version": 1, "timezone": args.timezone, "first_date": str(first),
        "last_date": str(last), "utc_start": timestamp(start), "utc_end_exclusive": timestamp(stop),
        "collected_at": timestamp(datetime.now(timezone.utc)), "repositories": [],
    }
    for repo in repos:
        try:
            result = collect_repo(repo, start, stop, args.out, args.workers)
        except (HTTPError, URLError, TimeoutError, OSError, ValueError) as exc:
            result = {"repo": repo, "listing_status": "failed", "error": str(exc), "prs": []}
        manifest["repositories"].append(result)
        write_json(args.out / "capture.json", manifest)
        print(f"{repo}: {result['listing_status']}, merged={result.get('merged_count')}, "
              f"diffs={result.get('diffs_available')}, missing_details={result.get('missing_details')}"
              + (f", {result['error']}" if "error" in result else ""), flush=True)
    return 0 if all(
        repo["listing_status"] == "complete" and repo["missing_details"] == 0
        and repo["diffs_available"] == repo["merged_count"]
        for repo in manifest["repositories"]
    ) else 1


if __name__ == "__main__":
    sys.exit(main())
