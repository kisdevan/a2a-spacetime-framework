"""
webapp/routes/crypto.py
=======================
Sign messages + verify signatures.
"""

from __future__ import annotations

from fastapi import APIRouter, Cookie, HTTPException
from pydantic import BaseModel, Field

from ..bridge import get_bridge, error_response
from ..routes.auth import _get_session
from family.auth import AuthError, InsufficientRole, SessionExpired

router = APIRouter(prefix="/api/crypto", tags=["crypto"])


class SignReq(BaseModel):
    family: str
    message: str = Field(min_length=1, max_length=4096)


class VerifyReq(BaseModel):
    family: str
    message: str
    signature: str


@router.post("/sign")
async def sign(req: SignReq, a2a_session: str | None = Cookie(default=None)):
    sess = _get_session(a2a_session)
    if sess is None:
        raise HTTPException(status_code=401, detail={"error": "NotAuthenticated"})
    bridge = get_bridge()
    try:
        bundle = bridge.sign_as_family(sess, req.family, req.message)
    except (InsufficientRole, SessionExpired) as e:
        raise HTTPException(status_code=403, detail=error_response(e))
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail={"error": "FamilyNotFound"})
    return bundle


@router.post("/verify")
async def verify(req: VerifyReq):
    """Verify is public — no auth required."""
    bridge = get_bridge()
    try:
        ok = bridge.verify_signature(req.family, req.message, req.signature)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail={"error": "FamilyNotFound"})
    return {"valid": ok}
