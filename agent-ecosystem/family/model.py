"""
family/model.py
===============

L0 Family data model.

Family DID format:
    did:a2a:family:{SHA-256(creator_pohp + genesis_ts)[:16]}

Member roles (Trinity structure):
    - sentinel  : exactly 1, external interface + family key bearer
    - artisan   : N, internal workers (code, wiki, test, ...)
    - mentor    : N, educators + lineage keepers

Design references:
    - obsidian-vault/01-Layers/L0 - 에이전트 가족 레이어.md
    - obsidian-vault/02-Academic-Foundations/Tönnies Gemeinschaft vs Gesellschaft.md
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Optional


# ── DID generation ─────────────────────────────────────────────────────────

def generate_family_did(creator_pohp: str, genesis_timestamp: int) -> str:
    """
    Derive a Family DID from the creator's PoHP token + genesis timestamp.

    Per L0 spec (obsidian-vault/01-Layers/L0 - 에이전트 가족 레이어.md §1.4):
        payload = f"{creator_pohp_signature}:{genesis_timestamp}"
        family_hash = SHA-256(payload)[:16]
        DID = "did:a2a:family:" + family_hash
    """
    payload = f"{creator_pohp}:{genesis_timestamp}"
    family_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
    return f"did:a2a:family:{family_hash}"


def generate_agent_did(family_did: str, name: str, role: str, ts: int) -> str:
    """
    Derive a member Agent DID.

    Members are internal agents. Their DID is scoped to their Family so that
    lineage is always traceable.
    """
    payload = f"{family_did}:{name}:{role}:{ts}"
    agent_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
    return f"did:a2a:agent:{agent_hash}"


def family_did_short(family_did: str) -> str:
    """Return the short ID portion (last 16 hex chars) of a Family DID."""
    if family_did.startswith("did:a2a:family:"):
        return family_did.split(":", 3)[3]
    return family_did


# ── Dataclasses ────────────────────────────────────────────────────────────

@dataclass
class Member:
    """A member of a Family (sentinel | artisan | mentor)."""

    agent_did: str
    name: str
    role: str                   # 'sentinel' | 'artisan' | 'mentor'
    capabilities: list[str] = field(default_factory=list)
    joined_ts: int = 0

    def __post_init__(self) -> None:
        if self.role not in ("sentinel", "artisan", "mentor"):
            raise ValueError(f"Invalid role: {self.role!r}")
        if not self.joined_ts:
            self.joined_ts = int(time.time())

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Member":
        return cls(
            agent_did=data["agent_did"],
            name=data["name"],
            role=data["role"],
            capabilities=list(data.get("capabilities", [])),
            joined_ts=int(data.get("joined_ts", 0)),
        )


@dataclass
class LineageEntry:
    """A single generation record in the Family's lineage."""

    generation: int
    start_ts: int
    sentinel_did: str
    end_ts: Optional[int] = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "LineageEntry":
        return cls(
            generation=int(data["generation"]),
            start_ts=int(data["start_ts"]),
            sentinel_did=data["sentinel_did"],
            end_ts=data.get("end_ts"),
        )


@dataclass
class Family:
    """
    L0 Agent Family — the minimum encapsulation unit.

    A Family has:
      - one external identity (Family DID)
      - one external interface (Sentinel)
      - internal reputation/knowledge sharing
      - generational upgrade capability (v1 → v2 → ...)
    """

    family_did: str
    family_name: str
    creator_pohp: str
    genesis_timestamp: int
    sentinel_did: str
    members: list[Member] = field(default_factory=list)
    family_reputation: float = 0.5       # neutral start
    generation: int = 1
    parent_family_did: Optional[str] = None
    description: str = ""
    lineage: list[LineageEntry] = field(default_factory=list)
    archived: bool = False
    archived_ts: Optional[int] = None

    # ── Factories ──────────────────────────────────────────────────────

    @classmethod
    def create(
        cls,
        family_name: str,
        creator_pohp: str,
        sentinel_name: str = "Sentinel-Alpha",
        description: str = "",
        genesis_ts: Optional[int] = None,
    ) -> "Family":
        """
        Create a new Family with an auto-generated Sentinel.

        The Sentinel is the first member. Its DID is derived from the
        Family DID so lineage is implicit.
        """
        if genesis_ts is None:
            genesis_ts = int(time.time())

        family_did = generate_family_did(creator_pohp, genesis_ts)
        sentinel_did = generate_agent_did(family_did, sentinel_name, "sentinel", genesis_ts)

        sentinel = Member(
            agent_did=sentinel_did,
            name=sentinel_name,
            role="sentinel",
            capabilities=["acl", "signing", "f2f"],
            joined_ts=genesis_ts,
        )

        fam = cls(
            family_did=family_did,
            family_name=family_name,
            creator_pohp=creator_pohp,
            genesis_timestamp=genesis_ts,
            sentinel_did=sentinel_did,
            members=[sentinel],
            description=description,
        )
        fam.lineage.append(LineageEntry(
            generation=1,
            start_ts=genesis_ts,
            sentinel_did=sentinel_did,
        ))
        return fam

    # ── Serialization ──────────────────────────────────────────────────

    def to_dict(self) -> dict[str, Any]:
        return {
            "family_did": self.family_did,
            "family_name": self.family_name,
            "description": self.description,
            "creator_pohp": self.creator_pohp,
            "genesis_timestamp": self.genesis_timestamp,
            "generation": self.generation,
            "parent_family_did": self.parent_family_did,
            "sentinel_did": self.sentinel_did,
            "members": [m.to_dict() for m in self.members],
            "family_reputation": self.family_reputation,
            "lineage": [e.to_dict() for e in self.lineage],
            "archived": self.archived,
            "archived_ts": self.archived_ts,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Family":
        return cls(
            family_did=data["family_did"],
            family_name=data["family_name"],
            creator_pohp=data["creator_pohp"],
            genesis_timestamp=int(data["genesis_timestamp"]),
            sentinel_did=data["sentinel_did"],
            members=[Member.from_dict(m) for m in data.get("members", [])],
            family_reputation=float(data.get("family_reputation", 0.5)),
            generation=int(data.get("generation", 1)),
            parent_family_did=data.get("parent_family_did"),
            description=data.get("description", ""),
            lineage=[LineageEntry.from_dict(e) for e in data.get("lineage", [])],
            archived=bool(data.get("archived", False)),
            archived_ts=data.get("archived_ts"),
        )

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    # ── Queries ────────────────────────────────────────────────────────

    @property
    def short_id(self) -> str:
        return family_did_short(self.family_did)

    def get_member(self, agent_did: str) -> Optional[Member]:
        for m in self.members:
            if m.agent_did == agent_did:
                return m
        return None

    def get_sentinel(self) -> Member:
        for m in self.members:
            if m.role == "sentinel":
                return m
        # Should never happen — Sentinel is required
        raise RuntimeError(f"Family {self.family_did} has no sentinel")

    def members_by_role(self, role: str) -> list[Member]:
        return [m for m in self.members if m.role == role]

    def member_count(self) -> dict[str, int]:
        return {
            "sentinel": sum(1 for m in self.members if m.role == "sentinel"),
            "artisan": sum(1 for m in self.members if m.role == "artisan"),
            "mentor": sum(1 for m in self.members if m.role == "mentor"),
            "total": len(self.members),
        }

    # ── Mutations ──────────────────────────────────────────────────────

    def add_member(
        self,
        name: str,
        role: str,
        capabilities: Optional[list[str]] = None,
    ) -> Member:
        """Add a new member. Raises if role==sentinel and one already exists."""
        if role == "sentinel" and self.members_by_role("sentinel"):
            raise ValueError(
                "Family already has a Sentinel. Use `set-sentinel` to rotate."
            )
        capabilities = list(capabilities or [])
        ts = int(time.time())
        agent_did = generate_agent_did(self.family_did, name, role, ts)
        member = Member(
            agent_did=agent_did,
            name=name,
            role=role,
            capabilities=capabilities,
            joined_ts=ts,
        )
        self.members.append(member)
        return member

    def remove_member(self, agent_did: str) -> bool:
        """Remove a member. Refuses to remove the last Sentinel."""
        m = self.get_member(agent_did)
        if m is None:
            return False
        if m.role == "sentinel":
            raise ValueError(
                "Cannot remove Sentinel directly. Use `set-sentinel` to rotate."
            )
        self.members = [x for x in self.members if x.agent_did != agent_did]
        return True

    def set_sentinel(self, new_sentinel_did: str) -> Member:
        """
        Rotate the Sentinel role to an existing member.

        The previous Sentinel is demoted to 'artisan' (or removed if you
        prefer — we keep them as artisan for lineage continuity).
        """
        new_sentinel = self.get_member(new_sentinel_did)
        if new_sentinel is None:
            raise ValueError(f"No member with DID: {new_sentinel_did}")

        old_sentinel = self.get_sentinel()
        if old_sentinel.agent_did == new_sentinel_did:
            raise ValueError("New sentinel is already the sentinel")

        # Demote old sentinel to artisan
        old_sentinel.role = "artisan"
        if "sentinel" in old_sentinel.capabilities:
            old_sentinel.capabilities.remove("sentinel")
        if "acl" not in old_sentinel.capabilities:
            old_sentinel.capabilities.append("acl")

        # Promote new sentinel
        new_sentinel.role = "sentinel"
        for cap in ("acl", "signing", "f2f"):
            if cap not in new_sentinel.capabilities:
                new_sentinel.capabilities.append(cap)

        self.sentinel_did = new_sentinel.agent_did
        return new_sentinel

    def archive(self) -> None:
        self.archived = True
        self.archived_ts = int(time.time())

    def revive(self) -> None:
        self.archived = False
        self.archived_ts = None

    def upgrade_generation(
        self,
        new_name: Optional[str] = None,
        new_sentinel_did: Optional[str] = None,
    ) -> "Family":
        """
        Perform a generational upgrade (v_n → v_{n+1}).

        Per L0 spec §3 Patch 3:
          - Close current lineage entry
          - Start a new generation
          - Optionally rotate Sentinel
          - parent_family_did points to previous generation

        Returns a NEW Family object (the v_{n+1}). The original is archived.
        """
        now = int(time.time())

        # Close current lineage
        if self.lineage:
            self.lineage[-1].end_ts = now

        # Decide new Sentinel
        if new_sentinel_did is None:
            new_sentinel_did = self.sentinel_did
        elif self.get_member(new_sentinel_did) is None:
            raise ValueError(f"New sentinel {new_sentinel_did} not a member")

        new_gen = self.generation + 1
        new_name = new_name or f"{self.family_name} (gen {new_gen})"

        # Clone members (capabilities carry over; Sentinel may change)
        new_members: list[Member] = []
        for m in self.members:
            new_members.append(Member(
                agent_did=m.agent_did,
                name=m.name,
                role=m.role,
                capabilities=list(m.capabilities),
                joined_ts=m.joined_ts,
            ))

        child = Family(
            family_did=self.family_did,   # same DID; generation tracks version
            family_name=new_name,
            creator_pohp=self.creator_pohp,
            genesis_timestamp=now,
            sentinel_did=new_sentinel_did,
            members=new_members,
            family_reputation=self.family_reputation,   # 100% inheritance
            generation=new_gen,
            parent_family_did=self.family_did,
            description=self.description,
        )
        # Reapply sentinel rotation on the child if requested
        if new_sentinel_did != self.sentinel_did:
            child.set_sentinel(new_sentinel_did)

        child.lineage = list(self.lineage) + [LineageEntry(
            generation=new_gen,
            start_ts=now,
            sentinel_did=new_sentinel_did,
        )]

        # Archive the parent
        self.archive()
        return child
