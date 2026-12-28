"""Offline tests for Git transport, batch dispatch and durable recovery."""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from contextlib import ExitStack, redirect_stdout, redirect_stderr
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
for folder in ("tracking/lib", ".agents/skills/adaptation-send/scripts",
               ".agents/skills/adaptation-accept/scripts"):
    sys.path.insert(0, str(ROOT / folder))
import accept as a
import github_api as api
import inbox
import jobs
import protocol as p
import send as s
import tracking_credentials as creds

V, S = "vllm-project/vllm#72925", "sgl-project/sglang#51065"
SHA = "a" * 40


class Credentials(unittest.TestCase):
    def test_manager_first_for_actions_git_and_snapshot(self):
        env = dict(ADAPTATION_TRACKING_TOKEN="actions",
                   ADAPTATION_TRACKING_GIT_TOKEN="git",
                   ADAPTATION_TRACKING_READ_TOKEN="read")
        with patch.dict(os.environ, env), patch.object(creds, "from_manager", return_value="managed"):
            self.assertEqual(api.GitHub().token, "managed")
            self.assertEqual(api.GitHub(read_only=True).token, "managed")
            self.assertEqual(inbox.resolve("ADAPTATION_TRACKING_GIT_TOKEN"), "managed")

    def test_manager_request_is_noninteractive_and_scoped(self):
        with patch.object(subprocess, "run") as run:
            run.return_value.stdout = b"username=user\r\npassword=mock=value\r\n"
            self.assertEqual(creds.from_manager(), "mock=value")
            options = run.call_args.kwargs
            self.assertEqual(options["env"]["GCM_INTERACTIVE"], "never")
            self.assertEqual(options["env"]["GIT_TERMINAL_PROMPT"], "0")
            self.assertEqual(options["input"], b"protocol=https\nhost=github.com\n"
                             b"path=ascend-feature-tracking/adaptation-tracker.git\n\n")

    def test_unavailable_manager_falls_back_without_leaking_errors(self):
        with patch.object(subprocess, "run", side_effect=OSError("sensitive")), \
                patch.dict(os.environ, ADAPTATION_TRACKING_TOKEN="fallback"):
            self.assertEqual(api.GitHub().token, "fallback")
            with self.assertRaises(p.Problem) as error:
                creds.resolve()
            self.assertNotIn("sensitive", str(error.exception))


class GitTransport(unittest.TestCase):
    def test_orphan_branch_append_recover_and_conflict(self):
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as directory:
            repo = Path(directory) / "local.git"
            env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
            env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

            def git(*args):
                return subprocess.check_output(["git", "-C", str(repo), *args], env=env)

            subprocess.run(["git", "init", "--quiet", "--bare", str(repo)], check=True, env=env)
            git("config", "uploadpack.allowFilter", "true")
            doc = dict(schema_version=1, batch_id=str(uuid4()), items=[{"title": "测试"}])
            name = "requests/" + doc["batch_id"] + ".json"
            with patch.object(inbox, "REMOTE", repo.as_uri()), \
                    patch.object(creds, "from_manager", return_value=None), \
                    patch.dict(os.environ, ADAPTATION_TRACKING_GIT_TOKEN="mock"):
                first = inbox.publish(doc)
                self.assertEqual(inbox.publish(json.loads(json.dumps(doc, sort_keys=True))), first)
                second = inbox.publish(dict(doc, batch_id=str(uuid4())))
                self.assertNotEqual(first, second)
                with self.assertRaises(p.Problem):
                    inbox.publish(dict(doc, items=[]))
            self.assertEqual(git("rev-list", "--count", "inbox").strip(), b"2")
            self.assertEqual(git("branch", "--format=%(refname:short)").strip(), b"inbox")
            self.assertEqual(git("ls-tree", "--name-only", "-r", first).decode().strip(), name)
            self.assertEqual(json.loads(git("show", first + ":" + name)), doc)
            self.assertEqual(json.loads(git("show", second + ":" + name)), doc)


class Batch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matches = s.find_reports({V, S})

    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        root = Path(stack.enter_context(tempfile.TemporaryDirectory())) / "tracking"
        self.overlay = root.parent / "analysis-dashboard" / "tracking-data.js"
        self.overlay.parent.mkdir()
        stack.enter_context(patch.multiple(jobs, LOCAL=root / ".local", DATA=root))
        stack.enter_context(patch.object(s, "find_reports", return_value=self.matches))
        self.manager = stack.enter_context(patch.object(creds, "from_manager", return_value=None))
        self.publish = stack.enter_context(patch.object(inbox, "publish", return_value=SHA))
        self.factory = stack.enter_context(patch.object(s, "GitHub"))
        stack.enter_context(patch.object(a, "GitHub", self.factory))
        self.client = self.factory.return_value
        self.client.dispatch_batch.return_value = 123
        self.client.wait_run.return_value = (2, "success")
        self.client.receipt.side_effect = self.receipt
        self.failed = set()

    def receipt(self, run, attempt, batch):
        self.assertTrue(batch)
        doc = self.publish.call_args.args[0]
        results = []
        for row in reversed(doc["items"]):
            key = row["tracking_key"]
            result = dict(schema_version=1, tracking_key=key, request_id=row["request_id"],
                          submitted_at="2026-12-14T09:00:00Z", result="created")
            if key in self.failed:
                result.update(result="failed", error="sensitive")
            results.append(result)
        return dict(schema_version=1, batch_id=doc["batch_id"], commit_sha=SHA, items=results)

    def cli(self, *args, code=0):
        out = io.StringIO()
        with redirect_stderr(out), redirect_stdout(out):
            status = (a.main if args[0] == "status" else s.main)(args)
        self.assertEqual(status, code, out.getvalue())
        self.assertNotIn("sensitive", out.getvalue())
        return out.getvalue()

    def test_default_submit_waits_and_refreshes_dashboard(self):
        self.cli("submit", "--pr", V, S, V)
        self.client.wait_run.assert_called_once_with(123, batch=True, wait=True)
        self.client.receipt.assert_called_once_with(123, 2, batch=True)
        self.assertEqual(set(jobs.submitted()["items"]), {V, S})
        data = json.loads(self.overlay.read_text(encoding="utf-8").split(" = ", 1)[1].strip().removesuffix(";"))
        self.assertEqual({k: v["status"] for k, v in data.items()}, {V: "评估中", S: "评估中"})
        self.assertEqual({k: v["trackingStatus"] for k, v in data.items()},
                         {V: "评估中", S: "评估中"})
        self.publish.assert_called_once()

    def test_wait_timeout_resumes_same_run(self):
        self.client.wait_run.side_effect = p.Problem("工作流等待超时")
        self.cli("submit", "--pr", V, code=1)
        self.assertFalse(jobs.submitted()["items"])
        self.assertFalse(self.overlay.exists())
        self.client.wait_run.side_effect = None
        self.cli("status", "--wait")
        self.assertIn(V, jobs.submitted()["items"])
        self.assertTrue(self.overlay.exists())
        self.client.dispatch_batch.assert_called_once()
        self.publish.assert_called_once()

    def test_dashboard_failure_does_not_resubmit(self):
        with patch.object(jobs, "write_dashboard_status", side_effect=OSError):
            self.cli("submit", "--pr", V, code=1)
        self.assertIn(V, jobs.submitted()["items"])
        self.cli("status")
        self.assertTrue(self.overlay.exists())
        self.client.receipt.assert_called_once()
        self.client.dispatch_batch.assert_called_once()
        self.publish.assert_called_once()

    def test_async_then_status_and_replay(self):
        self.cli("submit", "--pr", V, S, V, "--no-wait")
        uid = self.publish.call_args.args[0]["batch_id"]
        self.client.dispatch_batch.assert_called_once_with(uid, SHA, 2)
        self.client.wait_run.assert_not_called()
        self.cli("submit", "--pr", V, code=1)
        self.cli("submit", "--legacy", "--pr", S, code=1)
        self.client.wait_run.return_value = None
        self.cli("status")
        self.client.wait_run.assert_called_once_with(123, batch=True, wait=False)
        self.assertFalse(jobs.submitted()["items"])
        self.assertFalse(self.overlay.exists())
        self.client.wait_run.return_value = (3, "success")
        self.cli("status", "--batch-id", uid, "--wait")
        self.cli("retry")
        self.client.receipt.assert_called_once_with(123, 3, batch=True)
        self.assertEqual(set(jobs.submitted()["items"]), {V, S})
        self.publish.assert_called_once()

    def test_restore_created_status_from_cached_receipt_only(self):
        self.failed.add(S)
        self.cli("submit", "--pr", V, S, "--wait", code=1)
        before = self.overlay.read_bytes()
        at = jobs.submitted()["items"][V]["submitted_at"]
        old = {key: {"submitted_at": at} for key in (V, S)}
        jobs.save(jobs.DATA / "submitted.json", dict(schema_version=1, items=old))
        self.overlay.unlink()
        self.factory.reset_mock()
        self.cli("status", code=1)
        self.factory.assert_not_called()
        self.publish.assert_called_once()
        self.assertEqual(self.overlay.read_bytes(), before)
        data = json.loads(before.decode().split(" = ", 1)[1].strip().removesuffix(";"))
        self.assertEqual(data, {V: {"status": "评估中", "at": at, "trackingStatus": "评估中",
                                    "closure": "适配中"}})
        self.assertEqual(jobs.submitted()["items"][S], old[S])

    def test_failed_submission_save_keeps_overlap_protection(self):
        self.cli("submit", "--pr", V, "--no-wait")
        with patch.object(jobs, "record_batch", side_effect=OSError):
            self.cli("status", code=1)
        self.assertFalse(self.overlay.exists())
        self.cli("submit", "--pr", V, code=1)
        self.cli("status")
        self.assertIn(V, jobs.submitted()["items"])
        self.publish.assert_called_once()
        self.client.dispatch_batch.assert_called_once()

    def test_partial_success_retries_failed_only(self):
        self.failed.add(S)
        self.cli("submit", "--pr", V, S, "--wait", code=1)
        self.assertEqual(set(jobs.submitted()["items"]), {V})
        first = self.publish.call_args.args[0]
        self.failed.clear()
        self.cli("retry")
        self.client.wait_run.assert_called_with(123, batch=True, wait=True)
        second = self.publish.call_args.args[0]
        self.assertNotEqual(first["batch_id"], second["batch_id"])
        self.assertEqual(second["items"], [first["items"][1]])
        self.assertEqual(set(jobs.submitted()["items"]), {V, S})

    def test_dry_run(self):
        self.cli("submit", "--pr", V, S, "--dry-run")
        self.manager.assert_not_called()
        self.factory.assert_not_called()
        self.publish.assert_not_called()
        self.assertFalse(jobs.LOCAL.exists())

    def test_upload_failure_then_resume_and_dispatch_rejection(self):
        self.publish.side_effect = [p.Problem("push"), SHA]
        self.client.dispatch_batch.side_effect = [api.DispatchRejected("rejected"), 123]
        self.cli("submit", "--pr", V, code=1)
        self.client.dispatch_batch.assert_not_called()
        self.cli("status", code=1)
        self.cli("retry", code=1)
        self.cli("retry", "--wait")
        self.assertEqual(self.publish.call_count, 2)
        self.assertEqual(self.publish.call_args_list[0], self.publish.call_args_list[1])
        self.assertIn(V, jobs.submitted()["items"])

    def test_lost_dispatch_recovered_without_post(self):
        self.client.dispatch_batch.side_effect = p.Problem("lost")
        self.cli("submit", "--pr", V, code=1)
        self.client.find_batch.return_value = None
        self.cli("retry", code=1)
        self.client.find_batch.return_value = 123
        self.cli("status")
        self.client.dispatch_batch.assert_called_once()
        self.publish.assert_called_once()
        self.assertIn(V, jobs.submitted()["items"])

    def test_cancelled_run_and_explicit_redispatch(self):
        self.client.wait_run.return_value = (1, "cancelled")
        self.cli("submit", "--pr", V, "--wait", code=1)
        self.cli("retry", code=1)
        self.client.dispatch_batch.assert_called_once()
        self.cli("retry", "--redispatch", "--no-wait")
        self.assertEqual(self.client.dispatch_batch.call_count, 2)
        self.publish.assert_called_once()
        self.assertFalse(jobs.submitted()["items"])

    def test_validate_all_before_marking_any(self):
        self.cli("submit", "--pr", V, S, "--no-wait")
        r = self.receipt(123, 2, True)
        for change in [dict(commit_sha="b" * 40), dict(batch_id="bad"), dict(items=r["items"][:1]),
                       dict(items=[r["items"][0]] * 2), dict(schema_version=True)]:
            self.client.receipt.side_effect = None
            self.client.receipt.return_value = r | change
            self.cli("status", code=1)
            self.assertFalse(jobs.submitted()["items"])
        self.client.dispatch_batch.assert_called_once()

    def test_transport_failure_fetching_receipt_does_not_repost(self):
        self.cli("submit", "--pr", V, "--no-wait")
        self.client.receipt.side_effect = p.Problem("rate limited")
        self.cli("retry", "--redispatch", code=1)
        self.client.dispatch_batch.assert_called_once()
        self.assertFalse(jobs.submitted()["items"])

    def test_resume_rechecks_payload(self):
        self.publish.side_effect = p.Problem("push")
        self.cli("submit", "--pr", V, code=1)
        uid = self.publish.call_args.args[0]["batch_id"]
        job = deepcopy(jobs.load_job(uid))
        job["request"]["items"][0]["source"]["private"] = "private"
        jobs.save(jobs.job_path(uid), job)
        self.cli("retry", code=1)
        self.publish.assert_called_once()

    def test_metadata_only_and_no_automatic_post_retry(self):
        with patch.dict(os.environ, ADAPTATION_TRACKING_TOKEN="mock"):
            client = api.GitHub()
        with patch.object(client, "_once", side_effect=TimeoutError()) as call:
            with self.assertRaises(p.Problem):
                client.dispatch_batch("uid", SHA, 100)
            call.assert_called_once()
            self.assertEqual(json.loads(call.call_args.args[1]), dict(ref="main", inputs=dict(
                batch_id="uid", commit_sha=SHA, expected_count="100")))
        runs = [dict(id=1, display_title="simulation uid " + SHA),
                dict(id=2, display_title="tracking uid " + SHA)]
        with patch.object(client, "fetch", return_value=json.dumps(dict(workflow_runs=runs)).encode()):
            self.assertEqual(client.find_batch("uid", SHA), 2)

    def test_batch_artifact_only(self):
        with patch.dict(os.environ, ADAPTATION_TRACKING_TOKEN="mock"):
            client = api.GitHub()
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("batch-receipt.json", json.dumps({"data": "x" * 20000}))
        artifacts = [dict(id=i, expired=False, name=name) for i, name in enumerate(
            ("simulation-batch-receipt-123-2", "batch-receipt-123-1", "batch-receipt-123-2"), 1)]
        with patch.object(client, "fetch", side_effect=[
                json.dumps(dict(artifacts=artifacts)).encode(), buf.getvalue()]) as fetch:
            self.assertEqual(len(client.receipt(123, 2, batch=True)["data"]), 20000)
            fetch.assert_called_with("/actions/artifacts/3/zip", artifact=True)
        with self.assertRaises(p.Problem):
            api.unpack(buf.getvalue())
