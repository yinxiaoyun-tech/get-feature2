"""Build the offline dashboard overlay from validated public tracking records."""
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from project_status import load_closed_snapshot
from protocol import SUCCESS, fields, key_parts, loads, require, timestamp, validate_snapshot

# Keep the legacy value for snapshots published before the organization split.
EVALUATING_STATUSES = frozenset({
    "评估中", "验证中", "待合入", "待前置", "不在本项目修改", "待分析", "暂缓追踪",
})


def load_submitted(data_dir):
    path = data_dir / "submitted.json"
    if not path.exists():
        return {"schema_version": 1, "items": {}}
    data = loads(path.read_bytes())
    fields(data, "schema_version items")
    require(isinstance(data["items"], dict))
    for key, record in data["items"].items():
        key_parts(key)
        fields(record, "submitted_at", "result")
        timestamp(record["submitted_at"])
        require("result" not in record or record["result"] in SUCCESS, "立项回执结果无效")
    return data


def write_dashboard_status(data_dir):
    directory = data_dir.parent / "analysis-dashboard"
    if not directory.is_dir():
        return False
    output = directory / "tracking-data.js"
    submitted = load_submitted(data_dir)["items"]
    statuses = {
        key: {"status": "评估中", "at": record["submitted_at"]}
        for key, record in submitted.items()
        if record.get("result") == "created"
    }
    snapshot = load_closed_snapshot(data_dir)
    closed_keys = set(snapshot["items"]) if snapshot is not None else set()
    if snapshot is not None:
        for key in snapshot["items"]:
            statuses.setdefault(key, {})["closed"] = True
        # A withdrawal gives no information about the reopened task's phase.
        for key in snapshot.get("revoked_keys", []):
            statuses.pop(key, None)

    record_keys = set()
    try:
        records = loads((data_dir / "adaptation-records.json").read_bytes())
    except FileNotFoundError:
        pass
    else:
        validate_snapshot(records, records=True)
        record_keys = set(records["items"])
        for key, item in records["items"].items():
            # The radar folds active organization stages into its one initial
            # evaluation state. This also applies after a closure withdrawal.
            if item.get("status") in EVALUATING_STATUSES:
                statuses.setdefault(key, {})["trackingStatus"] = "评估中"
            # Keep the raw record status on the overlay only for closed PRs.
            # Other PRs keep the Markdown; active statuses were normalized above.
            actual = item
            if key not in closed_keys and "status" in item:
                actual = {name: value for name, value in item.items() if name != "status"}
            statuses.setdefault(key, {})["actualRecord"] = actual

    # A created receipt is the local evidence for an active organization task
    # that has no published technical record yet. Closed tasks are governed by
    # the closure and record snapshots instead.
    for key, record in submitted.items():
        if (record.get("result") == "created" and key not in closed_keys
                and key not in record_keys):
            statuses.setdefault(key, {})["trackingStatus"] = "评估中"

    payload = json.dumps(statuses, ensure_ascii=False, sort_keys=True, indent=2)
    content = "globalThis.analysisDashboardTracking = " + payload + ";\n"
    if output.exists() and output.read_text(encoding="utf-8") == content:
        return True
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=directory, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(content)
            stream.close()
            temporary.replace(output)
        finally:
            temporary.unlink(missing_ok=True)
    return True
