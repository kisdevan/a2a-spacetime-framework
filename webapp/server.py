"""
webapp/server.py
================
FastAPI application for the A2A Spacetime Framework web demo.

Run:
    python -m webapp.run
    (or) python webapp/run.py
"""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from .bridge import get_broadcaster


# ── Paths ──────────────────────────────────────────────────────────────

WEBAPP_DIR = Path(__file__).resolve().parent
STATIC_DIR = WEBAPP_DIR / "static"


# ── Lifespan: start/stop broadcaster ───────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start the audit tail thread when the app boots."""
    bc = get_broadcaster()
    bc.start(asyncio.get_running_loop())
    yield
    bc.stop()


# ── App ────────────────────────────────────────────────────────────────

app = FastAPI(
    title="A2A Spacetime Framework — Web Demo",
    description="Family + Auth + F2F + Audit visualization",
    version="2.1.3",
    lifespan=lifespan,
)


# ── Routes: import all routers ─────────────────────────────────────────

from .routes import auth, families, f2f, crypto, audit  # noqa: E402

app.include_router(auth.router)
app.include_router(families.router)
app.include_router(f2f.router)
app.include_router(crypto.router)
app.include_router(audit.router)


# ── Static files ───────────────────────────────────────────────────────

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
async def index():
    """Serve the SPA shell."""
    return FileResponse(str(STATIC_DIR / "index.html"))


# ── WebSocket: real-time audit events ──────────────────────────────────

@app.websocket("/ws/events")
async def ws_events(ws: WebSocket):
    """
    Push audit log entries to all subscribers in real time.
    Message format: {"ts": int, "username": str, "action": str, ...}
    """
    await ws.accept()
    bc = get_broadcaster()
    queue = await bc.subscribe()
    try:
        # Send a hello event so client knows connection is alive
        await ws.send_json({"type": "ping", "msg": "connected"})
        while True:
            try:
                entry = await asyncio.wait_for(queue.get(), timeout=30.0)
                await ws.send_json({"type": "audit", "data": entry})
            except asyncio.TimeoutError:
                # heartbeat
                await ws.send_json({"type": "ping", "ts": int(asyncio.get_event_loop().time())})
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        await bc.unsubscribe(queue)


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "2.1.3"}
