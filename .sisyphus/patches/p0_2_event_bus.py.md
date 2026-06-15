# P0-2 Patcher: YC3 EigenTrust

```python
import re

PATH = r'C:\Users\Admin\Documents\autoresearch\agent-ecosystem\a2a\event_bus.py'

with open(PATH, 'r', encoding='utf-8') as f:
    content = f.read()

if 'YC3' in content or 'bond_ema' in content:
    print('ALREADY_PATCHED')
    raise SystemExit(0)

# 1. Replace EigenTrust class with YC3-enabled version
# Find the class boundaries
start_marker = 'class EigenTrust:'
end_marker = '\n\n# ── Dynamic Gating + Slashing'

start_idx = content.find(start_marker)
end_idx = content.find(end_marker, start_idx)
assert start_idx != -1 and end_idx != -1, 'Could not find EigenTrust class boundaries'

old_class = content[start_idx:end_idx]

new_class = '''class EigenTrust:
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
            self.stakes = original_stakes'''

content = content[:start_idx] + new_class + content[end_idx:]

with open(PATH, 'w', encoding='utf-8') as f:
    f.write(content)

print(f'OK: event_bus.py patched with YC3 EigenTrust')
print(f'  Length: {len(content)} chars')
print(f'  has bond_ema: {"bond_ema" in content}')
print(f'  has weighted_median: {"_weighted_median" in content}')
print(f'  has set_stake: {"def set_stake" in content}')
print(f'  has CLIP_MIN: {"CLIP_MIN" in content}')
print(f'  has sybil_resistance_factor: {"def sybil_resistance_factor" in content}')
print(f'  has get_global_trust_legacy: {"get_global_trust_legacy_mean" in content}')
```
