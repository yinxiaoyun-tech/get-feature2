"""Build the offline dashboard overlay from validated public tracking records."""
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from project_status import load_closed_snapshot
from protocol import SUCCESS, fields, key_parts, loads, require, timestamp, validate_snapshot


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
    statuses = {
        key: {"status": "评估中", "at": record["submitted_at"]}
        for key, record in load_submitted(data_dir)["items"].items()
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

    # Closure withdrawal clears only the initial phase and closure badge.
    # Technical notes have independent publication and withdrawal lifetimes.
    try:
        records = loads((data_dir / "adaptation-records.json").read_bytes())
    except FileNotFoundError:
        pass
    else:
        validate_snapshot(records, records=True)
        for key, item in records["items"].items():
            # A technical record updates the tracking status only after the PR is
            # closed in the closed-results snapshot. Before that (and after a
            # closure withdrawal) keep the Markdown, but ignore its status.
            actual = item
            if key not in closed_keys and "status" in item:
                actual = {name: value for name, value in item.items() if name != "status"}
            statuses.setdefault(key, {})["actualRecord"] = actual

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
