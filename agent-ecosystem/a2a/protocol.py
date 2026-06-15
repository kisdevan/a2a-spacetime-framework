"""
A2A Protocol Core — Agent Card, DID, Message, Event
=====================================================
Layer 1 (Ontological): Mitdasein + Semantic A2A
Layer 2 (Physical):    Inference Spacetime (PoTG simulation)

Every agent carries a DID, publishes an Agent Card,
and communicates solely through typed A2A messages.
"""

from __future__ import annotations

import uuid
import time
import hashlib
import json
from datetime import datetime, timezone
from enum import Enum
from dataclasses import dataclass, field, asdict
from typing import Any, Optional


# ── Layer 1: DID & Agent Card ──────────────────────────────────────────────

def generate_did(method: str = "a2a", seed: str = "") -> str:
    """Generate a W3C-compatible decentralized identifier (did:a2a:...)."""
    unique = seed or uuid.uuid4().hex
    return f"did:{method}:{unique}"


@dataclass
class AgentCard:
    """
    Layer 1 — Ontological identity card.
    An agent declares its capabilities, not its implementation.
    Peers validate the card through attestation (Layer 1 defense).
    """
    did: str
    name: str
    description: str
    capabilities: list[str] = field(default_factory=list)
    version: str = "0.1.0"
    layer_tags: list[str] = field(default_factory=list)   # e.g. ["L1","L3","L5"]
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    public_key: str = ""           # For attestation verification
    metadata: dict = field(default_factory=dict)

    def fingerprint(self) -> str:
        """Content-hash for integrity verification."""
        payload = json.dumps({
            "did": self.did, "name": self.name,
            "capabilities": sorted(self.capabilities),
        }, sort_keys=True)
        return hashlib.sha256(payload.encode()).hexdigest()[:16]

    def to_dict(self) -> dict:
        return asdict(self)


# ── Layer 2: Inference Spacetime (PoTG simulation) ────────────────────────

@dataclass
class SpacetimeAnchor:
    """
    Layer 2 — Physical/Cryptographic spacetime anchor.
    Simulates ds² = dx² - (c·dt)² causal binding.

    In production this would use real network latency (dx) and
    token generation speed (c = ~20 TPS).  For the MVP we
    simulate with wall-clock timestamps.
    """
    agent_did: str
    timestamp_ns: int = 0          # nanosecond precision
    sequence: int = 0              # monotonic counter
    checksum: str = ""             # content hash (K-V cache checksum analogue)
    light_cone_valid: bool = True  # ds² < 0  ⇒  timelike separation

    def __post_init__(self):
        if self.timestamp_ns == 0:
            self.timestamp_ns = int(time.time() * 1e9)

    def verify_causality(self, other: "SpacetimeAnchor", max_latency_ns: int = 100_000_000) -> bool:
        """
        Check causal ordering: this event must be in other's past light-cone.
        max_latency_ns defaults to 100 ms.
        """
        dt = other.timestamp_ns - self.timestamp_ns
        return dt >= 0 and dt <= max_latency_ns

    def compute_ds_squared(self, dx_ns: int) -> float:
        """
        ds² = dx² - (c·dt)²  (simplified for simulation)
        Negative ⇒ timelike (causally connected).
        """
        c_dt = 0  # In simulation, local processing is instantaneous
        return float(dx_ns ** 2) - float(c_dt ** 2)

    def to_dict(self) -> dict:
        return asdict(self)


# ── A2A Message ────────────────────────────────────────────────────────────

class MessageType(str, Enum):
    """Standard A2A message types."""
    # Discovery
    ANNOUNCE      = "announce"        # Agent publishes its card
    DISCOVER      = "discover"        # Request agent cards
    # Data
    EVENT         = "event"           # Generic event (Layer 3 EDA)
    REQUEST       = "request"         # Request-action
    RESPONSE      = "response"        # Response to request
    # Trust (Layer 3)
    ATTEST        = "attest"          # Peer attestation of capability
    SLASH         = "slash"           # Report malicious behaviour
    # Governance (Layer 4)
    PROPOSAL      = "proposal"        # Governance proposal
    VOTE          = "vote"            # Quadratic vote
    TALLY         = "tally"           # Vote result
    # Human (Layer 5)
    POHP          = "pohp"            # Proof of Human Presence
    ENTROPY       = "entropy"         # Human entropy injection
    # Knowledge
    KNOWLEDGE     = "knowledge"       # Knowledge entry
    IMPROVEMENT   = "improvement"     # Improvement suggestion
    REPORT        = "report"          # Generated report


@dataclass
class A2AMessage:
    """
    The universal envelope for all inter-agent communication.
    Every message is causally-anchored (Layer 2) and
    signed by the sender's DID (Layer 1).
    """
    msg_type: MessageType
    sender_did: str
    recipient_did: str = ""          # Empty = broadcast
    payload: dict = field(default_factory=dict)
    spacetime: Optional[SpacetimeAnchor] = None
    msg_id: str = ""
    reply_to: str = ""               # For request-response correlation
    trust_weight: float = 1.0        # Sender's reputation (EigenTrust)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self):
        if not self.msg_id:
            self.msg_id = f"msg-{uuid.uuid4().hex[:12]}"
        if self.spacetime is None:
            self.spacetime = SpacetimeAnchor(agent_did=self.sender_did)
        if isinstance(self.msg_type, str):
            self.msg_type = MessageType(self.msg_type)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["msg_type"] = self.msg_type.value
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "A2AMessage":
        d = dict(d)
        if "msg_type" in d and isinstance(d["msg_type"], str):
            d["msg_type"] = MessageType(d["msg_type"])
        if "spacetime" in d and isinstance(d["spacetime"], dict):
            d["spacetime"] = SpacetimeAnchor(**d["spacetime"])
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})

    def is_broadcast(self) -> bool:
        return self.recipient_did == ""


# ── Layer 4: Quadratic Voting ──────────────────────────────────────────────

@dataclass
class QuadraticVote:
    """
    Layer 4 — Socio-Political quadratic vote.
    Cost = V² to prevent capital dominance.
    """
    voter_did: str
    proposal_id: str
    vote_credits: int          # Number of credits spent
    direction: int             # +1 for, -1 against
    pohp_bound: bool = False   # Whether bound to a human PoHP (Layer 5)
    nullifier: str = ""        # MACI-style nullifier (prevents double-vote)

    def __post_init__(self):
        if not self.nullifier:
            raw = f"{self.voter_did}:{self.proposal_id}:{uuid.uuid4().hex[:8]}"
            self.nullifier = hashlib.sha256(raw.encode()).hexdigest()[:16]

    @property
    def cost(self) -> int:
        """Quadratic cost: V²"""
        return self.vote_credits ** 2

    @property
    def effective_vote(self) -> float:
        """Effective vote weight = sqrt(credits) * direction"""
        import math
        return math.sqrt(self.vote_credits) * self.direction


@dataclass
class GovernanceProposal:
    """A proposal for protocol parameter change."""
    proposal_id: str
    proposer_did: str
    title: str
    description: str
    parameter_changes: dict = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    votes: list[QuadraticVote] = field(default_factory=list)
    status: str = "open"        # open, passed, rejected, executed

    def tally(self) -> dict:
        total_for = sum(v.effective_vote for v in self.votes if v.direction > 0)
        total_against = sum(abs(v.effective_vote) for v in self.votes if v.direction < 0)
        unique_voters = len(set(v.voter_did for v in self.votes))
        total_cost = sum(v.cost for v in self.votes)

        result = {
            "total_for": round(total_for, 3),
            "total_against": round(total_against, 3),
            "net": round(total_for - total_against, 3),
            "unique_voters": unique_voters,
            "total_credits_spent": total_cost,
            "passed": total_for > total_against,
        }
        self.status = "passed" if result["passed"] else "rejected"
        return result


# ── Layer 5: PoHP (Proof of Human Presence) ───────────────────────────────

@dataclass
class PoHPToken:
    """
    Layer 5 — Proof of Human Presence token.
    Simulates TEE-based bio-signature verification.
    """
    human_did: str
    agent_did: str
    entropy_score: float = 0.0     # 0.0-1.0 (simulated bio-entropy)
    bio_metrics: dict = field(default_factory=dict)  # rPPG, keystroke dynamics
    enclave_signature: str = ""     # Simulated TEE signature
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    token_id: str = ""

    def __post_init__(self):
        if not self.token_id:
            self.token_id = f"pohp-{uuid.uuid4().hex[:12]}"
        if not self.enclave_signature:
            raw = f"{self.human_did}:{self.agent_did}:{self.entropy_score}"
            self.enclave_signature = hashlib.sha256(raw.encode()).hexdigest()[:24]
        if not self.bio_metrics:
            self.bio_metrics = {
                "rppg_variance": round(hash(f"{self.token_id}:rppg") % 100 / 100, 4),
                "keystroke_entropy": round(hash(f"{self.token_id}:keys") % 100 / 100, 4),
                "blink_pattern": round(hash(f"{self.token_id}:blink") % 100 / 100, 4),
            }
            self.entropy_score = round(
                sum(self.bio_metrics.values()) / len(self.bio_metrics), 4
            )

    def is_valid(self) -> bool:
        """PoHP is valid if entropy exceeds threshold (not a bot)."""
        return self.entropy_score >= 0.3 and bool(self.enclave_signature)

    def to_dict(self) -> dict:
        return asdict(self)
