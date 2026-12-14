"""Core cleaning rules for bilingual .lrc files.

The format this tool targets looks like::

    [00:12.34]心魅かれてく
    [00:12.34]被你深深吸引
    [00:15.00]君と出会ったとき
    [00:15.00]与你相遇的那一刻

Many players (e.g. NeriPlayer) display the translation under the original
line, but only when the translation line carries *no* timestamp of its own.
This module removes the timestamp from Chinese translation lines and leaves
everything else byte-for-byte unchanged:

* Japanese original lines keep their timestamp, even when they contain
  kanji -- a line containing hiragana or katakana is never touched.
* English and other original-language lines keep their timestamp.
* Credit lines (作词 / 作曲 / 编曲 / 演唱 ...) keep their timestamp.
* Metadata tags such as ``[ti:...]`` and ``[ar:...]`` are untouched.

Known limitation: a Japanese line written purely in kanji with no kana at
all cannot be distinguished from a Chinese line by text alone, so it will be
treated as a translation. This is documented rather than guessed around.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# One or more leading LRC timestamps, e.g. [00:12.34] or [00:12.34][01:02.00]
_TIMESTAMP_RE = re.compile(r"^(?:\[\d{1,3}:\d{2}(?:[.:]\d{1,3})?\])+")

# CJK Unified Ideographs (incl. Extension A) -- shared by Chinese and kanji.
_HAN_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")

# Hiragana, katakana, halfwidth katakana and the long-vowel mark.
_KANA_RE = re.compile(r"[\u3040-\u309f\u30a0-\u30ff\uff66-\uff9f]")

# Credit / staff lines that must keep their timestamp.
_CREDIT_RE = re.compile(
    r"^\s*(?:作词|作詞|作曲|编曲|編曲|演唱|原唱|填词|填詞|词|詞|曲|"
    r"制作人|製作人|混音|母带|母帶|录音|錄音|和声|和聲|吉他|贝斯|貝斯|"
    r"鼓|键盘|鍵盤|弦乐|弦樂|Lyrics?|Music|Arrang\w*|Composer|Producer|"
    r"Vocal\w*|Mix\w*|Master\w*)\s*[:：]",
    re.IGNORECASE,
)


@dataclass
class CleanResult:
    """Result of cleaning a whole file."""

    text: str
    total_lines: int
    stripped_lines: int


def is_chinese_translation(content: str, *, strip_credits: bool = False) -> bool:
    """Return True if *content* (timestamp already removed) is a Chinese
    translation line under the rules described in the module docstring."""
    if not _HAN_RE.search(content):
        return False
    if _KANA_RE.search(content):
        return False
    if not strip_credits and _CREDIT_RE.match(content):
        return False
    return True


def clean_line(line: str, *, strip_credits: bool = False) -> tuple[str, bool]:
    """Clean one line. Returns ``(new_line, was_stripped)``.

    The line ending, if any, is preserved exactly.
    """
    if line.endswith("\r\n"):
        body, ending = line[:-2], "\r\n"
    elif line.endswith(("\n", "\r")):
        body, ending = line[:-1], line[-1]
    else:
        body, ending = line, ""

    match = _TIMESTAMP_RE.match(body)
    if not match:
        return line, False

    content = body[match.end():]
    if not is_chinese_translation(content, strip_credits=strip_credits):
        return line, False

    return content + ending, True


def clean_text(text: str, *, strip_credits: bool = False) -> CleanResult:
    """Clean a whole .lrc document, preserving line endings and order."""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    stripped = 0
    for line in lines:
        new_line, was_stripped = clean_line(line, strip_credits=strip_credits)
        out.append(new_line)
        stripped += was_stripped
    return CleanResult(
        text="".join(out), total_lines=len(lines), stripped_lines=stripped
    )
