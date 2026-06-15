"""
A2A Agent Base — 모든 에이전트의 기반 클래스
==============================================
Layer 1 (Mitdasein) 구현체:
- Agent Card 발행 (자기 정의)
- DID 신원
- 피어 증명 (Attestation)
- 메시지 송수신
"""

from __future__ import annotations

import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Callable, Optional

from a2a.protocol import (
    AgentCard, A2AMessage, MessageType,
    SpacetimeAnchor, generate_did,
)
# v2.0.0 P0-1: Signed Agent Cards
from a2a.protocol import (
    generate_ed25519_keypair, sign_agent_card, verify_agent_card,
)
from a2a.event_bus import A2AEventBus

logger = logging.getLogger("a2a.agent")


class A2AAgent(ABC):
    """
    Base class for all A2A agents.
    Each agent is an autonomous Mitdasein — it defines its own
    capabilities via Agent Card and communicates only through
    typed A2A messages on the event bus.
    """

    def __init__(
        self,
        name: str,
        description: str,
        capabilities: list[str],
        layer_tags: list[str],
        bus: A2AEventBus,
        did: Optional[str] = None,
    ):
        self.did = did or generate_did(seed=name)
        self.bus = bus
        self._inbox: list[A2AMessage] = []
        self._running = False
        self._message_handlers: dict[MessageType, Callable] = {}
        self._stats = {"sent": 0, "received": 0, "processed": 0}

        # Layer 1: Create and publish Agent Card
        self.card = AgentCard(
            did=self.did,
            name=name,
            description=description,
            capabilities=capabilities,
            layer_tags=layer_tags,
            metadata={"fingerprint": ""},
        )
        self.card.metadata["fingerprint"] = self.card.fingerprint()

        # v2.0.0 P0-1: Generate Ed25519 keypair and sign Agent Card
        self._private_key, self._public_key = generate_ed25519_keypair()
        sign_agent_card(self.card, self._private_key, issuer_did="", expires_in_hours=24)
        self._card_valid = verify_agent_card(self.card)

        # Register on the bus
        bus.register_agent(self.card)
        bus.subscribe(self.did, self._handle_message)

    def verify_card(self, trust_roots=None) -> bool:
        """Verify this agent's signed card (v2.0.0 P0-1)."""
        return verify_agent_card(self.card, trust_roots)

    def get_did_document(self) -> dict:
        """Return W3C DID Document for this agent."""
        return self.card.metadata.get("did_document", {})

        # Register default message handlers
        self._register_handlers()

    def _register_handlers(self):
        """Override in subclasses to register message type handlers."""
        pass

    def on(self, msg_type: MessageType, handler: Callable):
        """Register a handler for a specific message type."""
        self._message_handlers[msg_type] = handler
        self.bus.subscribe_type(msg_type, self._handle_typed_message)

    def _handle_message(self, message: A2AMessage):
        """Inbound message handler."""
        self._inbox.append(message)
        self._stats["received"] += 1
        handler = self._message_handlers.get(message.msg_type)
        if handler:
            try:
                handler(message)
                self._stats["processed"] += 1
            except Exception as e:
                logger.error(f"Agent {self.card.name} handler error: {e}")

    def _handle_typed_message(self, message: A2AMessage):
        """Handle type-subscribed messages (broadcasts)."""
        if message.sender_did != self.did:  # Don't process own broadcasts
            self._handle_message(message)

    def send(self, msg_type: MessageType, payload: dict, recipient: str = "") -> A2AMessage:
        """Send an A2A message."""
        msg = A2AMessage(
            msg_type=msg_type,
            sender_did=self.did,
            recipient_did=recipient,
            payload=payload,
            trust_weight=self.bus.trust.get_global_trust(self.did),
        )
        self.bus.publish(msg)
        self._stats["sent"] += 1
        return msg

    def broadcast(self, msg_type: MessageType, payload: dict) -> A2AMessage:
        """Broadcast to all agents."""
        return self.send(msg_type, payload, recipient="")

    def attest_peer(self, peer_did: str):
        """Attest to a peer's capabilities (Layer 1 trust building)."""
        self.bus.attest(self.did, peer_did)
        self.send(MessageType.ATTEST, {"target_did": peer_did, "action": "attest"})

    def report_malicious(self, offender_did: str, reason: str):
        """Report malicious behavior (Layer 3 slashing trigger)."""
        self.bus.report_malicious(self.did, offender_did, reason)
        self.send(MessageType.SLASH, {"offender_did": offender_did, "reason": reason})

    def get_trust_score(self) -> float:
        """Get this agent's global trust score."""
        return self.bus.trust.get_global_trust(self.did)

    def get_stats(self) -> dict:
        return {
            "did": self.did,
            "name": self.card.name,
            "capabilities": self.card.capabilities,
            "trust_score": round(self.get_trust_score(), 4),
            "inbox_size": len(self._inbox),
            "stats": self._stats,
        }

    @abstractmethod
    async def run(self):
        """Main agent loop — override in subclass."""
        pass

    def announce(self):
        """Announce this agent to the network."""
        self.broadcast(MessageType.ANNOUNCE, {
            "card": self.card.to_dict(),
            "fingerprint": self.card.fingerprint(),
        })
        logger.info(f"Agent [{self.card.name}] announced (did={self.did[:20]}...)")
