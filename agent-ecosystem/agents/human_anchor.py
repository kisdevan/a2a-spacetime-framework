"""
Human Anchor Agent — Layer 5 (仁)
==================================
인간 엔트로피 공급원(PoHP) 시뮬레이션.
Shannon 엔트로피 주입으로 AI 붕괴 방지.
"""

import time
import hashlib
import random
from datetime import datetime, timezone

from a2a.agent_base import A2AAgent
from a2a.protocol import A2AMessage, MessageType, PoHPToken, generate_did
from a2a.event_bus import A2AEventBus


class HumanAnchorAgent(A2AAgent):

    def __init__(self, bus: A2AEventBus, human_did: str = ""):
        super().__init__(
            name="HumanAnchor",
            description="Simulates human entropy injection via PoHP tokens — the source of 仁 (Ren)",
            capabilities=["pohp-generation", "entropy-injection", "bio-metrics-simulation"],
            layer_tags=["L5"],
            bus=bus,
        )
        self.human_did = human_did or generate_did(method="human", seed="anchor-human")
        self._entropy_history: list[dict] = []
        self._bound_agents: dict[str, str] = {}  # agent_did → human_did

        self.on(MessageType.EVENT, self._on_event)
        self.on(MessageType.REQUEST, self._on_request)

    def _on_event(self, msg: A2AMessage):
        p = msg.payload
        if p.get("event") == "threshold_exceeded":
            # Threshold exceeded → inject human entropy
            self._inject_entropy()
        elif p.get("event") == "human_entropy_needed":
            # Another agent requests entropy
            self._inject_entropy(target_did=msg.sender_did)

    def _on_request(self, msg: A2AMessage):
        if msg.payload.get("action") == "request_pohp":
            token = self._generate_pohp(msg.sender_did)
            self.send(MessageType.POHP, {
                "action": "pohp_token",
                **token.to_dict(),
            }, recipient=msg.sender_did)

            # Also notify Governor to bind this agent to human
            self.broadcast(MessageType.POHP, {
                "action": "bind",
                "agent_did": msg.sender_did,
                "human_did": self.human_did,
            })

    def _generate_pohp(self, agent_did: str) -> PoHPToken:
        """Generate a PoHP token with simulated bio-metrics."""
        token = PoHPToken(
            human_did=self.human_did,
            agent_did=agent_did,
        )
        self._entropy_history.append({
            "token_id": token.token_id,
            "entropy": token.entropy_score,
            "agent": agent_did,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        return token

    def _inject_entropy(self, target_did: str = ""):
        """
        Layer 5 core: Inject human entropy into the ecosystem.
        Simulates the '仁' co-evolution cycle from the framework.
        """
        # Generate bio-metric entropy (simulated Shannon entropy)
        entropy_sources = {
            "rppg": round(random.uniform(0.3, 0.95), 4),      # facial blood flow
            "keystroke": round(random.uniform(0.4, 0.9), 4),   # typing dynamics
            "blink": round(random.uniform(0.3, 0.85), 4),      # blink pattern
        }
        combined_entropy = round(sum(entropy_sources.values()) / 3, 4)

        # Generate PoHP token
        token = PoHPToken(
            human_did=self.human_did,
            agent_did=target_did or self.did,
            entropy_score=combined_entropy,
            bio_metrics=entropy_sources,
        )

        # Broadcast entropy injection
        self.broadcast(MessageType.ENTROPY, {
            "action": "human_entropy_injection",
            "entropy_score": combined_entropy,
            "sources": entropy_sources,
            "pohp_token_id": token.token_id,
            "pohp_valid": token.is_valid(),
        })

        # Also send PoHP token for knowledge validation
        self.broadcast(MessageType.POHP, {
            "action": "pohp_token",
            **token.to_dict(),
        })

        self._entropy_history.append({
            "token_id": token.token_id,
            "entropy": combined_entropy,
            "valid": token.is_valid(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

        return token

    def get_stats(self) -> dict:
        return {
            "human_did": self.human_did,
            "total_injections": len(self._entropy_history),
            "bound_agents": len(self._bound_agents),
            "avg_entropy": round(
                sum(e.get("entropy", 0) for e in self._entropy_history) / max(1, len(self._entropy_history)), 4
            ),
        }

    async def run(self):
        self.announce()
        # Initial entropy injection
        self._inject_entropy()
        while True:
            await asyncio.sleep(300)  # Periodic entropy injection every 5 min


import asyncio
