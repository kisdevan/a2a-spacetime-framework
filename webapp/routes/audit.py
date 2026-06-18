"""
webapp/routes/audit.py
======================
Audit log endpoints.
"""

from __future__ import annotations

from fastapi import APIRouter

from ..bridge import get_bridge

router = APIRouter(prefix="/api/audit", tags=["audit"])


@router.get("")
@router.get("/")
async def recent_entries(limit: int = 50):
    bridge = get_bridge()
    entries = bridge.audit_entries(limit=limit)
    return {"count": len(entries), "entries": entries}


@router.get("/stats")
async def stats():
    """High-level stats for dashboard."""
    bridge = get_bridge()
    entries = bridge.audit_entries(limit=500)
    # Count by action
    by_action: dict[str, int] = {}
    by_user: dict[str, int] = {}
    for e in entries:
        by_action[e.get("action", "?")] = by_action.get(e.get("action", "?"), 0) + 1
        by_user[e.get("username", "?")] = by_user.get(e.get("username", "?"), 0) + 1
    # Family stats
    families = bridge.list_families(include_archived=True)
    active = [f for f in families if not f.get("archived")]
    total_members = sum(f.get("member_count", 0) for f in families)
    return {
        "audit_total": len(entries),
        "audit_by_action": by_action,
        "audit_by_user": by_user,
        "families_total": len(families),
        "families_active": len(active),
        "total_members": total_members,
        "users_count": len(bridge.user_store.list_users()),
    }
