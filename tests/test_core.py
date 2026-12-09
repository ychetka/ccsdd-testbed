import json
import subprocess
import sys
from pathlib import Path

import pytest

from backend.mdstats.core import analyze_path, analyze_text

SAMPLE = """\
# Title

Some intro words with a [link](https://example.com) and https://bare.example/x.

## Section A

```python
# not a header
code_word = 1
```

### Sub

More words here.
"""


def test_analyze_text_counts(tmp_path):
    st = analyze_text("sample.md", SAMPLE)
    assert st.lines == len(SAMPLE.splitlines())
    assert st.headers["h1"] == 1
    assert st.headers["h2"] == 1
    assert st.headers["h3"] == 1
    assert st.headers["h4"] == 0
    # [link](url) + bare URL = 2
    assert st.links == 2
    assert st.code_blocks == 1


def test_words_exclude_code():
    st = analyze_text("x.md", "one two\n```\nnot counted here\n```\nthree\n")
    # words outside the fence only: "one two" (2) + "three" (1)
    assert st.words == 3
    assert st.code_blocks == 1


def test_unclosed_fence_counts_as_block():
    st = analyze_text("x.md", "text\n```\nunclosed\n")
    assert st.code_blocks == 1


def test_tilde_fence_and_header_edges():
    st = analyze_text("x.md", "~~~\n# hidden\n~~~\n# visible\n####### not-a-header\n")
    assert st.code_blocks == 1
    assert st.headers["h1"] == 1


def test_analyze_path_recurses(tmp_path):
    (tmp_path / "a.md").write_text("# A\nhello\n")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.md").write_text("## B\nworld [x](y)\n")
    (tmp_path / "c.txt").write_text("not markdown")
    stats = analyze_path(str(tmp_path)).to_dict()
    assert stats["totals"]["files"] == 2
    assert stats["totals"]["headers"]["h1"] == 1
    assert stats["totals"]["headers"]["h2"] == 1
    assert stats["totals"]["links"] == 1
    paths = [f["path"] for f in stats["files"]]
    assert str(tmp_path / "a.md") in paths
    assert str(sub / "b.md") in paths


def test_analyze_single_file(tmp_path):
    f = tmp_path / "only.md"
    f.write_text("# H\none two three\n")
    stats = analyze_path(str(f)).to_dict()
    assert stats["totals"]["files"] == 1
    assert stats["totals"]["words"] == 5


def test_cli_json_on_file(tmp_path):
    f = tmp_path / "doc.md"
    f.write_text("# T\nw1 w2\n")
    out = subprocess.run(
        [sys.executable, "-m", "backend.mdstats.cli", "--json", str(f)],
        capture_output=True, text=True, check=True,
        cwd=Path(__file__).resolve().parent.parent,
    )
    data = json.loads(out.stdout)
    assert data["totals"]["files"] == 1
    assert data["files"][0]["headers"]["h1"] == 1


def test_cli_text_output(tmp_path):
    f = tmp_path / "doc.md"
    f.write_text("# T\nw1 w2\n")
    out = subprocess.run(
        [sys.executable, "-m", "backend.mdstats.cli", str(f)],
        capture_output=True, text=True, check=True,
        cwd=Path(__file__).resolve().parent.parent,
    )
    assert "TOTAL: 1 file(s)" in out.stdout
    assert "h1=1" in out.stdout
