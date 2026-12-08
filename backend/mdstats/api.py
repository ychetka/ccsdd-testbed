"""HTTP API for markdown-stats, built on starlette + uvicorn.

Endpoints:
  GET  /api/health          -> {"status": "ok"}
  GET  /api/stats?path=...  -> stats for a server-side path (default ".")
  POST /api/stats           -> multipart upload of a single .md file ("file")

The frontend under frontend/ is served as static files at /.
"""

from __future__ import annotations

import os

from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from .core import analyze_path, analyze_text

FRONTEND_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "frontend"
)


async def health(request):
    return JSONResponse({"status": "ok"})


async def stats(request):
    if request.method == "POST":
        form = await request.form()
        upload = form.get("file")
        if upload is None:
            return JSONResponse({"error": "no file uploaded"}, status_code=400)
        raw = await upload.read()
        st = analyze_text(
            upload.filename or "upload",
            raw.decode("utf-8", errors="replace"),
            nbytes=len(raw),
        )
        return JSONResponse({"totals": None, "files": [st.to_dict()]})
    path = request.query_params.get("path", ".")
    if not os.path.exists(path):
        return JSONResponse({"error": f"no such path: {path}"}, status_code=404)
    return JSONResponse(analyze_path(path).to_dict())


routes = [
    Route("/api/health", health),
    Route("/api/stats", stats, methods=["GET", "POST"]),
    Mount("/", app=StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend"),
]

app = Starlette(routes=routes)


def main():
    import uvicorn

    uvicorn.run(app, host=os.environ.get("MDSTATS_HOST", "127.0.0.1"),
                port=int(os.environ.get("MDSTATS_PORT", "8000")))


if __name__ == "__main__":
    main()
