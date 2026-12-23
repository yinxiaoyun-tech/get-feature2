"""Check the public Markdown subset before caching or displaying a technical record."""
import re

# Match complete URLs, including any query or fragment, before allowing a link.
LINK = re.compile(r"https?://[^\s\x60()\[\]<>，。；、（）《》]+", re.I)
PUBLIC_LINK = re.compile(
    r"https://github\.com/(?:vllm-project/(?:vllm-ascend|vllm)|sgl-project/sglang)/"
    r"(?:pull/[1-9][0-9]*(?:/commits/[a-f0-9]{40})?|issues/[1-9][0-9]*|"
    r"commit/[a-f0-9]{7,40}|(?:blob|tree)/[A-Za-z0-9_./+-]+)"
    r"(?:#L[1-9][0-9]*(?:-L[1-9][0-9]*)?)?"
)
PRIVATE_TEXT = re.compile(
    r"内部|内网|私有|负责人|参与人|分工|排期|优先级|工号|电话|邮箱|密钥|密码|令牌|闭环状态|预计完成|"
    r"开发进度|项目进度|阻塞人|责任人|复查时间|待补充|_No response_|"
    r"@|＠|!\[|<[/!a-z]|[\x00-\x08\x0b-\x1f\x7f\u200b-\u200f\u202a-\u202e\ufeff]|"
    r"github_pat_|gh[pousr]_|bearer\s|-----BEGIN|(?:token|secret|password|api[_-]?key)\s*[:=]|"
    r"\b(?:\d{1,3}\.){3}\d{1,3}\b|(?<!\d)1[3-9]\d{9}(?!\d)|"
    r"github\.com|www\.|://|(?:javascript|mailto|data|file):|\\\\|[A-Z]:\\|\]\s*\(", re.I
)


def public_markdown(text):
    if not isinstance(text, str) or not 0 < len(text) <= 16000 or text.strip() != text:
        return False
    for match in LINK.finditer(text):
        url = match.group()
        if not PUBLIC_LINK.fullmatch(url) or "/../" in url or "/./" in url or "//" in url[8:]:
            return False
    # Strip only approved destinations before checking labels and the remaining text.
    plain = LINK.sub("URL", text).replace("](URL)", "]")
    return not PRIVATE_TEXT.search(plain)
