"""Offline contract tests. Run with python -B -m unittest discover -s tests."""
import io
import json
import sys
import tempfile
import unittest
import zipfile
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
for folder in ("tracking/lib", ".agents/skills/adaptation-send/scripts",
               ".agents/skills/adaptation-accept/scripts"):
    sys.path.insert(0, str(ROOT / folder))
import accept as a
import github_api as api
import jobs
import protocol as p
import send as s
import tracking_credentials as creds

_find_reports = s.find_reports

V = "vllm-project/vllm#72925"
V2 = "vllm-project/vllm#72950"
S = "sgl-project/sglang#51065"
SAME = ("vllm-project/vllm#56471", "sgl-project/sglang#56471")
T0 = "2025-12-09T08:00:00+08:00"
T1 = "2025-12-09T01:00:00Z"
T2 = "2025-12-09T10:00:00+08:00"
T3 = "2025-12-09T11:00:00+08:00"


def packed(data, name="tracking-receipt.json"):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(name, data)
    return buf.getvalue()


def response(data):
    return io.BytesIO(p.compact(data).encode())


def snapshot():
    return dict(schema_version=1, generated_at=T0, revoked_keys=[], items={
        key: dict(status="已闭环", closed_at=T0, updated_at=T0) for key in (V, V2, S)})


class Offline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.real = s.find_reports({V, V2, S, *SAME})

    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.reports = root / "reports"
        self.data = root / "tracking"
        self.closed = self.data / "closed-results.json"
        self.records = self.data / "adaptation-records.json"
        self.notes = dict(schema_version=1, generated_at=T0, items={}, revoked_keys=[])
        self.sent = self.data / "submitted.json"
        self.env = {"ADAPTATION_TRACKING_TOKEN": "mock-actions", "ADAPTATION_TRACKING_READ_TOKEN": "mock-read"}
        stack.enter_context(patch.object(creds.os, "environ", self.env))
        stack.enter_context(patch.object(creds, "from_manager", return_value=None))
        stack.enter_context(patch.multiple(jobs, DATA=self.data, LOCAL=self.data / ".local", REPORTS=self.reports))
        stack.enter_context(patch.object(s, "find_reports", return_value=self.real))
        self.sleep = stack.enter_context(patch.object(api.time, "sleep"))
        self.opener = stack.enter_context(patch.object(api, "build_opener")).return_value
        self.opener.open.side_effect = self.request
        self.incoming = snapshot()
        self.calls = []

    def request(self, req, timeout):
        url = req.full_url
        self.calls.append(url)
        self.assertTrue(url.startswith(api.API))
        self.assertEqual(req.get_header("X-github-api-version"), "2026-03-10")
        self.assertTrue(req.has_header("User-agent"))
        path = url[len(api.API):]
        if path not in (api.SNAPSHOT, api.RECORDS):
            raise AssertionError(f"unexpected API request: {path}")
        self.assertEqual(req.get_method(), "GET")
        self.assertEqual(req.get_header("Authorization"), "Bearer mock-read")
        self.assertEqual(req.get_header("Accept"), "application/vnd.github.raw+json")
        if path == api.RECORDS:
            if self.notes is None:
                raise HTTPError(url, 404, "", {}, None)
            return response(self.notes)
        return response(self.incoming)

    def cli(self, *args, code=0):
        entry = a.main if args[0] in ("sync", "status") else s.main
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            actual = entry(list(args))
        text = output.getvalue()
        self.assertEqual(actual, code, text)
        for secret in ("mock-actions", "mock-read", "signature=private", "sensitive remote failure"):
            self.assertNotIn(secret, text)
        return text

    def test_export_projects_selection_without_credentials_or_network(self):
        target = self.reports.parent / "requests.json"
        with patch.object(creds, "from_manager", side_effect=AssertionError):
            out = self.cli("export", "--pr", V, S, V, "--out", str(target))
        self.opener.open.assert_not_called()
        self.assertIn("已导出 2 条请求", out)
        self.assertFalse(self.data.exists())
        doc = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(set(doc), {"schema_version", "batch_id", "items"})
        self.assertEqual([row["tracking_key"] for row in doc["items"]], [V, S])
        for row in doc["items"]:
            expected = s.from_report(row["tracking_key"], self.real)
            self.assertNotEqual(row["request_id"], expected["request_id"])
            without_id = {name: value for name, value in row.items() if name != "request_id"}
            self.assertEqual(without_id, {k: v for k, v in expected.items() if k != "request_id"})

    def test_export_date_reads_only_that_report(self):
        day, sources, row, base = self.real[V][0]
        report = {"prs": [row], "baseline": base}
        capture = {"repositories": [{"repo": V.split("#")[0], "prs": sources}]}
        for archive in (day, "2026-01-01"):
            jobs.save(self.reports / archive / "analysis.json", report)
            jobs.save(self.reports / archive / "capture.json", capture)
        target = self.reports.parent / "day.json"
        with patch.object(s, "find_reports", _find_reports):
            self.cli("export", "--date", day, "--out", str(target))
            self.assertEqual([x["tracking_key"] for x in json.loads(target.read_text("utf-8"))["items"]], [V])
            exported = target.read_bytes()
            # The second archive makes an unscoped lookup ambiguous.
            self.cli("export", "--pr", V, "--out", str(target), code=1)
            for missing in ("2026-01-02", "../tracking", "20260101"):
                self.cli("export", "--date", missing, "--out", str(target), code=1)
        self.assertEqual(target.read_bytes(), exported)
        self.opener.open.assert_not_called()
        self.assertFalse(self.data.exists())


    def test_no_implicit_selection_and_exclusive_writer(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            s.main(["submit"])
        self.cli("retry", code=1)
        with jobs.writer():
            self.assertIn("正在写入", self.cli("submit", "--pr", V, code=1))
        self.opener.open.assert_not_called()
        self.assertFalse((jobs.LOCAL / "last-batch.json").exists())


    def test_projection_and_scores(self):
        day, sources, row, base = deepcopy(self.real[V][0])
        row.update(owner="private", blockers=["private"], status_history=["private"])
        for priority in (None, {}, {"state": "pending", "score": None}, {"state": "excluded"},
                         {"state": "scored", "score": 0, "max_score": 10}):
            row["adaptation_priority"] = priority
            payload = p.project(V, day, sources[0], row, base)
            p.check_saved(payload, V)
            self.assertEqual(payload["analysis"].get("adaptation_priority"),
                             None if priority is None else {k: v for k, v in priority.items() if v is not None})
            self.assertFalse({"body", "diff_path", "labels"} & payload["source"].keys())
            self.assertNotIn("private", p.compact(payload))
            self.assertEqual(set(payload["analysis"]["performance"]), {"grade", "summary"})
        row["performance"]["grade"] = "待验证"
        for score in (True, -1, 11, "0"):
            row["adaptation_priority"]["score"] = score
            with self.assertRaises(p.Problem):
                p.project(V, day, sources[0], row, base)
        for grade in ("无直接收益", "负收益"):
            row["performance"]["grade"] = grade
            for score in (-7, -2.8):
                row["adaptation_priority"] = {"state": "eligible", "score": score}
                payload = p.project(V, day, sources[0], row, base)
                p.check_saved(payload, V)
                self.assertEqual(payload["analysis"]["adaptation_priority"]["score"], score)
            row["adaptation_priority"]["score"] = -7.01
            with self.assertRaises(p.Problem):
                p.project(V, day, sources[0], row, base)

    def test_missing_optional_and_conflicts(self):
        day, sources, _, _ = self.real[V][0]
        src = {k: v for k, v in sources[0].items() if k != "merge_sha"}
        self.assertEqual(p.project(V, day, src, {}, {})["analysis"], {"report_date": day})
        with self.assertRaises(p.Problem):
            s.from_report(V, {V: self.real[V] * 2})
        with self.assertRaises(p.Problem):
            s.from_report(V, {V: [(day, sources * 2, {"number": 72925}, None)]})
        with self.assertRaises(p.Problem):
            p.project(V, day, src | {"repo": p.SOURCES[1]}, {}, {})


    def test_paginated_artifact_lookup(self):
        first = dict(artifacts=[{"name": "other"}] * 100, total_count=101)
        second = dict(artifacts=[dict(id=9, name="tracking-receipt-123-4", expired=False)])
        self.opener.open.side_effect = [response(first), response(second), io.BytesIO(packed("{}"))]
        self.assertEqual(api.GitHub().receipt(123, 4), {})
        self.assertIn("page=2", self.opener.open.call_args_list[1].args[0].full_url)

    def test_zip_and_redirect_boundaries(self):
        for data in (packed("{}", "../tracking-receipt.json"), packed("x" * 20000), b"broken"):
            with self.assertRaises(p.Problem):
                api.unpack(data)
        self.opener.open.side_effect = HTTPError("https://invalid", 302, "",
                                                {"Location": "http://download.invalid/private"}, None)
        with self.assertRaises(p.Problem):
            api.GitHub().fetch("/actions/artifacts/1/zip", artifact=True)
        self.assertEqual(self.opener.open.call_count, 1)

    def test_dashboard_tracks_only_created_receipts_and_confirmed_closures(self):
        overlay = self.data.parent / "analysis-dashboard" / "tracking-data.js"
        overlay.parent.mkdir()

        def statuses():
            return json.loads(overlay.read_text(encoding="utf-8").split(" = ", 1)[1].rstrip(";\n"))

        jobs.save(self.sent, dict(schema_version=1, items={
            V: dict(submitted_at=T0, result="created")}))
        jobs.write_dashboard_status(self.data)
        initial = {"trackingStatus": "评估中", "closure": "适配中"}
        self.assertEqual(statuses(), {V: initial})
        self.cli("sync")
        closed = {"closure": "已闭环"}
        self.assertEqual(statuses(), {V: closed, V2: closed, S: closed})
        self.incoming = dict(schema_version=1, generated_at=T2, items={}, revoked_keys=[V])
        self.cli("sync")
        self.assertEqual(statuses(), {
            V: {"trackingStatus": "评估中", "closure": "未闭环"}, V2: closed, S: closed})

    def test_sync_marks_all_report_occurrences_using_only_the_snapshot(self):
        def row(key):
            repo, number = p.key_parts(key)
            return dict(repo=repo, number=number, status="待评估", reason="原评估")

        # The receipt has a project outcome but no synchronized status. The same
        # PR can appear in multiple archives, and different repos can reuse numbers.
        jobs.save(self.sent, dict(schema_version=1, items={SAME[0]: dict(submitted_at=T0, result="created")}))
        original = {self.reports / "day" / "analysis.json": [row(V), row(SAME[0]), row(SAME[1])],
                    self.reports / "nested" / "day" / "analysis.json": [row(V)]}
        for path, rows in original.items():
            jobs.save(path, {"prs": rows}, sort_keys=False)
        closed = dict(status="已闭环", closed_at=T0, updated_at=T0)
        self.incoming = dict(schema_version=1, generated_at=T0, items={V: closed, SAME[1]: closed})
        self.cli("sync")
        for path, rows in original.items():
            expected = [item | {"project_status_synced": "否" if item == row(SAME[0]) else "是"} for item in rows]
            self.assertEqual(jobs.read(path)["prs"], expected)
        self.incoming = dict(schema_version=1, generated_at=T2, items={}, revoked_keys=[V])
        self.cli("sync")
        with patch.object(jobs, "save", side_effect=AssertionError):
            self.cli("sync")
        for path in original:
            self.assertEqual(jobs.read(path)["prs"][0]["project_status_synced"], "是")

    def test_project_closure_without_evidence(self):
        overlay = self.data.parent / "analysis-dashboard" / "tracking-data.js"
        overlay.parent.mkdir()
        record = dict(status="已闭环", closed_at=T0, updated_at=T0)
        self.incoming["items"][V] = record
        self.cli("sync")
        self.assertIn(V, overlay.read_text("utf8"))
        self.assertEqual(jobs.read(self.closed)["items"][V], record)
        for bad in [dict(reason="内部记录"), dict(assignee="private"), dict(updated_at=T2)]:
            self.incoming["items"][V] = record | bad
            self.cli("sync", code=1)
        self.incoming = dict(schema_version=1, generated_at=T1, items={}, revoked_keys=[V])
        self.cli("sync")
        self.assertNotIn(V, jobs.read(self.closed)["items"])
        self.assertNotIn(V, overlay.read_text("utf8"))
        self.incoming = dict(schema_version=1, generated_at=T2,
                             items={V: dict(record, closed_at=T2, updated_at=T2)})
        self.cli("sync")
        self.assertIn(V, overlay.read_text("utf8"))

    def test_sync_idempotent_update_empty_revoke_reclose(self):
        self.assertIn("新增 3", self.cli("sync"))
        self.assertEqual(jobs.read(self.closed), self.incoming)
        with patch.object(jobs, "save", side_effect=AssertionError):
            self.assertIn("未变化 3", self.cli("sync"))
        self.incoming["generated_at"] = T1
        self.incoming["items"][V]["updated_at"] = T1
        self.assertIn("更新 1", self.cli("sync"))
        self.incoming = dict(schema_version=1, generated_at=T2, items={}, revoked_keys=[V])
        self.assertIn("撤销 1", self.cli("sync"))
        self.assertEqual(set(jobs.read(self.closed)["items"]), {V2, S})
        self.incoming = dict(schema_version=1, generated_at=T3, items={})
        self.cli("sync")
        self.assertEqual(jobs.read(self.closed)["revoked_keys"], [V])
        self.assertEqual(set(jobs.read(self.closed)["items"]), {V2, S})
        self.incoming.update(generated_at="2025-12-09T12:00:00+08:00",
                             items={V: snapshot()["items"][V]})
        self.cli("sync", code=1)
        self.incoming["items"][V]["updated_at"] = self.incoming["generated_at"]
        self.assertIn("新增 1", self.cli("sync"))
        self.assertEqual(jobs.read(self.closed)["revoked_keys"], [])

    def test_reject_invalid_or_old_snapshot_atomically(self):
        self.cli("sync")
        prior = self.closed.read_bytes()
        for change in [dict(schema_version=True), dict(schema_version=2), dict(owner="private"),
                       dict(generated_at="2025-12-08T23:59:59Z"), dict(generated_at="2025-12-09"),
                       dict(revoked_keys=[S]), dict(revoked_keys=["bad"]), dict(items={"x/y#12": {}})]:
            self.incoming = snapshot() | change
            self.cli("sync", code=1)
            self.assertEqual(prior, self.closed.read_bytes())
        for change in [dict(status="开发中"), dict(status=None), dict(closed_at="bad"),
                       dict(updated_at=T3), dict(reason="旧字段"), dict(assignee="private")]:
            self.incoming = snapshot()
            self.incoming["items"][V].update(change)
            self.cli("sync", code=1)
            self.assertEqual(prior, self.closed.read_bytes())

    def test_stale_item_ignored_and_equal_time_conflict(self):
        old = snapshot()
        old["generated_at"] = T1
        old["items"][V]["updated_at"] = T1
        incoming = snapshot() | {"generated_at": T2}
        merged, stats = p.merge_snapshot(old, incoming)
        self.assertEqual(merged["items"][V]["updated_at"], T1)
        self.assertEqual(stats, (0, 0, 0, 3))
        incoming["items"][S]["closed_at"] = "2025-12-08T08:00:00+08:00"
        with self.assertRaises(p.Problem):
            p.merge_snapshot(old, incoming)

    def test_actual_records_independent_of_closure_and_submission(self):
        overlay = self.data.parent / "analysis-dashboard" / "tracking-data.js"
        overlay.parent.mkdir()
        report = self.reports / "new" / "analysis.json"
        jobs.save(report, {"prs": [dict(repo="vllm-project/vllm", number=56471,
                                       adaptation_record=["初始计划"], status="待评估")]})
        note = dict(markdown="**验收清单**\n- [ ] 实测\n[PR](https://github.com/vllm-project/vllm-ascend/pull/1)",
                    status="适配中", updated_at=T0)
        self.notes["items"] = {V: note, SAME[0]: note}

        def read_overlay():
            return json.loads(overlay.read_text("utf8").split(" = ", 1)[1].rstrip(";\n"))

        self.assertIn("适配记录同步：新增 2", self.cli("sync"))
        self.assertEqual(self.calls, [api.API + api.SNAPSHOT, api.API + api.RECORDS])
        self.assertEqual(read_overlay()[V], dict(closure="已闭环", actualRecord=note))
        self.assertEqual(read_overlay()[SAME[0]], dict(actualRecord=note, closure="未闭环"))
        self.assertNotIn(SAME[1], read_overlay())
        self.assertFalse(self.sent.exists())
        row = jobs.read(report)["prs"][0]
        self.assertEqual(row["project_status_synced"], "否")
        self.assertEqual(row["adaptation_record"], ["初始计划"])
        with patch.object(jobs, "save", side_effect=AssertionError):
            self.cli("sync")
        self.incoming = dict(schema_version=1, generated_at=T1, items={}, revoked_keys=[V])
        self.notes.update(generated_at=T1, items={
            V: dict(markdown="验证通过", status="适配中", updated_at=T1)})
        self.assertIn("适配记录同步：新增 0，更新 1", self.cli("sync"))
        self.assertEqual(read_overlay()[V], {
            "actualRecord": self.notes["items"][V], "closure": "未闭环"})
        self.assertIn(SAME[0], read_overlay())
        self.notes.update(generated_at=T2, items={}, revoked_keys=[V])
        self.incoming.update(generated_at=T2, items={V: dict(status="已闭环", closed_at=T2, updated_at=T2)},
                             revoked_keys=[])
        self.cli("sync")
        self.assertEqual(read_overlay()[V], {"closure": "已闭环"})
        self.notes.update(generated_at=T3, items={V: note}, revoked_keys=[])
        self.cli("sync", code=1)
        self.assertEqual(read_overlay()[V], {"closure": "已闭环"})
        self.notes["items"][V] = dict(note, updated_at=T3)
        self.cli("sync")
        self.assertEqual(read_overlay()[V], {"closure": "已闭环", "actualRecord": self.notes["items"][V]})

    def test_organization_statuses_are_synced_directly(self):
        overlay = self.data.parent / "analysis-dashboard" / "tracking-data.js"
        overlay.parent.mkdir()

        def read_overlay():
            return json.loads(overlay.read_text("utf8").split(" = ", 1)[1].rstrip(";\n"))

        self.incoming = dict(schema_version=1, generated_at=T0, items={}, revoked_keys=[])
        active = dict(zip(
            (V, V2, S, SAME[0], "vllm-project/vllm#100001",
             "vllm-project/vllm#100002", "sgl-project/sglang#100001"),
            ("评估中", "验证中", "待合入", "暂缓追踪", "待前置", "不在本项目修改", "待进一步分析"),
        ))
        notes = {
            key: dict(markdown="实际处理记录", status=status, updated_at=T0)
            for key, status in active.items()
        }
        notes[SAME[1]] = dict(markdown="其他阶段的正文", status="适配中", updated_at=T0)
        self.notes = dict(schema_version=1, generated_at=T0, items=notes, revoked_keys=[])
        self.assertIn("适配记录同步：新增 8", self.cli("sync"))
        for key, status in active.items():
            with self.subTest(status=status):
                self.assertNotIn("trackingStatus", read_overlay()[key])
                self.assertEqual(read_overlay()[key]["actualRecord"],
                                 dict(markdown="实际处理记录", status=status, updated_at=T0))
                self.assertEqual(jobs.read(self.records)["items"][key]["status"], status)
        self.assertEqual(read_overlay()[SAME[1]], {
            "actualRecord": {"markdown": "其他阶段的正文", "status": "适配中", "updated_at": T0},
            "closure": "未闭环"})

        self.incoming = dict(schema_version=1, generated_at=T1, revoked_keys=[], items={
            key: dict(status="已闭环", closed_at=T1, updated_at=T1) for key in active})
        self.cli("sync")
        for key, status in active.items():
            with self.subTest(status=status, closed=True):
                self.assertEqual(read_overlay()[key]["closure"], "已闭环")
                self.assertNotIn("trackingStatus", read_overlay()[key])
                self.assertEqual(read_overlay()[key]["actualRecord"]["status"], status)

        self.incoming = dict(schema_version=1, generated_at=T2, items={}, revoked_keys=list(active))
        self.cli("sync")
        for key, status in active.items():
            with self.subTest(status=status, revoked=True):
                self.assertEqual(read_overlay()[key]["closure"], "未闭环")
                self.assertNotIn("trackingStatus", read_overlay()[key])
                self.assertEqual(read_overlay()[key]["actualRecord"]["status"], status)
                self.assertEqual(jobs.read(self.records)["items"][key]["status"], status)

    def test_created_receipt_without_record_shows_as_evaluating(self):
        overlay = self.data.parent / "analysis-dashboard" / "tracking-data.js"
        overlay.parent.mkdir()
        self.incoming = dict(schema_version=1, generated_at=T0, items={}, revoked_keys=[])
        jobs.save(self.sent, dict(schema_version=1, items={
            V: dict(submitted_at=T0, result="created")}))
        self.cli("sync")
        observed = json.loads(overlay.read_text("utf8").split(" = ", 1)[1].rstrip(";\n"))
        self.assertEqual(observed[V], {
            "trackingStatus": "评估中", "closure": "适配中"})

    def test_active_receipts_default_to_adapting_until_snapshot_decides(self):
        overlay = self.data.parent / "analysis-dashboard" / "tracking-data.js"
        overlay.parent.mkdir()

        def read_overlay():
            return json.loads(overlay.read_text("utf8").split(" = ", 1)[1].rstrip(";\n"))

        self.incoming = dict(schema_version=1, generated_at=T0, items={}, revoked_keys=[])
        jobs.save(self.sent, dict(schema_version=1, items={
            V: dict(submitted_at=T0, result="created"),
            S: dict(submitted_at=T0, result="existing"),
        }))
        self.cli("sync")
        observed = read_overlay()
        self.assertEqual(observed[V], {"trackingStatus": "评估中", "closure": "适配中"})
        self.assertEqual(observed[S], {"closure": "适配中"})

        self.incoming = dict(schema_version=1, generated_at=T1, revoked_keys=[S], items={
            V: dict(status="已闭环", closed_at=T1, updated_at=T1),
        })
        self.cli("sync")
        observed = read_overlay()
        self.assertEqual(observed[V], {"closure": "已闭环"})
        # A withdrawn existing receipt falls back to the dashboard's unclosed default.
        self.assertNotIn(S, observed)

    def test_tracking_status_syncs_with_actual_record(self):
        overlay = self.data.parent / "analysis-dashboard" / "tracking-data.js"
        overlay.parent.mkdir()

        def read_overlay():
            return json.loads(overlay.read_text("utf8").split(" = ", 1)[1].rstrip(";\n"))

        note = dict(markdown="**实际适配方案**\n复用已有实现。", status="待适配", updated_at=T0)
        self.notes["items"] = {V: note}
        self.assertIn("适配记录同步：新增 1", self.cli("sync"))
        self.assertEqual(read_overlay()[V]["actualRecord"], note)
        self.assertNotIn("trackingStatus", read_overlay()[V])
        self.assertEqual(jobs.read(self.records)["items"][V], note)
        changed = dict(note, status="适配中", updated_at=T1)
        self.notes.update(generated_at=T1, items={V: changed})
        self.assertIn("适配记录同步：新增 0，更新 1，撤销 0，未变化 0", self.cli("sync"))
        self.assertEqual(read_overlay()[V]["actualRecord"], changed)
        for status in ("", " 适配中", "适配中\n其它", "状" * 101, 1):
            with self.subTest(status=status):
                self.notes = dict(schema_version=1, generated_at=T2, revoked_keys=[],
                                  items={V: dict(note, status=status, updated_at=T2)})
                self.cli("sync", code=1)
                self.assertEqual(jobs.read(self.records)["items"][V], changed)
        legacy = dict(markdown="旧版记录", updated_at=T2)
        self.notes = dict(schema_version=1, generated_at=T2, items={V: legacy}, revoked_keys=[])
        self.assertIn("适配记录同步：新增 0，更新 1，撤销 0，未变化 0", self.cli("sync"))
        self.assertEqual(read_overlay()[V]["actualRecord"], legacy)

    def test_actual_record_status_updates_unconditionally(self):
        overlay = self.data.parent / "analysis-dashboard" / "tracking-data.js"
        overlay.parent.mkdir()

        def read_overlay():
            return json.loads(overlay.read_text("utf8").split(" = ", 1)[1].rstrip(";\n"))

        note = dict(markdown="**实际适配方案**\n复用已有实现。", status="适配中", updated_at=T0)
        self.incoming = dict(schema_version=1, generated_at=T0, items={}, revoked_keys=[])
        self.notes = dict(schema_version=1, generated_at=T0, items={V: note}, revoked_keys=[])
        self.cli("sync")
        self.assertEqual(read_overlay()[V], {"actualRecord": note, "closure": "未闭环"})
        self.assertNotIn("trackingStatus", read_overlay()[V])
        self.assertEqual(jobs.read(self.records)["items"][V], note)

        # Closure changes do not remove or hide the record status.
        self.incoming = dict(schema_version=1, generated_at=T1, revoked_keys=[],
                             items={V: dict(status="已闭环", closed_at=T0, updated_at=T0)})
        self.cli("sync")
        self.assertEqual(read_overlay()[V], {"closure": "已闭环", "actualRecord": note})

        self.incoming = dict(schema_version=1, generated_at=T2, items={}, revoked_keys=[V])
        self.cli("sync")
        self.assertEqual(read_overlay()[V], {"actualRecord": note, "closure": "未闭环"})

        self.incoming = dict(schema_version=1, generated_at=T3, revoked_keys=[],
                             items={V: dict(status="已闭环", closed_at=T3, updated_at=T3)})
        self.cli("sync")
        self.assertEqual(read_overlay()[V], {"closure": "已闭环", "actualRecord": note})

        changed = dict(markdown="更新后的实际方案", status="待验证", updated_at=T1)
        self.notes.update(generated_at=T1, items={V: changed})
        self.cli("sync")
        self.assertEqual(read_overlay()[V], {"closure": "已闭环", "actualRecord": changed})

    def test_empty_actual_record_still_carries_status(self):
        overlay = self.data.parent / "analysis-dashboard" / "tracking-data.js"
        overlay.parent.mkdir()
        note = dict(markdown="", status="评估中", updated_at=T0)
        self.incoming = dict(schema_version=1, generated_at=T0, items={}, revoked_keys=[])
        self.notes = dict(schema_version=1, generated_at=T0, items={V: note}, revoked_keys=[])
        jobs.save(self.sent, dict(schema_version=1, items={
            V: dict(submitted_at=T0, result="created")}))
        self.cli("sync")
        observed = json.loads(overlay.read_text("utf8").split(" = ", 1)[1].rstrip(";\n"))
        self.assertEqual(observed[V], {"actualRecord": note, "closure": "适配中"})
        self.assertNotIn("trackingStatus", observed[V])

    def test_closure_states_have_three_values(self):
        for state in ("已闭环", "适配中", "未闭环"):
            item = dict(status=state, updated_at=T0)
            if state == "已闭环":
                item["closed_at"] = T0
            with self.subTest(state=state):
                p.validate_snapshot(dict(schema_version=1, generated_at=T0,
                                         items={V: item}, revoked_keys=[]))
        p.validate_snapshot(dict(schema_version=1, generated_at=T0, items={
            V: dict(status="适配中", closed_at=T0, updated_at=T0)}, revoked_keys=[]))
        for item in (dict(status="已闭环", updated_at=T0),
                     dict(status="适配中"),
                     dict(status="待适配", updated_at=T0)):
            with self.subTest(item=item), self.assertRaises(p.Problem):
                p.validate_snapshot(dict(schema_version=1, generated_at=T0,
                                         items={V: item}, revoked_keys=[]))

    def test_dashboard_closure_has_three_states(self):
        overlay = self.data.parent / "analysis-dashboard" / "tracking-data.js"
        overlay.parent.mkdir()
        jobs.save(self.sent, dict(schema_version=1, items={
            S: dict(submitted_at=T0, result="created")}))

        def read_overlay():
            return json.loads(overlay.read_text("utf8").split(" = ", 1)[1].rstrip(";\n"))

        self.incoming = dict(schema_version=1, generated_at=T0, revoked_keys=[], items={
            V: dict(status="已闭环", closed_at=T0, updated_at=T0),
            V2: dict(status="适配中", updated_at=T0),
        })
        self.notes = dict(schema_version=1, generated_at=T0, revoked_keys=[], items={
            V: dict(markdown="已闭环记录", status="不适配", updated_at=T0),
            V2: dict(markdown="适配中记录", status="不适配", updated_at=T0),
        })
        self.cli("sync")
        observed = read_overlay()
        self.assertEqual(observed[V]["closure"], "已闭环")
        self.assertEqual(observed[V]["actualRecord"]["status"], "不适配")
        self.assertEqual(observed[V2]["closure"], "适配中")
        self.assertEqual(observed[V2]["actualRecord"]["status"], "不适配")
        self.assertEqual(observed[S]["closure"], "适配中")
        self.assertEqual(observed[S]["trackingStatus"], "评估中")
        self.assertTrue(all("closed" not in entry for entry in observed.values()))

        self.incoming = dict(schema_version=1, generated_at=T1, revoked_keys=[], items={
            V: dict(status="适配中", updated_at=T1)})
        self.cli("sync")
        observed = read_overlay()
        self.assertEqual(observed[V]["closure"], "适配中")
        self.assertEqual(observed[V]["actualRecord"]["status"], "不适配")

        self.incoming = dict(schema_version=1, generated_at=T2, revoked_keys=[V2], items={})
        self.cli("sync")
        observed = read_overlay()
        self.assertEqual(observed[V2]["closure"], "未闭环")
        self.assertEqual(observed[V2]["actualRecord"]["status"], "不适配")

    def test_unrestricted_markdown_is_synced_as_text(self):
        overlay = self.data.parent / "analysis-dashboard" / "tracking-data.js"
        overlay.parent.mkdir()
        for offset, text in enumerate((
                "内部方案", "负责人 Alice", "[链接](https://example.org/path)",
                "<img src=x>", "@user", "![图](https://example.org/x.png)")):
            moment = f"2025-12-09T{8 + offset:02d}:00:00+08:00"
            note = dict(markdown=text, status="适配中", updated_at=moment)
            self.notes = dict(schema_version=1, generated_at=moment, items={V: note}, revoked_keys=[])
            self.cli("sync")
            self.assertEqual(jobs.read(self.records)["items"][V], note)
            overlay_text = overlay.read_text("utf8")
            self.assertIn(json.dumps(text, ensure_ascii=False), overlay_text)

    def test_invalid_records_do_not_replace_public_data(self):
        overlay = self.data.parent / "analysis-dashboard" / "tracking-data.js"
        overlay.parent.mkdir()
        self.notes = None
        self.assertIn("本次仅同步闭环", self.cli("sync"))
        self.assertFalse(self.records.exists())
        good = dict(markdown="复用已有实现", status="适配中", updated_at=T1)
        self.notes = dict(schema_version=1, generated_at=T1, items={V: good}, revoked_keys=[])
        self.cli("sync")
        previous = self.records.read_bytes(), overlay.read_bytes()
        for bad in (dict(markdown=" 前后 "), dict(markdown="文" * 16001),
                    dict(markdown="正文\x00附加"), dict(status=""), dict(status=" 适配中"),
                    dict(status="适配中\n其它"), dict(status="状" * 101), dict(status=1),
                    dict(owner="private"), dict(updated_at=T3)):
            self.notes.update(generated_at=T2, items={V: dict(good, updated_at=T2) | bad})
            self.cli("sync", code=1)
            self.assertEqual(previous, (self.records.read_bytes(), overlay.read_bytes()))
        for change in [dict(generated_at=T0, items={}), dict(items={V: dict(good, markdown="冲突")}),
                       dict(revoked_keys=[V]), dict(items={"other/repo#1": good}), dict(schema_version=2)]:
            self.notes = dict(schema_version=1, generated_at=T2, items={V: good}, revoked_keys=[]) | change
            self.cli("sync", code=1)
            self.assertEqual(previous, (self.records.read_bytes(), overlay.read_bytes()))
        self.notes = None
        self.cli("sync", code=1)
        self.assertEqual(previous, (self.records.read_bytes(), overlay.read_bytes()))

    def test_record_withdrawal_survives_invalid_closure_and_vice_versa(self):
        overlay = self.data.parent / "analysis-dashboard" / "tracking-data.js"
        overlay.parent.mkdir()
        self.notes["items"][V] = dict(markdown="记录仍可独立撤回", status="适配中", updated_at=T0)
        self.cli("sync")
        self.incoming = {"schema_version": 99}
        self.notes.update(items={}, revoked_keys=[V], generated_at=T1)
        self.assertIn("闭环同步失败", self.cli("sync", code=1))
        self.assertNotIn("actualRecord", overlay.read_text("utf8"))
        self.assertIn(V, jobs.read(self.closed)["items"])
        self.incoming = dict(schema_version=1, items={}, generated_at=T2, revoked_keys=[V])
        self.notes = {"schema_version": 99}
        self.assertIn("适配记录同步失败", self.cli("sync", code=1))
        self.assertNotIn(V, overlay.read_text("utf8"))
        self.assertEqual(jobs.read(self.records)["revoked_keys"], [V])

    def test_sync_failures_preserve_prior_bytes(self):
        self.cli("sync")
        prior = self.closed.read_bytes()
        self.incoming["generated_at"] = T1
        with patch.object(jobs.os, "replace", side_effect=OSError()):
            self.cli("sync", code=1)
        self.assertEqual(prior, self.closed.read_bytes())
        self.opener.open.side_effect = [io.BytesIO(b'{"schema_version":1,"schema_version":1}'), response(self.notes)]
        self.cli("sync", code=1)
        self.opener.open.side_effect = TimeoutError("signature=private")
        self.cli("sync", code=1)
        self.assertEqual(prior, self.closed.read_bytes())
        self.assertEqual(sorted(x.name for x in self.data.iterdir()),
                         [".local", "adaptation-records.json", "closed-results.json"])


if __name__ == "__main__":
    unittest.main()
