"""mdstats CLI — collect markdown statistics for a file or directory."""

from __future__ import annotations

import argparse
import json
import sys

from .core import analyze_path


def render_text(stats: dict) -> str:
    out = []
    header = f"{'FILE':<50} {'LINES':>6} {'WORDS':>6} {'HDRS':>5} {'LINKS':>6} {'CODE':>5} {'BYTES':>8}"
    out.append(header)
    out.append("-" * len(header))
    for f in stats["files"]:
        hdrs = sum(f["headers"].values())
        out.append(
            f"{f['path'][:50]:<50} {f['lines']:>6} {f['words']:>6} {hdrs:>5} "
            f"{f['links']:>6} {f['code_blocks']:>5} {f['bytes']:>8}"
        )
    t = stats["totals"]
    out.append("-" * len(header))
    out.append(
        f"TOTAL: {t['files']} file(s), {t['lines']} lines, {t['words']} words, "
        f"{t['links']} links, {t['code_blocks']} code blocks, {t['bytes']} bytes"
    )
    out.append(
        "headers: " + ", ".join(f"{k}={v}" for k, v in t["headers"].items() if v)
        if any(t["headers"].values())
        else "headers: none"
    )
    return "\n".join(out)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="mdstats", description="Markdown statistics for a file or directory"
    )
    p.add_argument("path", help="markdown file or directory to scan recursively")
    p.add_argument("--json", action="store_true", help="emit JSON instead of text")
    args = p.parse_args(argv)

    stats = analyze_path(args.path).to_dict()
    if args.json:
        print(json.dumps(stats, ensure_ascii=False, indent=2))
    else:
        print(render_text(stats))
    return 0


if __name__ == "__main__":
    sys.exit(main())
