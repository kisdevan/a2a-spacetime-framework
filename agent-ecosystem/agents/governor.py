"""
Governor Agent — Layer 4 (Socio-Political)
==========================================
제곱 투표(Quadratic Voting) + MACI 시뮬레이션.
에이전트 파라미터 변경안에 대한 거버넌스 관리.
PoHP 바인딩으로 시빌 투표 공격 방어.
"""

import hashlib

from a2a.agent_base import A2AAgent
from a2a.protocol import (
    A2AMessage, MessageType,
    QuadraticVote, GovernanceProposal,
    SemaphoreLIMT,
)
from a2a.event_bus import A2AEventBus


# ── MACI v3.0 Hash-Chain Tracker (P1-7) ─────────────────────────────────────

class MACIv3Tracker:
    """
    Layer 4 — MACI v3.0 (Minimal Anti-Collusion Infrastructure, 2025-11)
    hash-chain vote tracking.

    Each vote appends a block to a SHA-256 chain:
        block_n = H(block_{n-1} || nullifier || vote_payload || coordinator)

    This makes coordinator corruption tamper-evident:
      - Re-ordering votes breaks the chain
      - Dropping votes breaks the chain (unless coordinator rebuilds
        the entire chain, which detect_drop_attack catches via receipts)
      - Modifying any block breaks the chain

    Note: Real MACI v3.0 uses zk-SNARKs + coordinator encryption. This
    simulation implements the hash-chain audit trail and double-vote
    nullifier protection. Full zk-MACI is v2.2+ scope.

    Reference: ETH Research "MACI v3 specification" (2025-11-12).
    """

    CHAIN_GENESIS = b"\x00" * 32  # Genesis block hash (fixed start)

    def __init__(self, coordinator_pubkey: str = "coordinator-default"):
        self.coordinator = coordinator_pubkey
        self.vote_chain: list[bytes] = []          # block hashes
        self.vote_payloads: list[bytes] = []       # raw vote data (for verify)
        self.vote_nullifiers: list[str] = []        # nullifier per block
        self.nullifier_set: set[str] = set()        # fast double-vote check
        self.nullifier_index: dict[str, int] = {}   # nullifier -> chain index
        self.receipts: list[dict] = []               # published voter receipts

    def _hash_block(
        self, prev: bytes, nullifier: str, vote_payload: bytes
    ) -> bytes:
        """SHA-256(prev_hash || nullifier || vote_payload || coordinator)."""
        h = hashlib.sha256()
        h.update(prev)
        h.update(nullifier.encode("utf-8"))
        h.update(vote_payload)
        h.update(self.coordinator.encode("utf-8"))
        return h.digest()

    def submit_vote(
        self,
        voter_pubkey: str,
        proposal_id: str,
        direction: int,
        credits: int,
        nonce: int = 0,
    ) -> dict:
        """Append a vote to the chain. Returns voter receipt.

        Raises ValueError on double-vote (nullifier collision).
        """
        nullifier = hashlib.sha256(
            f"{voter_pubkey}:{proposal_id}:{nonce}".encode("utf-8")
        ).hexdigest()[:32]

        if nullifier in self.nullifier_set:
            raise ValueError(
                f"Double-vote detected: nullifier {nullifier[:8]}..."
            )

        vote_payload = (
            f"{proposal_id}|{direction}|{credits}".encode("utf-8")
        )
        prev = self.vote_chain[-1] if self.vote_chain else self.CHAIN_GENESIS
        current = self._hash_block(prev, nullifier, vote_payload)

        self.vote_chain.append(current)
        self.vote_payloads.append(vote_payload)
        self.vote_nullifiers.append(nullifier)
        self.nullifier_set.add(nullifier)
        idx = len(self.vote_chain) - 1
        self.nullifier_index[nullifier] = idx

        receipt = {
            "chain_index": idx,
            "nullifier": nullifier,
            "block_hash": current.hex()[:16],
            "prev_hash": prev.hex()[:16],
            "coordinator": self.coordinator,
        }
        self.receipts.append(receipt)
        return receipt

    def verify_chain(self) -> dict:
        """Verify every block of the chain re-derives correctly.

        Returns:
            {valid, tampered_index, chain_length, chain_head}
        """
        for i in range(len(self.vote_chain)):
            prev = self.vote_chain[i - 1] if i > 0 else self.CHAIN_GENESIS
            expected = self._hash_block(
                prev, self.vote_nullifiers[i], self.vote_payloads[i]
            )
            if expected != self.vote_chain[i]:
                return {
                    "valid": False,
                    "tampered_index": i,
                    "chain_length": len(self.vote_chain),
                    "chain_head": self.vote_chain[-1].hex()[:16] if self.vote_chain else None,
                }
        return {
            "valid": True,
            "tampered_index": None,
            "chain_length": len(self.vote_chain),
            "chain_head": self.vote_chain[-1].hex()[:16] if self.vote_chain else None,
        }

    def detect_drop_attack(self, voter_receipts: list[dict]) -> dict:
        """Detect if coordinator silently dropped votes.

        Each voter keeps their receipt with chain_index. If the published
        chain is shorter than max(receipts)+1, votes were dropped.
        """
        if not voter_receipts:
            return {
                "dropped": False,
                "expected_len": 0,
                "actual_len": len(self.vote_chain),
                "dropped_count": 0,
            }
        expected_len = max(r["chain_index"] for r in voter_receipts) + 1
        actual_len = len(self.vote_chain)
        return {
            "dropped": actual_len < expected_len,
            "expected_len": expected_len,
            "actual_len": actual_len,
            "dropped_count": max(0, expected_len - actual_len),
        }


class GovernorAgent(A2AAgent):

    def __init__(self, bus: A2AEventBus):
        super().__init__(
            name="Governor",
            description="Manages quadratic voting governance with MACI anti-collusion and PoHP binding",
            capabilities=["quadratic-voting", "maci-simulation", "proposal-management", "pohp-binding"],
            layer_tags=["L4"],
            bus=bus,
        )
        self.proposals: list[GovernanceProposal] = []
        # v2.1.0 P1-7: MACI v3.0 hash-chain tracker (replaces simple nullifier set)
        self.maci = MACIv3Tracker(coordinator_pubkey=self.did)
        self._pohp_bound_voters: dict[str, str] = {}  # agent_did → human_did

        # v2.1.0 P1-6: Semaphore v4 LIMT for anonymous membership proofs
        self.semaphore = SemaphoreLIMT(default_group="pohp-bound-voters")

        self.on(MessageType.PROPOSAL, self._on_proposal)
        self.on(MessageType.VOTE, self._on_vote)
        self.on(MessageType.POHP, self._on_pohp)

    def _on_proposal(self, msg: A2AMessage):
        p = msg.payload
        if p.get("action") == "create":
            proposal = GovernanceProposal(
                proposal_id=f"prop-{hashlib.sha256(p.get('title','').encode()).hexdigest()[:8]}",
                proposer_did=msg.sender_did,
                title=p.get("title", "Untitled"),
                description=p.get("description", ""),
                parameter_changes=p.get("parameter_changes", {}),
            )
            self.proposals.append(proposal)
            self.broadcast(MessageType.PROPOSAL, {
                "action": "created",
                "proposal_id": proposal.proposal_id,
                "title": proposal.title,
            })

    def _on_vote(self, msg: A2AMessage):
        p = msg.payload
        if p.get("action") != "cast":
            return

        voter_did = msg.sender_did
        proposal_id = p.get("proposal_id", "")
        credits = p.get("credits", 1)
        direction = p.get("direction", 1)

        # MACI v3.0: Submit to hash-chain tracker (P1-7)
        try:
            receipt = self.maci.submit_vote(
                voter_pubkey=voter_did,
                proposal_id=proposal_id,
                direction=direction,
                credits=credits,
            )
            nullifier = receipt["nullifier"]
        except ValueError as e:
            self.report_malicious(voter_did, f"MACI double-vote: {e}")
            return

        # Check PoHP binding (Layer 5 → Layer 4 defense)
        pohp_bound = voter_did in self._pohp_bound_voters

        vote = QuadraticVote(
            voter_did=voter_did,
            proposal_id=proposal_id,
            vote_credits=credits,
            direction=direction,
            pohp_bound=pohp_bound,
            nullifier=nullifier,
        )

        # Add vote to proposal
        for prop in self.proposals:
            if prop.proposal_id == proposal_id:
                prop.votes.append(vote)
                break

        # Broadcast vote receipt (content hidden — MACI simulation)
        self.broadcast(MessageType.VOTE, {
            "action": "receipt",
            "proposal_id": proposal_id,
            "cost": vote.cost,
            "pohp_bound": pohp_bound,
            "voter_trust": round(self.bus.trust.get_global_trust(voter_did), 3),
        })

    def _on_pohp(self, msg: A2AMessage):
        """Bind an agent's DID to a human's PoHP token (P1-6: also registers in Semaphore)."""
        p = msg.payload
        if p.get("action") == "bind":
            agent_did = p.get("agent_did", "")
            human_did = p.get("human_did", "")
            if agent_did and human_did:
                self._pohp_bound_voters[agent_did] = human_did
                # v2.1.0 P1-6: auto-register PoHP-bound agents in Semaphore group
                # The "identity secret" is derived from the PoHP token + agent DID.
                # In production, this would be a separate key managed by the agent.
                identity_secret = f"{human_did}:{agent_did}"
                try:
                    self.semaphore.register_member(identity_secret)
                except Exception:
                    pass  # Already registered

    def cast_anonymous_vote(
        self,
        identity_privkey: str,
        proposal_id: str,
        direction: int,
        credits: int,
    ) -> dict:
        """Cast a vote using a Semaphore anonymous membership proof (P1-6).

        The voter's identity is NOT recorded with the vote. Instead, a
        Semaphore proof demonstrates PoHP-bound group membership. The
        nullifier prevents double-voting while preserving anonymity.

        In v2.1.0 simulation mode, the proof is SHA-256-based. Production
        zk-SNARKs deferred to v2.2.

        Returns {"accepted": bool, "nullifier": str} on success,
                {"accepted": False, "error": str} on failure.
        """
        signal = f"vote:{proposal_id}"
        try:
            proof = self.semaphore.prove_membership(identity_privkey, signal)
        except ValueError as e:
            return {"accepted": False, "error": str(e)}
        # The vote is recorded with a placeholder DID derived from nullifier
        anon_did = f"did:a2a:anon:{proof['nullifier'][:16]}"
        try:
            receipt = self.maci.submit_vote(
                voter_pubkey=anon_did,  # MACI tracks anon DIDs too
                proposal_id=proposal_id,
                direction=direction,
                credits=credits,
            )
        except ValueError as e:
            return {"accepted": False, "error": f"MACI: {e}"}
        return {
            "accepted": True,
            "nullifier": proof["nullifier"],
            "anon_did": anon_did,
            "maci_chain_index": receipt["chain_index"],
        }

    def verify_anonymous_vote(self, proof_bundle: dict) -> bool:
        """Verify a Semaphore anonymous membership proof (P1-6)."""
        return self.semaphore.verify_membership(proof_bundle)

    def tally_proposal(self, proposal_id: str) -> dict:
        """Tally votes using CO-QF (v2.0.0) with trust matrix as connections."""
        for prop in self.proposals:
            if prop.proposal_id == proposal_id:
                # v2.0.0 P0-3: Build connection matrix from EigenTrust
                conn_matrix = self._build_connection_matrix()
                result = prop.tally_coqf(conn_matrix)
                # Broadcast result
                self.broadcast(MessageType.TALLY, {
                    "proposal_id": proposal_id,
                    "result": result,
                    "pohp_bound_voters": sum(1 for v in prop.votes if v.pohp_bound),
                })
                return result
        return {"error": "Proposal not found"}

    def _build_connection_matrix(self) -> dict:
        """
        Build pairwise connection matrix from L3 EigenTrust scores.

        Each pair (a, b) gets connection strength in [0, 1] derived from
        mutual trust: C[a,b] = (trust[a→b] + trust[b→a]) / 2
        """
        trust = self.bus.trust
        agents = trust.agents
        matrix = {}
        for i, a in enumerate(agents):
            for b in agents[i + 1:]:
                t_ab = trust.get_trust(a, b)
                t_ba = trust.get_trust(b, a)
                c = (t_ab + t_ba) / 2.0
                matrix[(a, b)] = c
                matrix[(b, a)] = c
        return matrix

    def tally_legacy_qv(self, proposal_id: str) -> dict:
        """Legacy v1.0.0 standard QV tally (for comparison)."""
        for prop in self.proposals:
            if prop.proposal_id == proposal_id:
                return prop.tally()
        return {"error": "Proposal not found"}

    def get_stats(self) -> dict:
        return {
            "total_proposals": len(self.proposals),
            "open_proposals": sum(1 for p in self.proposals if p.status == "open"),
            "pohp_bound_voters": len(self._pohp_bound_voters),
            "used_nullifiers": len(self.maci.nullifier_set),
            "maci_chain_length": len(self.maci.vote_chain),
            "maci_chain_valid": self.maci.verify_chain()["valid"],
        }

    def verify_maci_chain(self) -> dict:
        """Audit the MACI v3.0 hash-chain (P1-7).

        Returns the result of MACIv3Tracker.verify_chain(). External
        observers can call this to verify coordinator integrity.
        """
        return self.maci.verify_chain()

    def detect_dropped_votes(self, voter_receipts: list[dict]) -> dict:
        """Check if coordinator dropped votes (P1-7)."""
        return self.maci.detect_drop_attack(voter_receipts)

    def tally_proposal_topic_weighted(self, proposal_id: str, topic: str) -> dict:
        """Tally proposal with topic-reputation weighting (P1-5 integration).

        Each vote's effective weight is multiplied by the voter's reputation
        in `topic`. This prevents an agent famous in "tech" from dominating
        "finance" governance (Plurality topic-gating principle).
        """
        for prop in self.proposals:
            if prop.proposal_id != proposal_id:
                continue
            conn_matrix = self._build_connection_matrix()
            base = prop.tally_coqf(conn_matrix)
            # Apply topic-reputation weighting as a multiplier
            trustflow = self.bus.trustflow
            weighted_for = 0.0
            weighted_against = 0.0
            for v in prop.votes:
                rep = trustflow.get_reputation(v.voter_did, topic)
                # rep in [0, 1]; center at 0.5 so neutral rep = no change
                mult = rep / 0.5  # 1.0 at neutral, 2.0 at perfect rep
                if v.direction > 0:
                    weighted_for += v.vote_credits * mult
                else:
                    weighted_against += v.vote_credits * mult
            base["topic"] = topic
            base["topic_weighted_for"] = round(weighted_for, 3)
            base["topic_weighted_against"] = round(weighted_against, 3)
            base["topic_weighted_net"] = round(weighted_for - weighted_against, 3)
            return base
        return {"error": "Proposal not found"}

    async def run(self):
        self.announce()
        while True:
            await asyncio.sleep(120)


import asyncio
