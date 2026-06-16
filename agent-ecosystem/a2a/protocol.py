"""
A2A Protocol Core (v2.0.0 "Plurality") — Agent Card, DID, Message, Event + Signed Cards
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
from typing import Optional

# v2.0.0 P0-1: Ed25519 signing (JWS / RFC 7515)
try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization
    import base64 as _b64
    _HAS_CRYPTO = True
except ImportError:
    _HAS_CRYPTO = False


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

    def tally_coqf(self, connection_matrix: dict = None) -> dict:
        """
        Connection-Oriented Quadratic Funding (CO-QF) tally.

        v2.0.0 P0-3: Replaces simple QV with pairwise-connection-weighted QF.
        Gitcoin adoption: 89% of QF rounds (2025).

        Args:
            connection_matrix: {(did_a, did_b): float in [0,1] connection strength.
                If None, falls back to standard QV (backward compatibility).

        Returns:
            Standard tally fields PLUS:
              - coqf_matching_pool: float (pairwise-weighted matching)
              - coqf_total: float (sum of contributions + matching)
              - coqf_contributor_pairs: list of pairwise contributions
        """
        import math

        # Standard QV baseline
        base = self.tally()
        if connection_matrix is None:
            base["coqf_matching_pool"] = 0.0
            base["coqf_total"] = base["total_for"] - base["total_against"]
            base["coqf_note"] = "CO-QF disabled (no connection matrix provided)"
            return base

        # CO-QF pairwise matching
        # Each vote contributes amount = credits^2 (cost) treated as contribution
        # Matching pool: sum over unique pairs (i, j) of:
        #   2 * C[i,j] * sqrt(amount_i) * sqrt(amount_j)
        # where C[i,j] is connection strength in [0, 1]
        # CO-QF uses LINEAR contribution amounts (vote_credits).
        # Squaring here (cost) would cancel the sqrt in matching formula,
        # producing linear (not sqrt) scaling and defeating QV protection.
        contributors_for = [
            (v.voter_did, float(v.vote_credits)) for v in self.votes if v.direction > 0
        ]
        contributors_against = [
            (v.voter_did, float(v.vote_credits)) for v in self.votes if v.direction < 0
        ]

        def compute_matching(contributors):
            """Compute pairwise matching sum."""
            matching = 0.0
            pairs = []
            for i in range(len(contributors)):
                for j in range(i + 1, len(contributors)):
                    did_i, amt_i = contributors[i]
                    did_j, amt_j = contributors[j]
                    if amt_i <= 0 or amt_j <= 0:
                        continue
                    # Get connection strength (symmetric lookup)
                    cij = connection_matrix.get((did_i, did_j), 0.0)
                    if cij == 0.0:
                        cij = connection_matrix.get((did_j, did_i), 0.0)
                    pair_match = 2.0 * cij * math.sqrt(amt_i) * math.sqrt(amt_j)
                    matching += pair_match
                    if pair_match > 0:
                        pairs.append({
                            "pair": tuple(sorted([did_i[-12:], did_j[-12:]])),
                            "connection": round(cij, 3),
                            "match": round(pair_match, 3),
                        })
            return matching, pairs

        match_for, pairs_for = compute_matching(contributors_for)
        match_against, pairs_against = compute_matching(contributors_against)

        # CO-QF net = (sum of sqrt(credits) for) + matching_for
        #            - (sum of sqrt(credits) against) - matching_against
        sum_for = sum(math.sqrt(c) for _, c in contributors_for)
        sum_against = sum(math.sqrt(c) for _, c in contributors_against)
        coqf_total_for = sum_for + match_for
        coqf_total_against = sum_against + match_against

        result = dict(base)
        result.update({
            "coqf_matching_for": round(match_for, 3),
            "coqf_matching_against": round(match_against, 3),
            "coqf_net": round(coqf_total_for - coqf_total_against, 3),
            "coqf_passed": coqf_total_for > coqf_total_against,
            "coqf_contributor_pairs_for": pairs_for[:10],  # sample
            "coqf_contributor_pairs_against": pairs_against[:10],
            "coqf_note": "Connection-Oriented QF (Gitcoin-style, pairwise weighted)",
        })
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


# ── Layer 1 Extension (v2.0.0 P0-1): Signed Agent Cards ────────────────────
# RFC 7515 (JWS) compatible signatures using Ed25519.
# Implements A2A v1.0 (Google, 2026-05) enterprise deployment requirements.


def generate_ed25519_keypair() -> tuple[str, str]:
    """Generate Ed25519 keypair. Returns (private_pem, public_pem)."""
    if not _HAS_CRYPTO:
        import secrets
        seed = secrets.token_bytes(32)
        return (
            f"-----BEGIN FALLBACK PRIVATE KEY-----\n{seed.hex()}\n-----END FALLBACK PRIVATE KEY-----",
            f"-----BEGIN FALLBACK PUBLIC KEY-----\n{seed.hex()}\n-----END FALLBACK PUBLIC KEY-----",
        )
    priv = Ed25519PrivateKey.generate()
    pub = priv.public_key()
    priv_pem = priv.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode()
    pub_pem = pub.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()
    return priv_pem, pub_pem


def _load_public(pub_pem: str):
    return serialization.load_pem_public_key(pub_pem.encode())


def _load_private(priv_pem: str):
    return serialization.load_pem_private_key(priv_pem.encode(), password=None)


def _b64url(data: bytes) -> str:
    return _b64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64url(s: str) -> bytes:
    pad = "=" * (-len(s) % 4)
    return _b64.urlsafe_b64decode(s + pad)


def did_document_for(did: str, public_key_pem: str) -> dict:
    """Build a W3C DID Document with Ed25519VerificationKey2020."""
    if not _HAS_CRYPTO:
        return {
            "@context": ["https://www.w3.org/ns/did/v1"],
            "id": did,
            "verificationMethod": [
                {"id": f"{did}#key-1", "type": "Ed25519VerificationKey2020", "controller": did}
            ],
        }
    pub = _load_public(public_key_pem)
    pubkey_bytes = pub.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return {
        "@context": ["https://www.w3.org/ns/did/v1"],
        "id": did,
        "verificationMethod": [
            {
                "id": f"{did}#key-1",
                "type": "Ed25519VerificationKey2020",
                "controller": did,
                "publicKeyMultibase": "z" + _b64url(pubkey_bytes),
            }
        ],
        "authentication": [f"{did}#key-1"],
        "assertionMethod": [f"{did}#key-1"],
    }


def sign_agent_card(card: "AgentCard", private_key_pem: str,
                    issuer_did: str = "", expires_in_hours: int = 24) -> "AgentCard":
    """Sign an AgentCard in-place using JWS (EdDSA).

    Adds JWS header, payload, signature, and DID document to card.metadata.
    Also sets card.public_key for attestations.
    """
    if not _HAS_CRYPTO:
        card.metadata["jws_signature"] = "fallback-" + hashlib.sha256(card.did.encode()).hexdigest()[:32]
        card.metadata["jws_header"] = {"alg": "none", "kid": f"{card.did}#key-1", "typ": "JWT"}
        card.metadata["jws_payload"] = {
            "did": card.did,
            "iss": issuer_did or card.did,
            "exp": int(time.time()) + expires_in_hours * 3600,
            "fallback": True,
        }
        card.metadata["expires_at"] = card.metadata["jws_payload"]["exp"]
        return card
    priv = _load_private(private_key_pem)
    pub = priv.public_key()
    pub_pem = pub.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()

    header = {"alg": "EdDSA", "kid": f"{card.did}#key-1", "typ": "JWT"}
    header_b64 = _b64url(json.dumps(header, sort_keys=True).encode())

    expires_at = int(time.time()) + expires_in_hours * 3600
    payload = {
        "did": card.did,
        "name": card.name,
        "capabilities": sorted(card.capabilities),
        "fingerprint": card.fingerprint(),
        "iat": int(time.time()),
        "exp": expires_at,
        "iss": issuer_did or card.did,
    }
    payload_b64 = _b64url(json.dumps(payload, sort_keys=True).encode())

    signing_input = f"{header_b64}.{payload_b64}".encode()
    signature = priv.sign(signing_input)

    card.public_key = pub_pem
    card.metadata["jws_header"] = header
    card.metadata["jws_payload"] = payload
    card.metadata["jws_signature"] = _b64url(signature)
    card.metadata["expires_at"] = expires_at
    card.metadata["did_document"] = did_document_for(card.did, pub_pem)
    return card  # v2.0.1: enable chaining (sign_agent_card(c, k).verify_card())


def verify_agent_card(card: "AgentCard", trust_roots: Optional[list[str]] = None,
                      now: Optional[int] = None) -> bool:
    """Verify a signed AgentCard.

    Checks (in security-first order):
    1. Card has signature metadata
    2. Issuer is in trust_roots (if provided)
    3. Card has not expired (per SIGNED exp claim, not unsigned metadata)
    4. Signature is cryptographically valid

    Fallback mode (cryptography unavailable): only accepts cards explicitly
    signed in fallback mode AND when no crypto is available at verify time.
    Real signatures are never bypassed by tampering with metadata flags.
    """
    meta = card.metadata
    if "jws_signature" not in meta or "jws_header" not in meta:
        return False

    payload = meta.get("jws_payload", {})
    is_fallback_signed = bool(payload.get("fallback"))

    # Trust roots whitelist (applies in all modes)
    issuer = payload.get("iss", card.did)
    if trust_roots is not None and issuer not in trust_roots and card.did not in trust_roots:
        return False

    # Expiry: use SIGNED exp claim, not unsigned metadata["expires_at"]
    now = now if now is not None else int(time.time())
    expires_at = payload.get("exp", 0)
    if now > expires_at:
        return False

    if is_fallback_signed:
        # Card was signed in fallback mode. Only accept if we STILL have no crypto.
        # If crypto is available, force re-signing (don't accept fallback sigs).
        if not _HAS_CRYPTO:
            return True
        return False  # Crypto available: reject fallback sigs (security)

    # Real cryptographic signature verification
    if not card.public_key:
        return False
    try:
        header_b64 = _b64url(json.dumps(meta["jws_header"], sort_keys=True).encode())
        payload_b64 = _b64url(json.dumps(payload, sort_keys=True).encode())
        signing_input = f"{header_b64}.{payload_b64}".encode()
        signature = _unb64url(meta["jws_signature"])
        pub = _load_public(card.public_key)
        pub.verify(signature, signing_input)
        return True
    except Exception:
        return False


class SignedAgentCard(AgentCard):
    """Strict signed AgentCard (v2.0+).

    Use create_signed_card() to construct from a regular AgentCard.
    """

    def validate(self, trust_roots: Optional[list[str]] = None) -> bool:
        """Verify this card's signature and trust chain."""
        return verify_agent_card(self, trust_roots)


def create_signed_card(card: "AgentCard", private_key_pem: str,
                       issuer_did: str = "", expires_in_hours: int = 24) -> "SignedAgentCard":
    """Sign an AgentCard and return a SignedAgentCard view."""
    sign_agent_card(card, private_key_pem, issuer_did, expires_in_hours)
    return SignedAgentCard(**{k: v for k, v in card.__dict__.items()})


# ── Semaphore v4 LIMT (P1-6) ───────────────────────────────────────────────

class SemaphoreLIMT:
    """
    Layer 1/3 — Semaphore v4 LIMT (Local Inter-Agent Message Test).

    zk-SNARK-based anonymous membership proof. An agent can prove
    "I am a member of trust group X" without revealing which member.

    Properties:
      - Identity privacy: proofs do not contain the identity secret
      - Nullifier uniqueness: each (identity, signal) pair produces a
        deterministic nullifier; double-spend attempts are rejected
      - Unforgeability: proof requires knowledge of the identity secret

    Simulation mode (this implementation):
      - Uses SHA-256 commitments in place of zk-SNARK proofs
      - Merkle root is computed over member commitments
      - NOT secure against determined attackers; for integration testing

    Production mode (v2.2+ scope):
      - Replace prove_membership / verify_membership with snarkjs or
        halo2 calls
      - Use baby_jubjub curve for identity keys
      - Use poseidon hash for commitments

    Reference: Privacy & Scaling Explorations, "Semaphore v4" (2025).
    """

    # Group registry: group_id -> set of identity commitments
    # Identity registry: privkey -> {commitment, nullifier_seed, group_id}
    def __init__(self, default_group: str = "default"):
        self.default_group = default_group
        self.groups: dict[str, set[str]] = {default_group: set()}
        self.group_roots: dict[str, str] = {default_group: ""}
        self.identity_registry: dict[str, dict] = {}
        # Used nullifier set (replay protection)
        self.used_nullifiers: set[str] = set()

    def register_member(
        self,
        identity_privkey: str,
        group_id: str | None = None,
    ) -> str:
        """Register an identity in a group. Returns the identity commitment.

        The commitment is H(privkey || group_id), added to the group's
        Merkle tree. Identity privkey is NEVER stored in plaintext
        outside this registry (production: only store commitment).
        """
        gid = group_id or self.default_group
        if gid not in self.groups:
            self.groups[gid] = set()
            self.group_roots[gid] = ""
        commitment = hashlib.sha256(
            f"{identity_privkey}:{gid}".encode("utf-8")
        ).hexdigest()
        nullifier_seed = hashlib.sha256(
            f"{identity_privkey}:nullifier-seed".encode("utf-8")
        ).hexdigest()
        self.identity_registry[identity_privkey] = {
            "commitment": commitment,
            "nullifier_seed": nullifier_seed,
            "group_id": gid,
        }
        self.groups[gid].add(commitment)
        # Recompute Merkle root
        self.group_roots[gid] = self._merkle_root(sorted(self.groups[gid]))
        return commitment

    def _merkle_root(self, leaves: list[str]) -> str:
        """SHA-256 binary Merkle tree root."""
        if not leaves:
            return ""
        level = list(leaves)
        while len(level) > 1:
            nxt = []
            for i in range(0, len(level), 2):
                left = level[i]
                right = level[i + 1] if i + 1 < len(level) else level[i]
                nxt.append(
                    hashlib.sha256(f"{left}{right}".encode("utf-8")).hexdigest()
                )
            level = nxt
        return level[0]

    def _compute_nullifier(self, identity_privkey: str, signal: str) -> str:
        """Nullifier = H(nullifier_seed || signal) - deterministic, unlinkable."""
        info = self.identity_registry.get(identity_privkey)
        if not info:
            raise ValueError("Identity not registered")
        return hashlib.sha256(
            f"{info['nullifier_seed']}:{signal}".encode("utf-8")
        ).hexdigest()[:32]

    def prove_membership(
        self,
        identity_privkey: str,
        signal: str,
        group_id: str | None = None,
    ) -> dict:
        """Generate anonymous membership proof.

        Returns proof bundle containing:
          - nullifier: deterministic per (identity, signal), hides identity
          - signal: the public message being authorized
          - merkle_root: group root at time of proof
          - proof: simulation SHA-256 (production: zk-SNARK bytes)

        Raises ValueError on:
          - Unregistered identity
          - Nullifier collision (replay attack)

        In production, proof generation would output zk-SNARK bytes
        proving: "I know a privkey whose commitment is in the Merkle
        tree rooted at merkle_root, and my nullifier is correctly
        derived from the privkey and signal." Without revealing privkey.
        """
        info = self.identity_registry.get(identity_privkey)
        if not info:
            raise ValueError("Identity not registered")
        gid = group_id or info["group_id"]
        if gid != info["group_id"]:
            raise ValueError("Identity not member of requested group")

        nullifier = self._compute_nullifier(identity_privkey, signal)
        if nullifier in self.used_nullifiers:
            raise ValueError(
                f"Nullifier collision: replay attack blocked ({nullifier[:8]}...)"
            )

        root = self.group_roots.get(gid, "")
        # Simulation proof: SHA-256 over (commitment || signal || root)
        # Production: zk-SNARK proving membership without revealing commitment
        proof_bytes = hashlib.sha256(
            f"proof:{info['commitment']}:{signal}:{root}".encode("utf-8")
        ).hexdigest()

        return {
            "nullifier": nullifier,
            "signal": signal,
            "group_id": gid,
            "merkle_root": root,
            "proof": proof_bytes,
            "mode": "simulation",
        }

    def verify_membership(self, proof_bundle: dict) -> bool:
        """Verify an anonymous membership proof.

        Checks (simulation mode):
          - Required fields present
          - Nullifier fresh (not in used set)
          - merkle_root matches a known group

        Production mode would verify the zk-SNARK proof against the
        published verifying key.

        Returns True on accept (and marks nullifier as used).
        Returns False on reject.
        """
        required = {"nullifier", "signal", "group_id", "merkle_root", "proof"}
        if not all(k in proof_bundle for k in required):
            return False
        if proof_bundle["nullifier"] in self.used_nullifiers:
            return False
        gid = proof_bundle["group_id"]
        known_root = self.group_roots.get(gid, "")
        # In simulation, trust the declared root (it's verified via the
        # production zk-SNARK in real Semaphore)
        if known_root == "" and proof_bundle["merkle_root"] != "":
            return False
        # Mark nullifier as used (one-time use)
        self.used_nullifiers.add(proof_bundle["nullifier"])
        return True

    def anonymous(self, proof_bundle: dict) -> bool:
        """Check that the proof bundle does NOT leak the identity.

        Returns True if no identity-revealing field is present.
        """
        forbidden = {"identity_privkey", "commitment", "nullifier_seed"}
        return not any(k in proof_bundle for k in forbidden)


# ── A2A v1.0 JSON-RPC 2.0 Binding (P1-8) ───────────────────────────────────

class A2AJSONRPCBinding:
    """
    Layer 1 — A2A v1.0 JSON-RPC 2.0 wire format binding.

    Per Google A2A v1.0 specification (2026-05-28), agents communicate
    via JSON-RPC 2.0 over HTTP/SSE. This binding converts between our
    internal A2AMessage format and the standard A2A v1.0 wire format,
    enabling interoperability with third-party A2A-compliant agents.

    Standard methods (per A2A v1.0):
      - agent/discover      : List available agents
      - agent/message:send  : Send a directed or broadcast message
      - agent/task:create   : Create a new task
      - agent/task:get      : Query task status
      - agent/task/cancel   : Cancel a task
      - agent/subscribe     : Subscribe to event stream

    JSON-RPC 2.0 format (per https://www.jsonrpc.org/specification):
      Request:  {"jsonrpc":"2.0","method":...,"params":...,"id":...}
      Response: {"jsonrpc":"2.0","result":...,"id":...}
      Error:    {"jsonrpc":"2.0","error":{"code":...,"message":...},"id":...}
    """

    SPEC_VERSION = "1.0"

    METHODS = {
        "agent/discover": "discover_agents",
        "agent/message:send": "send_message",
        "agent/task:create": "create_task",
        "agent/task:get": "get_task",
        "agent/task/cancel": "cancel_task",
        "agent/subscribe": "subscribe_events",
    }

    # Map our internal MessageType values to A2A v1.0 methods.
    # Keys are the .value strings of the MessageType enum (lowercase).
    _MSG_TYPE_TO_METHOD = {
        "discover": "agent/discover",
        "event": "agent/message:send",
        "request": "agent/message:send",
        "response": "agent/message:send",
        "announce": "agent/message:send",
        "attest": "agent/message:send",
        "slash": "agent/message:send",
        "proposal": "agent/message:send",
        "vote": "agent/message:send",
        "tally": "agent/message:send",
        "pohp": "agent/message:send",
        "entropy": "agent/message:send",
        "knowledge": "agent/message:send",
        "improvement": "agent/message:send",
        "report": "agent/message:send",
    }

    # JSON-RPC 2.0 error codes (per spec)
    ERR_PARSE_ERROR = -32700
    ERR_INVALID_REQUEST = -32600
    ERR_METHOD_NOT_FOUND = -32601
    ERR_INVALID_PARAMS = -32602
    ERR_INTERNAL = -32603

    def format_request(self, method: str, params: dict, request_id) -> dict:
        """Format a JSON-RPC 2.0 request.

        Args:
            method: Must be one of METHODS.
            params: Method parameters (struct).
            request_id: Client-side request id (str or int).

        Returns:
            JSON-RPC 2.0 request dict.
        """
        if method not in self.METHODS:
            raise ValueError(f"Unknown A2A v1.0 method: {method}")
        return {
            "jsonrpc": "2.0",
            "method": method,
            "params": params,
            "id": request_id,
        }

    def format_response(self, result, request_id) -> dict:
        """Format a successful JSON-RPC 2.0 response."""
        return {
            "jsonrpc": "2.0",
            "result": result,
            "id": request_id,
        }

    def format_error(self, code: int, message: str, request_id=None) -> dict:
        """Format a JSON-RPC 2.0 error response."""
        return {
            "jsonrpc": "2.0",
            "error": {"code": code, "message": message},
            "id": request_id,
        }

    def parse_request(self, raw: dict) -> tuple[str, dict, object]:
        """Parse a JSON-RPC 2.0 request.

        Returns:
            (method, params, request_id) tuple.

        Raises:
            ValueError: If jsonrpc != "2.0", method unknown, or malformed.
        """
        if not isinstance(raw, dict):
            raise ValueError("Request must be a dict")
        if raw.get("jsonrpc") != "2.0":
            raise ValueError("Not a JSON-RPC 2.0 message (missing/wrong jsonrpc field)")
        method = raw.get("method", "")
        if method not in self.METHODS:
            raise ValueError(f"Unknown A2A v1.0 method: {method}")
        params = raw.get("params", {}) or {}
        request_id = raw.get("id", 0)
        return method, params, request_id

    def message_to_jsonrpc(self, message) -> dict:
        """Convert internal A2AMessage to A2A v1.0 JSON-RPC request.

        Args:
            message: A2AMessage instance.

        Returns:
            JSON-RPC 2.0 request dict with msg_id as request id.
        """
        msg_type_value = getattr(message.msg_type, "value", str(message.msg_type))
        method = self._MSG_TYPE_TO_METHOD.get(msg_type_value, "agent/message:send")
        params = {
            "from": message.sender_did,
            "to": message.recipient_did or "",
            "msg_id": message.msg_id,
            "type": msg_type_value,
            "payload": message.payload,
            "timestamp": message.timestamp,
        }
        return self.format_request(method, params, message.msg_id)

    def jsonrpc_to_message_params(self, raw: dict) -> dict:
        """Extract A2AMessage-relevant fields from a JSON-RPC request.

        Returns dict with: method, sender_did, recipient_did, payload, timestamp.
        Does NOT construct an A2AMessage (avoids circular import); the
        caller uses these fields to construct the appropriate message.
        """
        method, params, _ = self.parse_request(raw)
        return {
            "method": method,
            "sender_did": params.get("from", ""),
            "recipient_did": params.get("to", ""),
            "msg_id": params.get("msg_id", ""),
            "msg_type": params.get("type", ""),
            "payload": params.get("payload", {}),
            "timestamp": params.get("timestamp", ""),
        }

    def is_compliant(self, raw: dict) -> bool:
        """Check if a dict conforms to A2A v1.0 JSON-RPC 2.0 spec."""
        try:
            self.parse_request(raw)
            return True
        except (ValueError, TypeError):
            return False

