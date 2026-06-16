---
created: 2026-06-15
layer: L3
tags: [reputation, bayesian, sleeper-agent, dynatrust]
version: 2.1.0
---

# DynaTrust Bayesian Smoothing

> **P1-4 업그레이드 (v2.1.0)**: [[L3 - 소프트웨어 레이어|L3]] 평판 시스템에 Beta 분포 사전 확신(prior belief)을 결합하여 [[YC3 EigenTrust|Sleeper Agent]] 공격을 완화합니다.

## 핵심 개념

**Sleeper Agent 공격**이란? 공격자가 오랜 기간(수십~수백 회)동안 정상적으로 행동하며 높은 평판을 축적한 뒤, 결정적 순간에 배신하는 패턴. 순수 EMA 기반 평판은 최근 1회의 악성 행위에 크게 흔들리는 취약점이 있음.

**해법**: YC3 (stake-weighted median of clipped EMA)에 **Bayesian posterior mean**을 가중 결합.

$$\text{final}(j) = 0.6 \cdot \text{YC3}(j) + 0.4 \cdot \frac{\alpha + n^+_j}{\alpha + \beta + n^+_j + n^-_j}$$

- $\alpha = \beta = 2$: 균등 사전(prior), 중심 0.5
- $n^+_j$: j 에이전트에 대한 positive 관측 횟수
- $n^-_j$: j 에이전트에 대한 negative 관측 횟수

## 구현

```python
# a2a/event_bus.py
class DynaTrustBayesian(EigenTrust):
    PRIOR_ALPHA = 2.0
    PRIOR_BETA = 2.0
    YC3_WEIGHT = 0.6
    BAYESIAN_WEIGHT = 0.4
    POSITIVE_THRESHOLD = 0.5

    def update_direct(self, from_agent, to_agent, score):
        super().update_direct(from_agent, to_agent, score)
        if score >= self.POSITIVE_THRESHOLD:
            self.positive_counts[to_agent] += 1
        else:
            self.negative_counts[to_agent] += 1

    def bayesian_score(self, agent):
        a = self.prior_alpha + self.positive_counts[agent]
        b = self.prior_beta + self.negative_counts[agent]
        return a / (a + b)

    def final_score(self, agent):
        return (self.YC3_WEIGHT * self.get_global_trust(agent) +
                self.BAYESIAN_WEIGHT * self.bayesian_score(agent))
```

## 시험 결과 (v2.1.0 E2E)

**Sleeper Agent 시나리오**: 1 evaluator peer가 100회 긍정 → 1회 부정

| 시스템 | 이전 | 이후 | 하락 |
|---|---|---|---|
| Raw YC3 (median) | 0.9500 | 0.7000 | **26.3%** |
| DynaTrust (blended) | 0.9623 | 0.8086 | **16.0%** |
| Beta posterior alone | 0.981 | 0.971 | 1.0% |

✅ **성공 기준 충족**: drop 16% < 30% target, AND < raw YC3 26%.

## 매개변수 튜닝 가이드

| 매개변수 | 기본값 | 효과 |
|---|---|---|
| `PRIOR_ALPHA`, `PRIOR_BETA` | 2.0, 2.0 | 높일수록 사전 확신 강함 → 새 관측 영향 감소 |
| `YC3_WEIGHT` | 0.6 | YC3 가중치 (나머지는 Bayesian) |
| `BAYESIAN_WEIGHT` | 0.4 | Bayesian 가중치 |
| `POSITIVE_THRESHOLD` | 0.5 | 이 값 이상을 positive로 간주 |

## 참고 문헌

- Oftadeh et al., "Bayesian Updating for Trust Management in Multi-Agent Systems" (2024)
- [[YC3 EigenTrust|Bittensor Yuma Consensus 3]] — 베이스 알고리즘 (v2.0.0 P0-2)
- Jøsang, "Subjective Logic" (Beta-distributed trust, 2016)
