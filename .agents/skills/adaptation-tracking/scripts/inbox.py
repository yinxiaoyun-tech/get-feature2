"""Upload exactly one JSON blob without touching a user checkout, index or hooks."""
import base64
import json
import os
import subprocess
import tempfile
from uuid import UUID

from protocol import Problem, require, sha
from tracking_credentials import REPO, resolve

REMOTE = f"https://github.com/{REPO}.git"
REF = "refs/heads/inbox"


def batch_id(value):
    try:
        if isinstance(value, str) and str(UUID(value)) == value:
            return value
    except ValueError:
        pass
    raise Problem("批次编号无效")


def publish(doc):
    token = resolve("ADAPTATION_TRACKING_GIT_TOKEN")
    uid = batch_id(doc["batch_id"])
    path = f"requests/{uid}.json"
    data = (json.dumps(doc, ensure_ascii=False, sort_keys=True, allow_nan=False,
                       separators=(",", ":")) + "\n").encode()
    require(len(data) <= 32 * 1024 * 1024, "批次文件过大，请分批提交")
    auth = base64.b64encode(("x-access-token:" + token).encode()).decode()
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith(("GIT_", "ADAPTATION_TRACKING_"))}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_COUNT="1",
               GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
               GIT_CONFIG_VALUE_0="Authorization: Basic " + auth, GIT_TERMINAL_PROMPT="0",
               GIT_AUTHOR_NAME="Adaptation Tracker", GIT_COMMITTER_NAME="Adaptation Tracker",
               GIT_AUTHOR_EMAIL="tracker@example.invalid", GIT_COMMITTER_EMAIL="tracker@example.invalid")

    with tempfile.TemporaryDirectory() as directory:
        def git(*args, data=b""):
            try:
                return subprocess.run(["git", "-c", "http.followRedirects=false", *args],
                                      cwd=directory, env=env, capture_output=True, input=data,
                                      timeout=120, check=True).stdout.decode("ascii").strip()
            except (OSError, UnicodeError, subprocess.SubprocessError):
                raise Problem("inbox 操作未确认，请检查 Git、权限或分支冲突后用 retry 恢复") from None

        git("init", "--bare", "--template=", "--object-format=sha1", ".")
        parents = []
        blob = git("hash-object", "-w", "--stdin", data=data)
        if git("ls-remote", "--heads", REMOTE, REF):
            git("fetch", "--no-tags", "--depth=1", "--filter=blob:none", REMOTE, REF)
            head = git("rev-parse", "FETCH_HEAD")
            sha(head)
            existing = git("ls-tree", head, "--", path)
            if existing:
                require(existing == f"100644 blob {blob}\t{path}", "批次文件已存在且内容不同")
                return head  # A previous push succeeded but its response may have been lost.
            git("read-tree", head)
            parents = ["-p", head]
        git("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}")
        commit = git("commit-tree", git("write-tree"), *parents, "-m", "Tracking batch " + uid)
        sha(commit)
        # Fast-forward only. A concurrent writer cannot be overwritten.
        git("push", REMOTE, f"{commit}:{REF}")
        return commit
