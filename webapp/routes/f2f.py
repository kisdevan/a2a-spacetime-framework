"""
webapp/routes/f2f.py
====================
Family-to-Family messaging: send + inbox.
"""

from __future__ import annotations

from fastapi import APIRouter, Cookie, HTTPException
from pydantic import BaseModel, Field

from ..bridge import get_bridge, f2f_to_dict, error_response
from ..routes.auth import _get_session
from family.auth import AuthError, InsufficientRole, SessionExpired

router = APIRouter(prefix="/api/f2f", tags=["f2f"])


class SendReq(BaseModel):
    from_family: str
    to_family: str
    message: str = Field(min_length=1, max_length=4096)


@router.post("/send")
async def send_message(req: SendReq, a2a_session: str | None = Cookie(default=None)):
    sess = _get_session(a2a_session)
    if sess is None:
        raise HTTPException(status_code=401, detail={"error": "NotAuthenticated"})
    bridge = get_bridge()
    try:
        envelope = bridge.send_f2f(
            sess, req.from_family, req.to_family, req.message,
        )
    except (InsufficientRole, SessionExpired) as e:
        raise HTTPException(status_code=403, detail=error_response(e))
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail={"error": "FamilyNotFound", "message": str(e)})
    return f2f_to_dict(envelope)


@router.get("/inbox/{family_id}")
async def get_inbox(family_id: str, verify: bool = True):
    bridge = get_bridge()
    try:
        messages = bridge.f2f_inbox(family_id, verify=verify)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail={"error": "FamilyNotFound"})
    return {
        "family_id": family_id,
        "count": len(messages),
        "messages": messages,
    }


@router.delete("/inbox/{family_id}")
async def clear_inbox(family_id: str, a2a_session: str | None = Cookie(default=None)):
    sess = _get_session(a2a_session)
    if sess is None:
        raise HTTPException(status_code=401, detail={"error": "NotAuthenticated"})
    bridge = get_bridge()
    from family.f2f import clear_inbox as _clear
    try:
        fam = bridge.store.load_by_query(family_id)
        count = _clear(bridge.store, fam.family_did)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail={"error": "FamilyNotFound"})
    return {"ok": True, "cleared": count}
