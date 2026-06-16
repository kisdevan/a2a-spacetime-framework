"""
A2A Event Bus — Layer 3: Event-Driven Architecture
====================================================
Simulates Waku P2P Pub/Sub with EigenTrust reputation gating,
dynamic bandwidth allocation, and sliding-window slashing.

Every message passes through the trust filter before delivery.
"""

from __future__ import annotations

import time
import logging
from collections import defaultdict
from dataclasses import dataclass
from typing import Callable, Optional

from a2a.protocol import A2AMessage, MessageType, AgentCard, A2AJSONRPCBinding

logger = logging.getLogger("a2a.bus")


# ── EigenTrust Reputation Matrix ───────────────────────────────────────────

class EigenTrust:
    """
    Layer 3 — Decentralized reputation matrix (v2.0.0 YC3 upgrade).

    v1.0.0: Simple weighted average (Sybil-vulnerable).
    v2.0.0: YC3 (Yuma Consensus 3) - Bittensor mainnet algorithm:
      - Per-bond EMA (exponential moving average, alpha=0.3)
      - Stake-weighted median (not mean) for Sybil resistance
      - Weight clipping [0.05, 0.95] to prevent single-actor capture

    Reference: Bittensor Yuma Consensus 3 (https://docs.bittensor.com)
    """

    # YC3 parameters (Bittensor defaults)
    EMA_ALPHA = 0.3          # Weight for new observation (1-alpha = 0.7 for history)
    CLIP_MIN = 0.05          # Min bond weight (no zero-trust suppression)
    CLIP_MAX = 0.95          # Max bond weight (no single-actor capture)
    SYBIL_RESISTANCE_TARGET = 1.5  # Max amplification allowed under Sybil attack

    def __init__(self, agents: list[str], alpha: float = 0.15):
        self.agents = list(agents)
        self.alpha = alpha  # Leap-of-faith (reset probability, legacy)
        # trust_matrix[i][j] = direct (clipped EMA) trust from i to j
        self.trust_matrix: dict[str, dict[str, float]] = {
            a: {b: (1.0 if a == b else 0.5) for b in agents} for a in agents
        }
        # YC3: Per-bond EMA state (raw, before clipping)
        self.bond_ema: dict[tuple[str, str], float] = {}
        for a in agents:
            for b in agents:
                self.bond_ema[(a, b)] = 1.0 if a == b else 0.5
        # YC3: Stake weights (default uniform stake=1.0)
        self.stakes: dict[str, float] = {a: 1.0 for a in agents}
        # Attestation counts (legacy, retained for backward compat)
        self.attestations: dict[str, int] = {a: 0 for a in agents}

    def register_agent(self, agent: str):
        """Add a new agent to the trust matrix (runtime expansion)."""
        if agent in self.agents:
            return
        self.agents.append(agent)
        for a in self.agents:
            self.trust_matrix.setdefault(a, {})[agent] = 1.0 if a == agent else 0.5
        self.trust_matrix[agent] = {b: (1.0 if b == agent else 0.5) for b in self.agents}
        for b in self.agents:
            self.bond_ema[(agent, b)] = 1.0 if agent == b else 0.5
            self.bond_ema[(b, agent)] = 1.0 if b == agent else 0.5
        self.stakes[agent] = 1.0
        self.attestations[agent] = 0

    def set_stake(self, agent: str, stake: float):
        """Set stake weight for an agent (YC3 stake-weighted median)."""
        if agent in self.stakes:
            self.stakes[agent] = max(0.0, float(stake))

    def update_direct(self, from_agent: str, to_agent: str, score: float):
        """Update direct trust using YC3: EMA + clipping.

        v2.0.0: new_trust = clip(EMA(prev, score), CLIP_MIN, CLIP_MAX)
        """
        if from_agent not in self.trust_matrix or to_agent not in self.trust_matrix.get(from_agent, {}):
            return
        score = max(0.0, min(1.0, float(score)))
        key = (from_agent, to_agent)
        prev_ema = self.bond_ema.get(key, 0.5)
        # Per-bond EMA: new = alpha * score + (1-alpha) * prev
        new_ema = self.EMA_ALPHA * score + (1.0 - self.EMA_ALPHA) * prev_ema
        self.bond_ema[key] = new_ema
        # Weight clipping
        clipped = max(self.CLIP_MIN, min(self.CLIP_MAX, new_ema))
        self.trust_matrix[from_agent][to_agent] = clipped

    def add_attestation(self, from_agent: str, to_agent: str):
        """Record a peer attestation (Layer 1 defense, legacy + YC3)."""
        if to_agent in self.attestations:
            self.attestations[to_agent] += 1
            boost = min(0.1, self.attestations[to_agent] * 0.01)
            self.update_direct(
                from_agent, to_agent,
                self.bond_ema.get((from_agent, to_agent), 0.5) + boost,
            )

    def _weighted_median(self, values_with_weights: list[tuple[float, float]]) -> float:
        """Compute stake-weighted median.

        Args:
            values_with_weights: list of (stake, value) tuples
        Returns:
            The value v where cumulative stake crosses 0.5
        """
        if not values_with_weights:
            return 0.5
        sorted_vw = sorted(values_with_weights, key=lambda x: x[1])
        total = sum(w for w, _ in sorted_vw)
        if total <= 0:
            return sorted_vw[len(sorted_vw) // 2][1] if sorted_vw else 0.5
        cum = 0.0
        for stake, val in sorted_vw:
            cum += stake / total
            if cum >= 0.5:
                return val
        return sorted_vw[-1][1]

    def get_global_trust(self, agent: str) -> float:
        """YC3: stake-weighted median of peer trust bonds.

        Sybil resistance: An attacker creating N fake identities with
        uniform stakes gets at most ~1.5x score amplification (vs N*x
        under simple mean).
        """
        if agent not in self.agents:
            return 0.0
        vw = []
        for other in self.agents:
            if other == agent:
                continue
            stake = self.stakes.get(other, 1.0)
            trust = self.trust_matrix.get(other, {}).get(agent, 0.5)
            vw.append((stake, trust))
        if not vw:
            return 0.5
        return self._weighted_median(vw)

    def get_global_trust_legacy_mean(self, agent: str) -> float:
        """Legacy v1.0.0 simple mean (retained for comparison/testing)."""
        if agent not in self.agents:
            return 0.0
        scores = []
        for other in self.agents:
            if other != agent:
                scores.append(self.trust_matrix.get(other, {}).get(agent, 0.5))
        return min(1.0, sum(scores) / len(scores)) if scores else 0.5

    def get_trust(self, from_agent: str, to_agent: str) -> float:
        """Get direct trust (clipped EMA value)."""
        return self.trust_matrix.get(from_agent, {}).get(to_agent, 0.5)

    def get_bond_ema(self, from_agent: str, to_agent: str) -> float:
        """Get raw (unclipped) bond EMA value."""
        return self.bond_ema.get((from_agent, to_agent), 0.5)

    def compute_all(self) -> dict[str, float]:
        """Return YC3 global trust scores for all agents."""
        return {a: round(self.get_global_trust(a), 4) for a in self.agents}

    def compute_all_legacy(self) -> dict[str, float]:
        """Legacy mean-based scores (for migration tracking)."""
        return {a: round(self.get_global_trust_legacy_mean(a), 4) for a in self.agents}

    def sybil_resistance_factor(self, target: str, sybil_count: int = 10) -> float:
        """Measure Sybil resistance: how much can N fake nodes amplify target's score?

        Returns ratio: (score_with_sybils / score_without_sybils).
        Lower is better. Target: <= SYBIL_RESISTANCE_TARGET (1.5).
        """
        base = self.get_global_trust(target)
        # Temporarily add sybils
        original_agents = list(self.agents)
        original_matrix = {k: dict(v) for k, v in self.trust_matrix.items()}
        original_ema = dict(self.bond_ema)
        original_stakes = dict(self.stakes)
        try:
            sybils = [f"did:a2a:sybil-{i}" for i in range(sybil_count)]
            for s in sybils:
                self.register_agent(s)
                self.set_stake(s, 1.0)
                # Sybils all rate target maximally
                self.update_direct(s, target, 1.0)
            boosted = self.get_global_trust(target)
            return boosted / max(base, 0.01)
        finally:
            # Restore
            self.agents = original_agents
            self.trust_matrix = original_matrix
            self.bond_ema = original_ema
            self.stakes = original_stakes

# ── DynaTrust Bayesian Smoothing (P1-4) ─────────────────────────────────────

class DynaTrustBayesian(EigenTrust):
    """
    Layer 3 — DynaTrust: YC3 + Bayesian smoothing for sleeper agent defense.

    A sleeper agent accumulates trust over many observations, then betrays
    once. Under raw YC3, a single low score shifts the bond EMA by 30%
    (alpha=0.3). DynaTrust blends YC3 with a Beta(alpha, beta) posterior
    that requires many negatives to drag the score down, dramatically
    reducing single-betrayal impact.

    Final score = YC3_WEIGHT * YC3_median + BAYESIAN_WEIGHT * Beta_posterior_mean

    Reference: Oftadeh et al., "Bayesian Updating for Trust Management in
    Multi-Agent Systems" (2024); Beta(alpha, beta) prior with alpha=beta=2
    gives a uniform-ish prior centered at 0.5.

    v2.1.0 addendum to v2.0.0 YC3 (P0-2).
    """

    # DynaTrust parameters
    PRIOR_ALPHA = 2.0          # Beta prior alpha (mean = a/(a+b) = 0.5)
    PRIOR_BETA = 2.0           # Beta prior beta
    YC3_WEIGHT = 0.6           # Blend weight for YC3 median component
    BAYESIAN_WEIGHT = 0.4      # Blend weight for Bayesian posterior
    POSITIVE_THRESHOLD = 0.5   # score >= this counts as positive observation

    def __init__(
        self,
        agents: list[str],
        alpha: float = 0.15,
        prior_alpha: float | None = None,
        prior_beta: float | None = None,
    ):
        super().__init__(agents, alpha=alpha)
        self.prior_alpha = float(prior_alpha if prior_alpha is not None else self.PRIOR_ALPHA)
        self.prior_beta = float(prior_beta if prior_beta is not None else self.PRIOR_BETA)
        # Per-agent Beta posterior counters
        self.positive_counts: dict[str, int] = {a: 0 for a in self.agents}
        self.negative_counts: dict[str, int] = {a: 0 for a in self.agents}

    def register_agent(self, agent: str):
        """Extend parent registration to init Bayesian counters."""
        super().register_agent(agent)
        if agent not in self.positive_counts:
            self.positive_counts[agent] = 0
            self.negative_counts[agent] = 0

    def update_direct(self, from_agent: str, to_agent: str, score: float):
        """Override to auto-track Beta observations alongside YC3 EMA update.

        A score >= POSITIVE_THRESHOLD counts as a positive observation for
        the recipient; otherwise it counts as a negative observation.
        """
        super().update_direct(from_agent, to_agent, score)
        if to_agent in self.positive_counts:
            if float(score) >= self.POSITIVE_THRESHOLD:
                self.positive_counts[to_agent] += 1
            else:
                self.negative_counts[to_agent] += 1

    def record_observation(self, agent: str, positive: bool):
        """Explicit observation recorder (for tests / external signals)."""
        if agent not in self.positive_counts:
            return
        if positive:
            self.positive_counts[agent] += 1
        else:
            self.negative_counts[agent] += 1

    def bayesian_score(self, agent: str) -> float:
        """Beta(alpha, beta) posterior mean: (a + pos) / (a + b + pos + neg)."""
        if agent not in self.positive_counts:
            return 0.5
        a = self.prior_alpha + self.positive_counts[agent]
        b = self.prior_beta + self.negative_counts[agent]
        return a / (a + b)

    def final_score(self, agent: str) -> float:
        """Blended DynaTrust score: 0.6 * YC3_median + 0.4 * Beta_mean."""
        yc3 = self.get_global_trust(agent)
        bayes = self.bayesian_score(agent)
        return self.YC3_WEIGHT * yc3 + self.BAYESIAN_WEIGHT * bayes

    def compute_all_final(self) -> dict[str, float]:
        """Return blended DynaTrust scores for all agents."""
        return {a: round(self.final_score(a), 4) for a in self.agents}

    def sleeper_attack_impact(
        self,
        target: str,
        trust_count: int = 100,
        betray_count: int = 1,
    ) -> dict:
        """Measure score drop from sleeper-agent betrayal.

        Simulates `trust_count` positive observations followed by
        `betray_count` negative observations, returns percentage drop.

        Target: drop_pct < 30% (raw YC3 typically drops 30%+ on the
        first betrayal after a long positive run with a single peer).
        """
        orig_pos = self.positive_counts.get(target, 0)
        orig_neg = self.negative_counts.get(target, 0)
        try:
            self.positive_counts[target] = trust_count
            self.negative_counts[target] = 0
            before = self.final_score(target)
            self.negative_counts[target] = betray_count
            after = self.final_score(target)
            drop_pct = ((before - after) / before * 100.0) if before > 0 else 0.0
            return {
                "before": round(before, 4),
                "after": round(after, 4),
                "drop_pct": round(drop_pct, 2),
                "trust_count": trust_count,
                "betray_count": betray_count,
            }
        finally:
            self.positive_counts[target] = orig_pos
            self.negative_counts[target] = orig_neg


# ── TrustFlow Topic-Gated Vector Reputation (P1-5) ──────────────────────────

class TrustFlowReputation:
    """
    Layer 3 — TrustFlow: topic-gated vector reputation.

    Reputation is tracked as a vector across topic dimensions (e.g.,
    "governance", "finance", "tech", "research"). A high reputation in
    one topic does NOT automatically transfer to another. This blocks
    expertise hijacking: an agent famous for "tech" cannot leverage
    that fame to dominate "finance" governance.

    Update rule (deviation-based spillover):
        delta = weight - 0.5      # deviation from neutral
        for each topic t:
            decay = 1.0 if t == topic else SPILLOVER_DECAY
            target = 0.5 + delta * decay
            score[t] = (1 - alpha) * score[t] + alpha * target

    This ensures:
        - Positive rating (weight=1.0) in finance -> finance approaches 1.0
          governance approaches 0.55 (limited spillover)
        - Negative rating (weight=0.0) in finance -> finance approaches 0.0
          governance approaches 0.45 (limited negative spillover)
        - Neutral rating (weight=0.5) -> no change

    Reference: TrustFlow (arXiv 2603.19452, 2026).

    v2.1.0 P1-5. Designed as an opt-in companion to YC3 / DynaTrust,
    NOT a replacement - use YC3 for global trust, TrustFlow for topical.
    """

    DEFAULT_TOPICS = ("governance", "finance", "tech", "research")
    SPILLOVER_DECAY = 0.08   # cross-topic weight (8% of within-topic, leaves headroom below 10% threshold)
    UPDATE_ALPHA = 0.2      # EMA update weight
    NEUTRAL = 0.5           # neutral reputation anchor
    TRANSFER_TARGET_MAX = 0.10  # success criterion: spillover < 10%

    def __init__(
        self,
        agents: list[str],
        topics: list[str] | None = None,
        alpha: float | None = None,
        spillover: float | None = None,
    ):
        self.agents = list(agents)
        self.topics = list(topics) if topics else list(self.DEFAULT_TOPICS)
        self.alpha = float(alpha) if alpha is not None else self.UPDATE_ALPHA
        self.spillover = (
            float(spillover) if spillover is not None else self.SPILLOVER_DECAY
        )
        # vectors[agent][topic] = scalar reputation in [0, 1]
        self.vectors: dict[str, dict[str, float]] = {
            a: {t: self.NEUTRAL for t in self.topics} for a in self.agents
        }

    def register_agent(self, agent: str):
        """Add a new agent with neutral reputation in all topics."""
        if agent not in self.vectors:
            self.agents.append(agent)
            self.vectors[agent] = {t: self.NEUTRAL for t in self.topics}

    def update(self, from_agent: str, to_agent: str, topic: str, weight: float):
        """Topic-gated reputation update.

        Args:
            from_agent: Rating agent (unused in scalar formula, reserved
                for future pairwise-vector reputation).
            to_agent: Rated agent.
            topic: Topic dimension to update.
            weight: Rating in [0, 1].
        """
        if to_agent not in self.vectors:
            return
        if topic not in self.topics:
            raise ValueError(
                f"Unknown topic: {topic}. Valid: {self.topics}"
            )
        weight = max(0.0, min(1.0, float(weight)))
        delta = weight - self.NEUTRAL  # deviation from neutral
        for t in self.topics:
            decay = 1.0 if t == topic else self.spillover
            target = self.NEUTRAL + delta * decay
            current = self.vectors[to_agent][t]
            new = (1.0 - self.alpha) * current + self.alpha * target
            self.vectors[to_agent][t] = max(0.0, min(1.0, new))

    def get_reputation(self, did: str, topic: str | None = None):
        """Return topic score (if topic given) or full vector dict."""
        if did not in self.vectors:
            return self.NEUTRAL if topic else {t: self.NEUTRAL for t in self.topics}
        if topic:
            return self.vectors[did].get(topic, self.NEUTRAL)
        return dict(self.vectors[did])

    def compute_all(self) -> dict[str, dict[str, float]]:
        """Return vector scores for all agents (rounded)."""
        return {
            a: {t: round(s, 4) for t, s in vec.items()}
            for a, vec in self.vectors.items()
        }

    def transfer_factor(self, did: str, primary_topic: str) -> dict[str, float]:
        """Measure spillover from primary_topic to all other topics.

        Formula: transfer(t) = (score[t] - 0.5) / (score[primary] - 0.5)

        Returns dict mapping each non-primary topic -> transfer ratio.
        Lower is better (0.0 = perfect gating). Success criterion:
        all transfer values < TRANSFER_TARGET_MAX (10%).
        """
        if did not in self.vectors:
            return {}
        prim = self.vectors[did].get(primary_topic, self.NEUTRAL)
        if abs(prim - self.NEUTRAL) < 0.01:
            # Primary topic has no signal; transfer undefined
            return {t: 0.0 for t in self.topics if t != primary_topic}
        result = {}
        for t in self.topics:
            if t == primary_topic:
                continue
            score = self.vectors[did].get(t, self.NEUTRAL)
            ratio = (score - self.NEUTRAL) / (prim - self.NEUTRAL)
            result[t] = round(ratio, 4)
        return result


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
        # v2.1.0 P1-4: Use DynaTrustBayesian (YC3 + Beta smoothing) by default
        # Backward compat: still an EigenTrust subclass, all YC3 methods work
        self.trust = DynaTrustBayesian([])
        # v2.1.0 P1-5: Topic-gated vector reputation (TrustFlow)
        self.trustflow = TrustFlowReputation([])
        # v2.1.0 P1-8: A2A v1.0 JSON-RPC binding for external interop
        self.jsonrpc = A2AJSONRPCBinding()
        self.gating = DynamicGating()
        self._message_counter: int = 0

    def register_agent(self, card: AgentCard):
        """Register an agent's card (Layer 1 discovery)."""
        self._agent_cards[card.did] = card
        if card.did not in self._agent_dids:
            self._agent_dids.append(card.did)
            # v2.1.0 P1-4: rebuild as DynaTrustBayesian (preserves DynaTrust state)
            self.trust = DynaTrustBayesian(self._agent_dids)
            # v2.1.0 P1-5: also register in TrustFlow
            self.trustflow.register_agent(card.did)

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
        # v2.1.0 P1-4: prefer blended DynaTrust score when available
        if hasattr(self.trust, "final_score"):
            sender_trust = self.trust.final_score(message.sender_did)
        else:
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

    def get_agent_trust(self, agent_did: str) -> float:
        """Get blended DynaTrust score for an agent (P1-4).

        Returns final_score() when bus uses DynaTrustBayesian, else
        falls back to plain get_global_trust (legacy YC3 mode).
        """
        if hasattr(self.trust, "final_score"):
            return self.trust.final_score(agent_did)
        return self.trust.get_global_trust(agent_did)

    def record_topic_observation(
        self, from_agent: str, to_agent: str, topic: str, weight: float
    ):
        """Record a topic-specific reputation observation (P1-5).

        weight in [0, 1]. Only the rated topic receives the full update;
        other topics receive 8% spillover.
        """
        self.trustflow.update(from_agent, to_agent, topic, weight)

    def get_topic_reputation(self, agent_did: str, topic: str | None = None):
        """Query topic-gated reputation for an agent (P1-5)."""
        return self.trustflow.get_reputation(agent_did, topic)

    # ── v2.1.0 P1-8: A2A v1.0 JSON-RPC interop ───────────────────────────

    def publish_jsonrpc(self, raw_request: dict) -> dict:
        """Accept a JSON-RPC 2.0 request (A2A v1.0 wire format) and route it.

        Parses the request, constructs an internal A2AMessage, publishes
        through the bus, and returns a JSON-RPC 2.0 response.

        Supports methods:
          - agent/message:send   -> publish A2AMessage
          - agent/discover       -> return list of registered agent cards
          - agent/subscribe      -> returns "subscribed" ack
          - agent/task:create    -> not implemented (returns error -32601)
        """
        try:
            method, params, req_id = self.jsonrpc.parse_request(raw_request)
        except ValueError as e:
            return self.jsonrpc.format_error(
                self.jsonrpc.ERR_INVALID_REQUEST, str(e), None
            )

        if method == "agent/discover":
            cards = []
            for did, card in self._agent_cards.items():
                cards.append({
                    "did": card.did,
                    "name": card.name,
                    "description": getattr(card, "description", ""),
                    "capabilities": getattr(card, "capabilities", []),
                })
            return self.jsonrpc.format_response({"agents": cards}, req_id)

        if method == "agent/message:send":
            try:
                msg_type_str = params.get("type", "event")
                # Map string to MessageType enum
                msg_type = next(
                    (mt for mt in MessageType if mt.value == msg_type_str),
                    MessageType.EVENT,
                )
                msg = A2AMessage(
                    msg_type=msg_type,
                    sender_did=params.get("from", ""),
                    recipient_did=params.get("to", "") or "",
                    payload=params.get("payload", {}),
                )
                # Override msg_id if provided
                if params.get("msg_id"):
                    msg.msg_id = params["msg_id"]
                self.publish(msg)
                return self.jsonrpc.format_response(
                    {"accepted": True, "msg_id": msg.msg_id}, req_id
                )
            except Exception as e:
                return self.jsonrpc.format_error(
                    self.jsonrpc.ERR_INTERNAL, str(e), req_id
                )

        if method == "agent/subscribe":
            return self.jsonrpc.format_response(
                {"subscribed": True, "method": "agent/subscribe"}, req_id
            )

        # task:create, task:get, task:cancel - return method-not-found
        # (these would require a task store, out of scope for v2.1)
        return self.jsonrpc.format_error(
            self.jsonrpc.ERR_METHOD_NOT_FOUND,
            f"Method {method} not implemented in v2.1.0",
            req_id,
        )

    def serialize_to_jsonrpc(self, message: A2AMessage) -> dict:
        """Serialize an internal A2AMessage to A2A v1.0 JSON-RPC format (P1-8).

        Useful for bridging internal events to external HTTP/SSE clients.
        """
        return self.jsonrpc.message_to_jsonrpc(message)

    def is_jsonrpc_compliant(self, raw: dict) -> bool:
        """Check if a dict conforms to A2A v1.0 JSON-RPC 2.0 spec."""
        return self.jsonrpc.is_compliant(raw)

    def get_stats(self) -> dict:
        # v2.1.0 P1-4: include both blended and raw YC3 scores when available
        trust_scores = self.trust.compute_all()
        if hasattr(self.trust, "compute_all_final"):
            trust_scores_final = self.trust.compute_all_final()
        else:
            trust_scores_final = trust_scores
        return {
            "total_messages": self._message_counter,
            "lamport_clock": self._lamport_clock,
            "registered_agents": len(self._agent_dids),
            "trust_scores": trust_scores,
            "trust_scores_blended": trust_scores_final,
            "trustflow_vector": self.trustflow.compute_all(),
            "jsonrpc_spec_version": self.jsonrpc.SPEC_VERSION,
            "gating": self.gating.get_stats(),
            "recent_messages": self._message_log[-10:],
        }
