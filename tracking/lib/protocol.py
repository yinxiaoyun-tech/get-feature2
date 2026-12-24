"""Version 1 of the adaptation-tracker wire formats. No network or disk access."""
import json
import re
from datetime import date, datetime, timezone
from uuid import UUID, uuid4

from record_text import valid_markdown

SOURCES = ("vllm-project/vllm", "sgl-project/sglang")
ASCEND = "vllm-project/vllm-ascend"
PUBLIC = f"https://github.com/{ASCEND}"
SUCCESS = ("created", "existing", "closed")


class Problem(Exception):
    """Only fixed, public diagnostics may cross the CLI boundary."""


def require(condition, message="数据不符合接口约定"):
    if not condition:
        raise Problem(message)


def loads(raw):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "JSON 字段重复")
        return obj

    def invalid(_):
        raise Problem("JSON 数字无效")

    try:
        return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique, parse_constant=invalid)
    except (ValueError, RecursionError):
        raise Problem("无法解析 UTF-8 JSON") from None


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def fields(obj, required, optional=""):
    keys = set(required.split())
    require(isinstance(obj, dict) and keys <= obj.keys() <= keys.union(optional.split()),
            "对象缺少必填字段或含未授权字段")
    if "schema_version" in keys:
        require(type(obj["schema_version"]) is int and obj["schema_version"] == 1,
                "不支持的 schema_version")


def positive(value):
    return type(value) is int and value > 0


def key_parts(key):
    require(isinstance(key, str), "PR 标识无效")
    repo, _, number = key.partition("#")
    require(repo in SOURCES and re.fullmatch("[1-9][0-9]{0,9}", number)
            and int(number) <= 2147483647, "请使用受支持的完整仓库名#正整数编号")
    return repo, int(number)


def timestamp(value):
    require(isinstance(value, str) and re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-5][0-9]:[0-5][0-9]"
        r"(?:\.[0-9]+)?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])", value),
        "时间戳缺少时区或格式无效")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise Problem("无效日期或时间") from None


def sha(value):
    require(isinstance(value, str) and re.fullmatch("[a-f0-9]{40}", value), "提交 SHA 无效")
    return value


def check_text(value, limit=5000, multiline=False):
    require(isinstance(value, str) and 0 < len(value) <= limit
            and (multiline or not re.search(r"[\r\n]", value)), "文本类型、长度或换行不合法")


def select(obj, names):
    require(isinstance(obj, dict), "日报字段类型错误")
    return {name: obj[name] for name in names.split() if obj.get(name) is not None}


def project(key, day, source, row, baseline, request_id=None):
    """Construct the allowlist at every level, including when resuming local JSON."""
    repo, number = key_parts(key)
    try:
        require(isinstance(day, str) and date.fromisoformat(day).isoformat() == day)
    except ValueError:
        raise Problem("日报日期无效") from None
    src = select(source, "repo number title url merge_sha")
    require(src.get("repo") == repo and positive(src.get("number")) and src["number"] == number
            and src.get("url") == f"https://github.com/{repo}/pull/{number}", "采集来源或链接冲突")
    check_text(src.get("title"), 240)
    require(src["title"].strip(), "标题为空")
    if "merge_sha" in src:
        sha(src["merge_sha"])
    base = select(baseline, "ascend_main_sha paired_vllm_sha")
    for value in base.values():
        sha(value)

    analysis = select(row, "category reason feature_types applicable_models applicable_platforms adaptation_record")
    for name, value in analysis.items():
        if name in ("category", "reason"):
            check_text(value, multiline=name == "reason")
        else:
            require(isinstance(value, list) and len(value) <= 100, "分析字段必须是字符串数组")
            for entry in value:
                check_text(entry, multiline=name == "adaptation_record")
    for name, names in (("adaptation", "grade reason"), ("performance", "grade summary"),
                        ("adaptation_priority", "state score max_score reason")):
        if row.get(name) is None:
            continue
        subset = select(row[name], names)
        for field, value in subset.items():
            if field == "score":
                grade = analysis.get("performance", {}).get("grade")
                minimum = -7 if grade in ("无直接收益", "负收益") else 0
                require(type(value) in (int, float) and minimum <= value <= 10, "评分超出范围")
            elif field == "max_score":
                require(value == 10, "评分上限须为 10")
            else:
                check_text(value, multiline=field in ("reason", "summary"))
        analysis[name] = subset
    analysis["report_date"] = day
    payload = dict(schema_version=1, request_id=str(uuid4()) if request_id is None else request_id,
                   tracking_key=key, source=src, analysis=analysis, baseline=base)
    require(len(compact(payload).encode("utf-8")) <= 65000, "请求过长，请复核日报摘要")
    return payload


def check_saved(payload, key):
    fields(payload, "schema_version request_id tracking_key source analysis baseline")
    uid = payload["request_id"]
    require(isinstance(uid, str) and re.fullmatch("[0-9a-f-]{36}", uid), "请求编号无效")
    try:
        require(str(UUID(uid)) == uid)
    except ValueError:
        raise Problem("请求编号无效") from None
    row = payload["analysis"]
    require(isinstance(row, dict))
    expected = project(key, row.get("report_date"), payload["source"], row, payload["baseline"], uid)
    require(payload == expected, "待处理请求与白名单或业务键不符")


def check_receipt(obj, payload):
    required = "schema_version request_id tracking_key result submitted_at"
    failed = isinstance(obj, dict) and obj.get("result") == "failed"
    fields(obj, required + (" error" if failed else ""))
    require(obj["result"] in SUCCESS or failed, "回执结果无效")
    timestamp(obj["submitted_at"])
    require(obj["request_id"] == payload["request_id"] and obj["tracking_key"] == payload["tracking_key"],
            "回执 request_id 或 tracking_key 不匹配")
    if failed:
        check_text(obj["error"], 200)
        # Never persist or echo arbitrary service diagnostics.
        obj["error"] = "组织侧处理失败，请检查权限、请求格式和组织侧配置"
    return obj


def check_batch_receipt(obj, doc, commit):
    fields(obj, "schema_version batch_id commit_sha items")
    require(obj["batch_id"] == doc["batch_id"] and obj["commit_sha"] == commit,
            "回执批次或提交不匹配")
    expected = {row["tracking_key"]: row for row in doc["items"]}
    require(isinstance(obj["items"], list) and len(obj["items"]) == len(expected),
            "回执数量不匹配")
    for result in obj["items"]:
        require(isinstance(result, dict) and isinstance(result.get("tracking_key"), str))
        payload = expected.pop(result["tracking_key"], None)
        require(payload is not None, "回执包含重复或未知 PR")
        check_receipt(result, payload)
    return obj


# 旧版快照可能包含详细证据，继续限制可接收的公开数据。
SAFE_REASON = re.compile(r"[\u4e00-\u9fffA-Za-z0-9 ，。；、：（）《》“”＋%-]{8,300}")
PRIVATE = re.compile(r"内部|私有|负责人|排期|阻塞|工号|电话|邮箱|讨论|https?|www|token|secret|github|密码|密钥|[0-9]{7}", re.I)


def check_item(item, generated):
    if isinstance(item, dict) and item.get("status") == "已闭环":
        fields(item, "status closed_at updated_at")
        require(timestamp(item["closed_at"]) <= timestamp(item["updated_at"]) <= generated,
                "闭环时间与更新时间或快照时间冲突")
        return
    extra = {"已合入": "full_scope_accepted", "已覆盖": "target_baseline_sha", "不适配": ""}
    require(isinstance(item, dict) and isinstance(item.get("status"), str)
            and item["status"] in extra, "非法闭环状态")
    status = item["status"]
    fields(item, "status reason adaptation_prs evidence closed_at updated_at " + extra[status])
    reason = item["reason"]
    require(isinstance(reason, str) and SAFE_REASON.fullmatch(reason) and not PRIVATE.search(reason)
            and len(reason.strip()) >= 8, "闭环原因不符合公开要求")
    require(timestamp(item["closed_at"]) <= timestamp(item["updated_at"]) <= generated,
            "闭环时间与更新时间或快照时间冲突")
    prs, evidence = item["adaptation_prs"], item["evidence"]
    require(isinstance(prs, list) and len(prs) <= 100 and isinstance(evidence, list)
            and len(evidence) <= 100 and all(isinstance(url, str) for url in evidence))
    expected = set()
    if status == "已合入":
        require(item["full_scope_accepted"] is True and prs, "缺少全范围验收或适配 PR")
        seen = set()
        for pr in prs:
            fields(pr, "repo number url state merge_commit")
            n = pr["number"]
            require(positive(n) and n <= 2147483647 and n not in seen and pr["repo"] == ASCEND
                    and pr["state"] == "merged" and pr["url"] == f"{PUBLIC}/pull/{n}",
                    "适配 PR 重复、来源错误或未合入")
            seen.add(n)
            expected.add(f"{PUBLIC}/commit/{sha(pr['merge_commit'])}")
    else:
        require(not prs, "该终态不应包含适配 PR")
        if status == "已覆盖":
            expected.add(f"{PUBLIC}/commit/{sha(item['target_baseline_sha'])}")
        else:
            require(reason.startswith(("技术原因：", "产品决策：")) and len(reason[5:].strip()) >= 6,
                    "不适配缺少明确依据")
    require(sorted(evidence) == sorted(expected), "公开证据与提交不一致")


def validate_snapshot(data, *, records=False):
    fields(data, "schema_version generated_at items", "revoked_keys")
    if records:
        require("revoked_keys" in data, "适配记录缺少撤回列表")
    generated = timestamp(data["generated_at"])
    require(generated <= datetime.now(timezone.utc), "快照时间在未来")
    items, revoked = data["items"], data.get("revoked_keys", [])
    require(isinstance(items, dict) and isinstance(revoked, list))
    for key in revoked:
        key_parts(key)
    require(len(revoked) == len(set(revoked)) and items.keys().isdisjoint(revoked),
            "重复撤销或快照条目与撤销冲突")
    for key, item in items.items():
        key_parts(key)
        if records:
            fields(item, "markdown updated_at", "status")
            require(timestamp(item["updated_at"]) <= generated, "适配记录晚于快照")
            require(valid_markdown(item["markdown"]), "适配记录正文格式无效")
            if "status" in item:
                status = item["status"]
                require(isinstance(status, str) and 0 < len(status) <= 100
                        and status.strip() == status and not re.search(r"[\r\n]", status),
                        "追踪状态无效")
        else:
            check_item(item, generated)
    return generated


def merge_snapshot(previous, incoming, *, records=False):
    generated = validate_snapshot(incoming, records=records)
    old_time = validate_snapshot(previous, records=records) if previous is not None else None
    require(old_time is None or generated >= old_time, "拒绝旧快照")
    items = dict(previous["items"]) if previous else {}
    revoked = set(previous.get("revoked_keys", [])) if previous else set()
    added = updated = removed = 0
    for key, item in incoming["items"].items():
        changed = timestamp(item["updated_at"])
        if key in items:
            last = timestamp(items[key]["updated_at"])
            if changed < last:
                continue
            if changed == last:
                require(item == items[key], "同一更新时间的快照条目冲突")
                continue
            updated += 1
        else:
            if key in revoked:
                require(changed > old_time, "拒绝使用过期记录恢复已撤销结论")
            added += 1
        items[key] = item
        revoked.discard(key)
    for key in incoming.get("revoked_keys", []):
        if items.pop(key, None) is not None:
            removed += 1
        revoked.add(key)
    if generated == old_time:
        require(items == previous["items"] and revoked == set(previous.get("revoked_keys", [])),
                "同一时间的快照内容冲突")
    result = dict(schema_version=1, generated_at=incoming["generated_at"],
                  items=items, revoked_keys=sorted(revoked))
    return result, (added, updated, removed, len(items) - added - updated)
