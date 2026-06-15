"""
Governor Agent — Layer 4 (Socio-Political)
==========================================
제곱 투표(Quadratic Voting) + MACI 시뮬레이션.
에이전트 파라미터 변경안에 대한 거버넌스 관리.
PoHP 바인딩으로 시빌 투표 공격 방어.
"""

import math
import hashlib
from datetime import datetime, timezone

from a2a.agent_base import A2AAgent
from a2a.protocol import (
    A2AMessage, MessageType,
    QuadraticVote, GovernanceProposal, PoHPToken,
)
from a2a.event_bus import A2AEventBus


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
        self._used_nullifiers: set[str] = set()  # MACI: prevent double-vote
        self._pohp_bound_voters: dict[str, str] = {}  # agent_did → human_did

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

        # MACI: Check nullifier (prevent double-vote)
        nullifier = hashlib.sha256(
            f"{voter_did}:{proposal_id}".encode()
        ).hexdigest()[:16]
        if nullifier in self._used_nullifiers:
            self.report_malicious(voter_did, "Double-vote attempt detected")
            return
        self._used_nullifiers.add(nullifier)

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
        """Bind an agent's DID to a human's PoHP token."""
        p = msg.payload
        if p.get("action") == "bind":
            agent_did = p.get("agent_did", "")
            human_did = p.get("human_did", "")
            if agent_did and human_did:
                self._pohp_bound_voters[agent_did] = human_did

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
            "used_nullifiers": len(self._used_nullifiers),
        }

    async def run(self):
        self.announce()
        while True:
            await asyncio.sleep(120)


import asyncio
