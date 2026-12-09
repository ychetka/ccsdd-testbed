# markdown-stats

INSTRUCT sev_b7615c38f37db36531973920 (seat:ai-director)

- New markdown-stats service: core analysis logic (files, lines, words,
  headers by level, links, code blocks).
- `mdstats` CLI: file/directory path, recursive scan, JSON and text output.
- HTTP API (starlette + uvicorn): `GET /api/health`, `GET/POST /api/stats`
  (server path or file upload), frontend served as static files.
- Frontend: single-page vanilla-JS UI — per-file table, summary cards,
  file size distribution chart.
- pytest tests for core logic and CLI; README with run instructions.

bump: minor
