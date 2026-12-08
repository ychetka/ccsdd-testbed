"""Core markdown statistics logic.

Parsing rules (kept deliberately simple and documented):
- Headers: ATX headers only — a line starting with 1-6 '#' (up to 3 leading
  spaces) followed by whitespace or EOL, outside fenced code blocks.
- Code blocks: fenced blocks delimited by ``` or ~~~ lines. Each opening
  fence starts a block; an unclosed fence at EOF still counts as one block.
- Links: inline markdown links [text](url), autolinks <http://...>, and bare
  http(s):// URLs, counted outside fenced code blocks.
- Words: whitespace-separated tokens outside fenced code blocks.
"""

from __future__ import annotations

import os
import re
from dataclasses import asdict, dataclass, field

FENCE_RE = re.compile(r"^\s*(```+|~~~+)")
HEADER_RE = re.compile(r"^\s{0,3}(#{1,6})(?:\s|$)")
LINK_RE = re.compile(
    r"!?\[[^\]]*\]\([^)]*\)"  # [text](url) / ![alt](url)
    r"|<https?://[^>\s]+>"  # <http://...> autolink
    r"|https?://[^\s)\]>]+"  # bare URL
)


@dataclass
class FileStats:
    path: str
    bytes: int = 0
    lines: int = 0
    words: int = 0
    headers: dict = field(default_factory=lambda: {f"h{i}": 0 for i in range(1, 7)})
    links: int = 0
    code_blocks: int = 0

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Stats:
    files: list = field(default_factory=list)

    def to_dict(self) -> dict:
        totals = {
            "files": len(self.files),
            "bytes": sum(f.bytes for f in self.files),
            "lines": sum(f.lines for f in self.files),
            "words": sum(f.words for f in self.files),
            "links": sum(f.links for f in self.files),
            "code_blocks": sum(f.code_blocks for f in self.files),
            "headers": {
                f"h{i}": sum(f.headers[f"h{i}"] for f in self.files) for i in range(1, 7)
            },
        }
        return {"totals": totals, "files": [f.to_dict() for f in self.files]}


def analyze_text(path: str, text: str, nbytes: int = 0) -> FileStats:
    """Analyze markdown content. `path` is a label, `nbytes` the byte size."""
    st = FileStats(path=path)
    st.bytes = nbytes or len(text.encode("utf-8"))
    in_fence = False
    fence_marker = None
    for line in text.splitlines():
        st.lines += 1
        m = FENCE_RE.match(line)
        if m:
            marker = m.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_marker = marker
                st.code_blocks += 1
            elif marker == fence_marker:
                in_fence = False
                fence_marker = None
            continue
        if in_fence:
            continue
        h = HEADER_RE.match(line)
        if h:
            st.headers[f"h{len(h.group(1))}"] += 1
        st.links += len(LINK_RE.findall(line))
        st.words += len(line.split())
    return st


def analyze_file(path: str) -> FileStats:
    with open(path, "rb") as f:
        raw = f.read()
    return analyze_text(path, raw.decode("utf-8", errors="replace"), nbytes=len(raw))


def iter_markdown_files(path: str):
    """Yield markdown file paths: the file itself, or *.md under a directory."""
    if os.path.isfile(path):
        yield path
        return
    for root, dirs, files in os.walk(path):
        dirs.sort()
        for name in sorted(files):
            if name.lower().endswith((".md", ".markdown", ".mdown", ".mkd")):
                yield os.path.join(root, name)


def analyze_path(path: str) -> Stats:
    return Stats(files=[analyze_file(p) for p in iter_markdown_files(path)])
