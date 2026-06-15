"""
A2A Event Bus — Layer 3: Event-Driven Architecture
====================================================
Simulates Waku P2P Pub/Sub with EigenTrust reputation gating,
dynamic bandwidth allocation, and sliding-window slashing.

Every message passes through the trust filter before delivery.
"""

from __future__ import annotations

import asyncio
import json
import time
import hashlib
import logging
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional
from enum import Enum

from a2a.protocol import A2AMessage, MessageType, AgentCard

logger = logging.getLogger("a2a.bus")


# ── EigenTrust Reputation Matrix ───────────────────────────────────────────

class EigenTrust:
    """
    Layer 3 — Decentralized reputation matrix.
    Inspired by Kamvar et al., 2003.
    Trust(A→B) = weighted sum of peer opinions, iterated to convergence.
    """

    def __init__(self, agents: list[str], alpha: float = 0.15):
        self.agents = agents
        self.alpha = alpha  # Leap-of-faith (reset probability)
        # trust_matrix[i][j] = direct trust from agent i to agent j
        # Bootstrap with 0.5 (neutral) so initial messages pass gating
        self.trust_matrix: dict[str, dict[str, float]] = {
            a: {b: (1.0 if a == b else 0.5) for b in agents} for a in agents
        }
        # Attestation counts
        self.attestations: dict[str, int] = {a: 0 for a in agents}

    def update_direct(self, from_agent: str, to_agent: str, score: float):
        """Update direct trust score (0.0 to 1.0)."""
        if from_agent in self.trust_matrix and to_agent in self.trust_matrix[from_agent]:
            self.trust_matrix[from_agent][to_agent] = max(0.0, min(1.0, score))

    def add_attestation(self, from_agent: str, to_agent: str):
        """Record a peer attestation (Layer 1 defense)."""
        if to_agent in self.attestations:
            self.attestations[to_agent] += 1
            # Boost trust proportional to attestations
            boost = min(0.1, self.attestations[to_agent] * 0.01)
            self.update_direct(from_agent, to_agent,
                               self.trust_matrix[from_agent].get(to_agent, 0.5) + boost)

    def get_global_trust(self, agent: str) -> float:
        """
        Compute global trust score for an agent using simplified EigenTrust.
        Returns value in [0, 1].
        """
        if agent not in self.agents:
            return 0.0
        scores = []
        for other in self.agents:
            if other != agent:
                scores.append(self.trust_matrix[other].get(agent, 0.5))
        if not scores:
            return 0.5
        return min(1.0, sum(scores) / len(scores))

    def get_trust(self, from_agent: str, to_agent: str) -> float:
        """Get trust score from one agent's perspective."""
        return self.trust_matrix.get(from_agent, {}).get(to_agent, 0.5)

    def compute_all(self) -> dict[str, float]:
        """Return global trust scores for all agents."""
        return {a: round(self.get_global_trust(a), 4) for a in self.agents}


# ── Dynamic Gating + Slashing ──────────────────────────────────────────────

@dataclass
class SlidingWindowEntry:
    """Single entry in the sliding trust window."""
    timestamp: float
    message_type: str
    was_malicious: bool = False


class DynamicGating:
    """
    Layer 3 — Dynamic event gating with reputation-based bandwidth.
    Implements the 'progressive gas fee + timelock deposit + sliding slashing'
    defense from the framework.
    """

    def __init__(self, window_size: int = 100, slash_threshold: int = 1):
        self.window_size = window_size
        self.slash_threshold = slash_threshold  # 1 malicious event → slash
        # Per-agent sliding window
        self.windows: dict[str, list[SlidingWindowEntry]] = defaultdict(list)
        # Per-agent locked deposits (simulated)
        self.deposits: dict[str, float] = {}
        # Slashed agents
        self.slash_log: list[dict] = []

    def gate_message(self, agent_did: str, trust_score: float) -> dict:
        """
        Determine gating decision for a message from agent.
        Returns decision with bandwidth allocation.
        """
        if trust_score >= 0.90:
            return {"allowed": True, "bandwidth": "unlimited", "gas_fee": 0.0, "deposit_required": trust_score * 100}
        elif trust_score >= 0.30:
            return {"allowed": True, "bandwidth": "limited", "gas_fee": (1.0 - trust_score) * 10, "deposit_required": trust_score * 50}
        else:
            return {"allowed": False, "bandwidth": "blocked", "gas_fee": float('inf'), "deposit_required": 0.0}

    def record_event(self, agent_did: str, msg_type: str, malicious: bool = False):
        """Record an event in the sliding window."""
        entry = SlidingWindowEntry(
            timestamp=time.time(),
            message_type=msg_type,
            was_malicious=malicious,
        )
        window = self.windows[agent_did]
        window.append(entry)
        # Trim to window size
        if len(window) > self.window_size:
            self.windows[agent_did] = window[-self.window_size:]

        if malicious:
            self._check_slashing(agent_did)

    def _check_slashing(self, agent_did: str):
        """Check if agent should be slashed (1 malicious → total slash)."""
        window = self.windows[agent_did]
        malicious_count = sum(1 for e in window if e.was_malicious)
        if malicious_count >= self.slash_threshold:
            deposit = self.deposits.get(agent_did, 0.0)
            self.slash_log.append({
                "agent_did": agent_did,
                "deposit_slashed": deposit,
                "reason": f"{malicious_count} malicious events in sliding window",
                "timestamp": time.time(),
            })
            self.deposits[agent_did] = 0.0
            logger.warning(f"SLASHED {agent_did}: {malicious_count} malicious events, deposit {deposit} confiscated")

    def lock_deposit(self, agent_did: str, trust_score: float):
        """Lock a deposit proportional to trust (reputation-collateral ratio)."""
        self.deposits[agent_did] = trust_score * 100

    def get_stats(self) -> dict:
        return {
            "total_slashes": len(self.slash_log),
            "active_deposits": dict(self.deposits),
            "slash_log": self.slash_log[-5:],
        }


# ── A2A Event Bus ──────────────────────────────────────────────────────────

class A2AEventBus:
    """
    Layer 3 — Event-Driven Architecture bus.
    Simulates Waku P2P Pub/Sub with:
    - EigenTrust reputation filtering
    - Dynamic gating (bandwidth + gas)
    - Sliding-window slashing
    - Causal ordering (Lamport timestamps)
    """

    def __init__(self):
        self._subscribers: dict[str, list[Callable]] = defaultdict(list)
        self._type_subscribers: dict[MessageType, list[Callable]] = defaultdict(list)
        self._agent_cards: dict[str, AgentCard] = {}
        self._agent_dids: list[str] = []
        self._lamport_clock: int = 0
        self._message_log: list[dict] = []
        self.trust = EigenTrust([])
        self.gating = DynamicGating()
        self._message_counter: int = 0

    def register_agent(self, card: AgentCard):
        """Register an agent's card (Layer 1 discovery)."""
        self._agent_cards[card.did] = card
        if card.did not in self._agent_dids:
            self._agent_dids.append(card.did)
            self.trust = EigenTrust(self._agent_dids)  # Rebuild trust matrix

    def subscribe(self, agent_did: str, handler: Callable):
        """Subscribe an agent's handler to all directed messages."""
        self._subscribers[agent_did].append(handler)

    def subscribe_type(self, msg_type: MessageType, handler: Callable):
        """Subscribe to all messages of a specific type."""
        self._type_subscribers[msg_type].append(handler)

    def publish(self, message: A2AMessage):
        """
        Publish a message through the event bus.
        Applies trust gating before delivery.
        """
        self._lamport_clock += 1
        self._message_counter += 1

        # Layer 3: Dynamic gating
        sender_trust = self.trust.get_global_trust(message.sender_did)
        gate_decision = self.gating.gate_message(message.sender_did, sender_trust)

        # Log the message
        log_entry = {
            "lamport_ts": self._lamport_clock,
            "msg_id": message.msg_id,
            "type": message.msg_type.value,
            "from": message.sender_did,
            "to": message.recipient_did or "broadcast",
            "trust": sender_trust,
            "gated": not gate_decision["allowed"],
        }
        self._message_log.append(log_entry)

        if not gate_decision["allowed"]:
            logger.debug(f"BLOCKED message from {message.sender_did[:20]}... (trust={sender_trust:.2f})")
            self.gating.record_event(message.sender_did, message.msg_type.value, malicious=False)
            return

        # Record successful event
        self.gating.record_event(message.sender_did, message.msg_type.value)

        # Deliver
        if message.is_broadcast():
            # Broadcast to type subscribers first
            for handler in self._type_subscribers.get(message.msg_type, []):
                handler(message)
            # Then to all registered agents (except sender)
            for did, handlers in self._subscribers.items():
                if did != message.sender_did:
                    for handler in handlers:
                        handler(message)
        else:
            # Direct message
            for handler in self._subscribers.get(message.recipient_did, []):
                handler(message)

    def get_agent_card(self, did: str) -> Optional[AgentCard]:
        return self._agent_cards.get(did)

    def get_all_cards(self) -> dict[str, AgentCard]:
        return dict(self._agent_cards)

    def attest(self, from_did: str, to_did: str):
        """Record a peer attestation (Layer 1 trust building)."""
        self.trust.add_attestation(from_did, to_did)

    def report_malicious(self, reporter_did: str, offender_did: str, reason: str):
        """Report malicious behavior → potential slashing."""
        self.trust.update_direct(reporter_did, offender_did, 0.0)
        self.gating.record_event(offender_did, "reported_malicious", malicious=True)
        logger.warning(f"Malicious report: {reporter_did[:20]}→{offender_did[:20]}: {reason}")

    def get_stats(self) -> dict:
        return {
            "total_messages": self._message_counter,
            "lamport_clock": self._lamport_clock,
            "registered_agents": len(self._agent_dids),
            "trust_scores": self.trust.compute_all(),
            "gating": self.gating.get_stats(),
            "recent_messages": self._message_log[-10:],
        }
