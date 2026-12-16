"""Track which report PRs have a status synchronized from the organization."""

from protocol import loads, positive, require, validate_snapshot


def load_closed_snapshot(data_dir):
    try:
        snapshot = loads((data_dir / "closed-results.json").read_bytes())
    except FileNotFoundError:
        return None
    validate_snapshot(snapshot)
    return snapshot


def apply_project_status_flags(analysis, snapshot):
    require(isinstance(analysis, dict) and isinstance(analysis.get("prs"), list),
            "日报缺少有效的 PR 列表")
    synced = set()
    if snapshot is not None:
        # A withdrawal still records that the PR was processed by the project.
        synced.update(snapshot["items"])
        synced.update(snapshot.get("revoked_keys", []))
    changed = False
    for row in analysis["prs"]:
        require(isinstance(row, dict) and isinstance(row.get("repo"), str) and positive(row.get("number")),
                "日报 PR 缺少有效的仓库或编号")
        key = f"{row['repo']}#{row['number']}"
        value = "是" if key in synced else "否"
        if row.get("project_status_synced") != value:
            row["project_status_synced"] = value
            changed = True
    return changed
