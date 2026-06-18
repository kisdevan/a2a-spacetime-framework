"""
webapp/routes/families.py
=========================
Family CRUD + members + upgrade + lineage.
"""

from __future__ import annotations

from fastapi import APIRouter, Cookie, HTTPException
from pydantic import BaseModel, Field

from ..bridge import get_bridge, family_to_dict, error_response
from ..routes.auth import _get_session
from family.auth import AuthError, InsufficientRole, SessionExpired
from family.model import Family

router = APIRouter(prefix="/api/families", tags=["families"])


# ── Models ─────────────────────────────────────────────────────────────

class CreateFamilyReq(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    creator_pohp: str = Field(min_length=4)
    sentinel_name: str = "Sentinel"
    description: str = ""


class AddMemberReq(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    role: str = "artisan"  # sentinel | artisan | mentor
    capabilities: list[str] = []


class UpgradeReq(BaseModel):
    new_name: str | None = None
    new_sentinel_did: str | None = None


# ── Routes ─────────────────────────────────────────────────────────────

@router.get("")
@router.get("/")
async def list_families(include_archived: bool = False):
    bridge = get_bridge()
    entries = bridge.list_families(include_archived=include_archived)
    # Enrich with member count + sentinel
    out = []
    for e in entries:
        out.append({
            "family_did": e["family_did"],
            "short_id": e["short_id"],
            "family_name": e["name"],
            "generation": e["generation"],
            "archived": e["archived"],
            "member_count": e["member_count"],
            "sentinel_did": e.get("sentinel_did", "")[-12:],
            "updated_ts": e.get("updated_ts", 0),
        })
    return {"families": out, "count": len(out)}


@router.get("/{family_id}")
async def show_family(family_id: str):
    bridge = get_bridge()
    try:
        fam = bridge.show_family(family_id)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail={"error": "FamilyNotFound", "message": str(e)})
    return family_to_dict(fam)


@router.post("")
@router.post("/")
async def create_family(req: CreateFamilyReq, a2a_session: str | None = Cookie(default=None)):
    sess = _get_session(a2a_session)
    if sess is None:
        raise HTTPException(status_code=401, detail={"error": "NotAuthenticated"})
    bridge = get_bridge()
    try:
        fam = bridge.create_family(
            sess, req.name, req.creator_pohp,
            sentinel_name=req.sentinel_name,
            description=req.description,
        )
    except AuthError as e:
        raise HTTPException(status_code=403, detail=error_response(e))
    return family_to_dict(fam)


@router.post("/{family_id}/upgrade")
async def upgrade_family(
    family_id: str,
    req: UpgradeReq,
    a2a_session: str | None = Cookie(default=None),
):
    sess = _get_session(a2a_session)
    if sess is None:
        raise HTTPException(status_code=401, detail={"error": "NotAuthenticated"})
    bridge = get_bridge()
    try:
        child = bridge.upgrade_family(
            sess, family_id,
            new_name=req.new_name,
            new_sentinel_did=req.new_sentinel_did,
        )
    except (InsufficientRole, SessionExpired) as e:
        raise HTTPException(status_code=403, detail=error_response(e))
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail={"error": "FamilyNotFound"})
    return family_to_dict(child)


@router.get("/{family_id}/members")
async def list_members(family_id: str):
    bridge = get_bridge()
    try:
        fam = bridge.show_family(family_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail={"error": "FamilyNotFound"})
    return {
        "family_did": fam.family_did,
        "family_name": fam.family_name,
        "members": [m.to_dict() for m in fam.members],
        "counts": fam.member_count(),
    }


@router.post("/{family_id}/members")
async def add_member(
    family_id: str,
    req: AddMemberReq,
    a2a_session: str | None = Cookie(default=None),
):
    sess = _get_session(a2a_session)
    if sess is None:
        raise HTTPException(status_code=401, detail={"error": "NotAuthenticated"})
    bridge = get_bridge()
    try:
        agent = bridge.spawn_member(
            sess, family_id, req.name, req.role, req.capabilities,
        )
    except (InsufficientRole, SessionExpired) as e:
        raise HTTPException(status_code=403, detail=error_response(e))
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail={"error": "FamilyNotFound"})
    except ValueError as e:
        raise HTTPException(status_code=400, detail={"error": "InvalidRole", "message": str(e)})
    return {
        "ok": True,
        "agent": {
            "did": agent.did,
            "name": agent.name,
            "role": agent.role,
            "capabilities": agent.capabilities,
        },
    }


@router.get("/{family_id}/lineage")
async def lineage(family_id: str):
    bridge = get_bridge()
    try:
        fam = bridge.show_family(family_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail={"error": "FamilyNotFound"})
    return {
        "family_did": fam.family_did,
        "family_name": fam.family_name,
        "generation": fam.generation,
        "lineage": [e.to_dict() for e in fam.lineage],
    }


@router.get("/{family_id}/pubkey")
async def get_pubkey(family_id: str):
    bridge = get_bridge()
    try:
        fam = bridge.show_family(family_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail={"error": "FamilyNotFound"})
    from family.crypto import FamilyCrypto
    if not FamilyCrypto.has_public_key(bridge.store.keys_dir, fam.short_id):
        raise HTTPException(status_code=404, detail={"error": "NoPublicKey"})
    pub_pem = FamilyCrypto.load_public_pem(bridge.store.keys_dir, fam.short_id)
    return {
        "family_did": fam.family_did,
        "short_id": fam.short_id,
        "public_key_pem": pub_pem,
    }
