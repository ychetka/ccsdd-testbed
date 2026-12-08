# markdown-stats

Markdown document analysis toolkit: a `mdstats` CLI, an HTTP API and a
single-page web UI in one repository.

## Layout

```
backend/    Python package mdstats (core / CLI / API)
frontend/   static SPA (vanilla JS, no build step)
tests/      pytest tests for the core logic
.changes/   canon change fragments
```

## Getting started

Dependencies: `starlette`, `uvicorn`, `python-multipart` (file uploads),
`pytest` for tests — see `requirements.txt`.

```bash
pip install -r requirements.txt   # or --break-system-packages on Debian

# CLI: path to a file or directory (scanned recursively)
python -m backend.mdstats.cli .
python -m backend.mdstats.cli README.md --json

# API + web UI (static files served by the same process)
python -m backend.mdstats.api     # http://127.0.0.1:8000
```

## API

| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | `{"status": "ok"}` |
| GET | `/api/stats?path=...` | stats for a server-side path (default `.`) |
| POST | `/api/stats` | multipart upload of one `.md` file (field `file`) |

## Framework choice

**starlette + uvicorn** — already present in the environment (neither FastAPI
nor Flask is), lightweight, and provide static file serving
(`StaticFiles(html=True)`) plus ASGI testability with no extra dependencies.
Frontend is vanilla JS: the "no build infrastructure" requirement makes CDN
frameworks overkill for a single page.

## Metric semantics

- Headers — ATX only (`#`..`######`), outside fenced blocks.
- Code blocks — fenced blocks ``` / ~~~; an unclosed fence at EOF counts as a block.
- Links — `[text](url)`, `<http://...>` and bare `http(s)://` outside code.
- Words — whitespace-separated tokens outside fenced code.

## Tests

```bash
python -m pytest tests/ -v
```
