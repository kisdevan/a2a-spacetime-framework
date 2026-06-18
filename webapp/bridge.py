"""
webapp/bridge.py
================
FamilyRuntimeBridge singleton wrapper + WebSocket event broadcaster.

Bridges the L0 Family CLI world to the web world. Provides:
- Singleton bridge instance (shared across requests)
- Audit log tail-based event broadcasting (WebSocket fan-out)
- Helper functions for serialization (dataclass → dict)
"""

from __future__ import annotations

import asyncio
import json
import os
import threading
import time
from pathlib import Path
from typing import Any, Optional

# Make family/ importable
_AGENT_ECO = Path(__file__).resolve().parent.parent / "agent-ecosystem"
import sys
if str(_AGENT_ECO) not in sys.path:
    sys.path.insert(0, str(_AGENT_ECO))

from family.runtime_bridge import FamilyRuntimeBridge
from family.auth import AuthSession, AuthError, InsufficientRole, SessionExpired
from family.f2f import F2FMessage
from family.model import Family, Member
from family.crypto import SignatureBundle


# ── Path setup ─────────────────────────────────────────────────────────

def default_webapp_home() -> str:
    """Isolated state directory for the webapp demo."""
    env = os.environ.get("A2A_FAMILIES_HOME")
    if env:
        return os.path.expanduser(env)
    # Default: ./webapp/.a2a-families (project-local, ephemeral)
    return str(Path(__file__).resolve().parent / ".a2a-families")


# ── Event Broadcaster ──────────────────────────────────────────────────

class EventBroadcaster:
    """
    Fans out audit log entries to all connected WebSocket clients.

    Pattern:
      - Background thread tails audit.jsonl
      - On new line, parse JSON, push to asyncio queue
      - Asyncio task reads queue, broadcasts to all subscribers
    """

    def __init__(self, audit_path: str):
        self.audit_path = audit_path
        self._subscribers: set[asyncio.Queue] = set()
        self._lock = asyncio.Lock()
        self._tail_thread: Optional[threading.Thread] = None
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._stop = threading.Event()
        self._started = False

    def start(self, loop: asyncio.AbstractEventLoop) -> None:
        if self._started:
            return
        self._loop = loop
        self._started = True
        self._tail_thread = threading.Thread(
            target=self._tail_worker, daemon=True, name="audit-tail"
        )
        self._tail_thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._tail_thread:
            self._tail_thread.join(timeout=1.0)

    def _tail_worker(self) -> None:
        """Background thread: tail audit.jsonl and push events."""
        # Wait for file to exist
        while not self._stop.is_set():
            if os.path.exists(self.audit_path):
                break
            time.sleep(0.2)
        if self._stop.is_set():
            return

        # Open and seek to end
        with open(self.audit_path, "r", encoding="utf-8") as f:
            f.seek(0, 2)  # end of file
            while not self._stop.is_set():
                line = f.readline()
                if not line:
                    time.sleep(0.1)
                    continue
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                # Schedule broadcast on main event loop
                if self._loop and self._loop.is_running():
                    asyncio.run_coroutine_threadsafe(
                        self._broadcast(entry), self._loop
                    )

    async def subscribe(self) -> asyncio.Queue:
        async with self._lock:
            q: asyncio.Queue = asyncio.Queue(maxsize=100)
            self._subscribers.add(q)
            return q

    async def unsubscribe(self, q: asyncio.Queue) -> None:
        async with self._lock:
            self._subscribers.discard(q)

    async def _broadcast(self, entry: dict) -> None:
        async with self._lock:
            dead = []
            for q in self._subscribers:
                try:
                    q.put_nowait(entry)
                except asyncio.QueueFull:
                    dead.append(q)
            for q in dead:
                self._subscribers.discard(q)


# ── Singleton bridge + broadcaster (eagerly initialized) ──────────────

_bridge: Optional[FamilyRuntimeBridge] = None
_broadcaster: Optional[EventBroadcaster] = None
_init_lock = threading.Lock()


def _ensure_initialized() -> None:
    """Initialize both bridge and broadcaster. Safe to call multiple times."""
    global _bridge, _broadcaster
    if _bridge is not None and _broadcaster is not None:
        return
    with _init_lock:
        if _bridge is None:
            home = default_webapp_home()
            os.makedirs(home, exist_ok=True)
            _bridge = FamilyRuntimeBridge(base_dir=home)
        if _broadcaster is None:
            audit_path = os.path.join(_bridge.base_dir, "audit.jsonl")
            _broadcaster = EventBroadcaster(audit_path)


def get_bridge() -> FamilyRuntimeBridge:
    _ensure_initialized()
    return _bridge


def get_broadcaster() -> EventBroadcaster:
    _ensure_initialized()
    return _broadcaster


# Eager init on module import (avoids lazy-init inside asyncio loop)
try:
    _ensure_initialized()
except Exception as e:
    # Don't crash module import — defer to runtime
    print(f"[bridge] deferred init: {e}", file=sys.stderr)


# ── Serialization helpers ──────────────────────────────────────────────

def family_to_dict(fam: Family) -> dict:
    """Convert Family to dict with derived fields for UI."""
    return {
        "family_did": fam.family_did,
        "short_id": fam.short_id,
        "family_name": fam.family_name,
        "description": fam.description,
        "creator_pohp": fam.creator_pohp,
        "genesis_timestamp": fam.genesis_timestamp,
        "generation": fam.generation,
        "parent_family_did": fam.parent_family_did,
        "sentinel_did": fam.sentinel_did,
        "members": [member_to_dict(m) for m in fam.members],
        "family_reputation": fam.family_reputation,
        "lineage": [e.to_dict() for e in fam.lineage],
        "archived": fam.archived,
        "archived_ts": fam.archived_ts,
        "member_count": len(fam.members),
    }


def member_to_dict(m: Member) -> dict:
    return {
        "agent_did": m.agent_did,
        "name": m.name,
        "role": m.role,
        "capabilities": list(m.capabilities),
        "joined_ts": m.joined_ts,
        "short_did": m.agent_did.split(":")[-1][:12] if m.agent_did else "",
    }


def session_to_dict(sess: Optional[AuthSession]) -> Optional[dict]:
    if sess is None:
        return None
    return {
        "token": sess.token,
        "username": sess.username,
        "created_ts": sess.created_ts,
        "expires_ts": sess.expires_ts,
        "remaining_seconds": max(0, sess.expires_ts - int(time.time())),
        "family_dids": list(sess.family_dids),
    }


def f2f_to_dict(msg: F2FMessage, verified: Optional[bool] = None) -> dict:
    return {
        "msg_id": msg.msg_id,
        "from_family_did": msg.from_family_did,
        "from_family_name": msg.from_family_name,
        "to_family_did": msg.to_family_did,
        "message": msg.message,
        "signature": msg.signature,
        "algorithm": msg.algorithm,
        "timestamp": msg.timestamp,
        "verified": verified,
    }


# ── Error helpers ──────────────────────────────────────────────────────

def error_response(e: Exception) -> dict:
    """Standard error envelope."""
    if isinstance(e, AuthError):
        return {"error": type(e).__name__, "message": str(e)}
    return {"error": "InternalError", "message": str(e)}


__all__ = [
    "get_bridge",
    "get_broadcaster",
    "EventBroadcaster",
    "family_to_dict",
    "member_to_dict",
    "session_to_dict",
    "f2f_to_dict",
    "error_response",
    "default_webapp_home",
]
