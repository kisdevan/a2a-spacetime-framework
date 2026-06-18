"""
webapp/routes/auth.py
=====================
Authentication routes: register, login, logout, whoami, sessions.
Cookie-based session (token stored in HTTP-only cookie).
"""

from __future__ import annotations

from fastapi import APIRouter, Request, Response, Cookie, HTTPException
from pydantic import BaseModel, Field

from ..bridge import (
    get_bridge, session_to_dict, error_response,
)
from family.auth import (
    AuthError, InvalidCredentials, UserExists,
    InvalidUsername, WeakPassword,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])

COOKIE_NAME = "a2a_session"
COOKIE_MAX_AGE = 3600  # 1 hour


# ── Models ─────────────────────────────────────────────────────────────

class RegisterReq(BaseModel):
    username: str = Field(min_length=3, max_length=32)
    password: str = Field(min_length=8)


class LoginReq(BaseModel):
    username: str
    password: str


class GrantReq(BaseModel):
    username: str
    role: str  # signer | operator | admin


# ── Helpers ────────────────────────────────────────────────────────────

def _set_session_cookie(resp: Response, token: str) -> None:
    resp.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=COOKIE_MAX_AGE,
        httponly=True,
        samesite="lax",
        path="/",
    )


def _clear_session_cookie(resp: Response) -> None:
    resp.delete_cookie(COOKIE_NAME, path="/")


def _get_session(token: str | None):
    """Resolve current AuthSession from cookie token."""
    if not token:
        return None
    bridge = get_bridge()
    return bridge.user_store.get_session(token)


# ── Routes ─────────────────────────────────────────────────────────────

@router.post("/register")
async def register(req: RegisterReq):
    bridge = get_bridge()
    try:
        username = bridge.register(req.username, req.password)
        return {"ok": True, "username": username}
    except (UserExists, InvalidUsername, WeakPassword) as e:
        raise HTTPException(status_code=400, detail=error_response(e))
    except AuthError as e:
        raise HTTPException(status_code=400, detail=error_response(e))


@router.post("/login")
async def login(req: LoginReq, response: Response):
    bridge = get_bridge()
    try:
        sess = bridge.login(req.username, req.password)
    except InvalidCredentials as e:
        raise HTTPException(status_code=401, detail=error_response(e))
    _set_session_cookie(response, sess.token)
    return {"ok": True, "session": session_to_dict(sess)}


@router.post("/logout")
async def logout(response: Response, a2a_session: str | None = Cookie(default=None)):
    bridge = get_bridge()
    if a2a_session:
        bridge.logout(a2a_session)
    _clear_session_cookie(response)
    return {"ok": True}


@router.get("/whoami")
async def whoami(a2a_session: str | None = Cookie(default=None)):
    sess = _get_session(a2a_session)
    if sess is None:
        return {"authenticated": False}
    bridge = get_bridge()
    # Get user's roles across families
    account = bridge.user_store.get_user(sess.username)
    roles = account.family_roles if account else {}
    # Enrich with family names
    enriched = {}
    for fam_did, role in roles.items():
        try:
            fam = bridge.store.load_by_query(fam_did)
            enriched[fam.short_id] = {
                "family_did": fam_did,
                "family_name": fam.family_name,
                "role": role,
            }
        except Exception:
            enriched[fam_did[-12:]] = {
                "family_did": fam_did,
                "family_name": "(unknown)",
                "role": role,
            }
    return {
        "authenticated": True,
        "session": session_to_dict(sess),
        "username": sess.username,
        "roles": enriched,
    }


@router.get("/users")
async def list_users():
    """List all registered users (public for demo)."""
    bridge = get_bridge()
    users = []
    for u in bridge.user_store.list_users():
        users.append({
            "username": u.username,
            "created_ts": u.created_ts,
            "family_count": len(u.family_roles),
        })
    return {"users": users}


@router.post("/families/{family_id}/grant")
async def grant_role(
    family_id: str,
    req: GrantReq,
    a2a_session: str | None = Cookie(default=None),
):
    """Grant a role on a family (admin only)."""
    sess = _get_session(a2a_session)
    if sess is None:
        raise HTTPException(status_code=401, detail={"error": "NotAuthenticated"})
    bridge = get_bridge()
    try:
        fam = bridge.store.load_by_query(family_id)
    except Exception:
        raise HTTPException(status_code=404, detail={"error": "FamilyNotFound"})
    try:
        bridge.user_store.grant_role(
            admin_username=sess.username,
            target_username=req.username,
            family_did=fam.family_did,
            role=req.role,
        )
        bridge.audit.log(sess, "grant_role", fam.family_did, {
            "target": req.username, "role": req.role,
        })
    except AuthError as e:
        raise HTTPException(status_code=403, detail=error_response(e))
    return {"ok": True, "granted": req.role, "to": req.username}
