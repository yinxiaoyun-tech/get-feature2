"""Validate cached Markdown text without restricting its links or wording."""
import re

CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def valid_markdown(text):
    """Accept an empty body for status-only records and otherwise validate text shape."""
    return (isinstance(text, str) and 0 <= len(text) <= 16000
            and text.strip() == text and not CONTROL.search(text))
