"""Narrow GitHub REST client for the organization tracker."""
import io
import time
import zipfile
from email.utils import parsedate_to_datetime
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from protocol import Problem, compact, loads, positive, require

from tracking_credentials import REPO, resolve

API = f"https://api.github.com/repos/{REPO}"
DISPATCH = "/actions/workflows/receive-pr.yml/dispatches"
BATCH_WORKFLOW = "/actions/workflows/receive-batch.yml"
SNAPSHOT = "/contents/data/closed-results.json?ref=main"
RECORDS = "/contents/data/adaptation-records.json?ref=main"
ZIP_LIMIT = 1024 * 1024
RECEIPT_LIMIT = 16 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class DispatchRejected(Problem):
    pass


class MissingReceipt(Problem):
    pass


class MissingRecords(Problem):
    """An older tracker may not yet have deployed the technical snapshot."""


def read_limited(response, limit):
    data = response.read(limit + 1)
    require(len(data) <= limit, "响应过大")
    return data


def unpack(raw, batch=False):
    filename = "batch-receipt.json" if batch else "tracking-receipt.json"
    limit = ZIP_LIMIT if batch else RECEIPT_LIMIT
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            entries = archive.infolist()
            require(len(entries) == 1 and entries[0].orig_filename == filename
                    and entries[0].file_size <= limit, "回执 ZIP 内容或大小无效")
            with archive.open(entries[0]) as stream:
                return loads(read_limited(stream, limit))
    except Problem:
        raise
    except Exception:
        raise Problem("回执 ZIP 损坏或不受支持") from None


def rate_delay(headers):
    retry = headers.get("Retry-After")
    if retry:
        try:
            return max(1, int(retry))
        except ValueError:
            try:
                return max(1, parsedate_to_datetime(retry).timestamp() - time.time())
            except (ValueError, TypeError, OverflowError):
                return 60
    if headers.get("X-RateLimit-Remaining") == "0":
        try:
            return max(1, int(headers.get("X-RateLimit-Reset", "")) - time.time())
        except ValueError:
            return 60
    return None


class GitHub:
    def __init__(self, read_only=False):
        self.token = (resolve("ADAPTATION_TRACKING_READ_TOKEN", "ADAPTATION_TRACKING_TOKEN")
                      if read_only else resolve("ADAPTATION_TRACKING_TOKEN"))
        self.opener = build_opener(NoRedirect())
        self.resume_at = 0

    def _once(self, path, body, artifact):
        headers = {"User-Agent": "get-feature2-adaptation-tracking",
                   "X-GitHub-Api-Version": "2026-03-10",
                   "Accept": "application/vnd.github.raw+json" if path in (SNAPSHOT, RECORDS)
                   else "application/vnd.github+json"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        request = Request(API + path, data=body, headers=headers)
        request.add_unredirected_header("Authorization", "Bearer " + self.token)
        try:
            with self.opener.open(request, timeout=20) as response:
                return read_limited(response, ZIP_LIMIT if artifact else 32 * 1024 * 1024)
        except HTTPError as exc:
            if not artifact or exc.code not in (301, 302, 303, 307, 308):
                raise
            location = exc.headers.get("Location", "")
            exc.close()
        # A fresh request has no GitHub headers. Never follow another redirect.
        url = urlsplit(location)
        require(url.scheme == "https" and url.hostname and url.username is None
                and url.port in (None, 443), "Artifact 下载地址不安全")
        with self.opener.open(Request(location), timeout=20) as response:
            return read_limited(response, ZIP_LIMIT)

    def fetch(self, path, body=None, artifact=False):
        require(time.monotonic() >= self.resume_at, "仍在限流期，请稍后重试")
        for attempt in range(3):
            delay = 2 ** attempt
            try:
                return self._once(path, body, artifact)
            except HTTPError as exc:
                with exc:
                    wait = rate_delay(exc.headers)
                    code = exc.code
                if code == 404 and path == RECORDS:
                    raise MissingRecords("未找到适配记录快照，请检查组织部署和读取权限") from None
                if code == 429 or (code == 403 and wait is not None):
                    wait = wait or 60
                    if wait > 30 or attempt == 2:
                        self.resume_at = time.monotonic() + min(wait, 86400)
                        raise Problem("GitHub 限流，请稍后重试") from None
                elif code not in (408, 500, 502, 503, 504):
                    raise Problem(f"GitHub HTTP {code}，请检查授权和资源是否可用") from None
                if wait is not None:
                    require(wait <= 30, "服务要求延后重试")
                    delay = max(delay, wait)
            except (OSError, HTTPException):
                pass
            except (ValueError, OverflowError):
                raise Problem("请求或下载地址格式错误") from None
            if attempt < 2:
                time.sleep(delay)
        raise Problem("网络超时或服务不可用，重试次数已用尽")

    def dispatch(self, payload):
        body = compact({"ref": "main", "inputs": {"payload": compact(payload)}}).encode("utf-8")
        raw = self.fetch(DISPATCH, body)
        reply = loads(raw) if raw else None
        require(isinstance(reply, dict) and positive(reply.get("workflow_run_id")),
                "未获得 workflow_run_id，无法确认调度")
        return reply["workflow_run_id"]

    def dispatch_batch(self, uid, sha, count):
        inputs = dict(batch_id=uid, commit_sha=sha, expected_count=str(count))
        body = compact({"ref": "main", "inputs": inputs}).encode()
        # Never replay a POST on timeout. Reconcile by the unique run-name.
        try:
            raw = self._once(BATCH_WORKFLOW + "/dispatches", body, False)
        except HTTPError as exc:
            exc.close()
            if exc.code in (400, 401, 403, 404, 422, 429):
                raise DispatchRejected(f"批次调度被拒绝 HTTP {exc.code}，检查权限、工作流或限流后重试") from None
            raise Problem("调度结果未知，请用 status 核对") from None
        except (OSError, HTTPException):
            raise Problem("调度响应丢失，请用 status 核对") from None
        reply = loads(raw)
        require(isinstance(reply, dict) and positive(reply.get("workflow_run_id")),
                "未取得运行编号，请用 status 核对")
        return reply["workflow_run_id"]

    def find_batch(self, uid, sha):
        for page in range(1, 11):
            path = BATCH_WORKFLOW + f"/runs?branch=main&event=workflow_dispatch&per_page=100&page={page}"
            response = loads(self.fetch(path))
            require(isinstance(response, dict) and isinstance(response.get("workflow_runs"), list))
            rows = response["workflow_runs"]
            for row in rows:
                require(isinstance(row, dict))
                if row.get("display_title") == f"tracking {uid} {sha}" and positive(row.get("id")):
                    return row["id"]
            if len(rows) < 100:
                return None
        raise Problem("超过可核对的运行范围，请人工确认")

    def wait_run(self, run_id, *, wait=True, batch=False):
        deadline = time.monotonic() + (2100 if batch else 900)
        polls = 150 if batch else 33
        for poll in range(polls):
            run = loads(self.fetch(f"/actions/runs/{run_id}"))
            require(isinstance(run, dict) and run.get("id") == run_id and positive(run["id"]),
                    "工作流运行编号不匹配")
            if run.get("status") == "completed":
                require(positive(run.get("run_attempt")), "缺少有效的运行尝试次数")
                return run["run_attempt"], run.get("conclusion")
            if not wait:
                return None
            delay = (5 if poll < 12 else 15) if batch else min(5 * 2 ** poll, 30)
            if poll + 1 == polls or time.monotonic() + delay > deadline:
                break
            time.sleep(delay)
        raise Problem("工作流等待超时，下次先查询原运行")

    def receipt(self, run_id, attempt, *, batch=False):
        prefix = "batch" if batch else "tracking"
        name = f"{prefix}-receipt-{run_id}-{attempt}"
        matches = []
        for page in range(1, 101):
            path = f"/actions/runs/{run_id}/artifacts?per_page=100&page={page}"
            data = loads(self.fetch(path))
            require(isinstance(data, dict) and isinstance(data.get("artifacts"), list),
                    "Artifact 清单无效")
            entries = data["artifacts"]
            for entry in entries:
                require(isinstance(entry, dict))
                if entry.get("name") == name:
                    matches.append(entry)
            total = data.get("total_count")
            if total is None:
                if len(entries) < 100:
                    break
            else:
                require(type(total) is int and total >= 0, "Artifact 数量无效")
                if page * 100 >= total:
                    break
        else:
            raise Problem("Artifact 分页超过上限")
        if not matches or (len(matches) == 1 and matches[0].get("expired") is True):
            raise MissingReceipt("正式回执缺失或已过期")
        require(len(matches) == 1 and matches[0].get("expired") is False
                and positive(matches[0].get("id")), "正式回执重复或元数据无效")
        artifact = matches[0]
        if "workflow_run" in artifact:
            require(isinstance(artifact["workflow_run"], dict)
                    and artifact["workflow_run"].get("id") == run_id, "Artifact 运行编号不匹配")
        raw = self.fetch(f"/actions/artifacts/{artifact['id']}/zip", artifact=True)
        try:
            return unpack(raw, batch)
        except Problem as exc:
            raise MissingReceipt(str(exc)) from None
