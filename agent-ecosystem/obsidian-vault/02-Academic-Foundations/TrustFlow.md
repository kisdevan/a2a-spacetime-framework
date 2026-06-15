---
created: 2026-06-15
layer: L3
tags: [reputation, vector, topic-gating, trustflow]
version: 2.1.0
---

# TrustFlow Topic-Gated Vector Reputation

> **P1-5 업그레이드 (v2.1.0)**: [[L3 - 소프트웨어 아키텍처 레이어|L3]] 평판을 스칼라에서 주제별 벡터로 확장. 한 분야의 전문성이 다른 분야로 무임승차하지 못하게 차단.

## 핵심 개념

**전문성 무임승차 문제**: "기술" 영역에서 유명한 에이전트가 "재무" 거버넌스에서 영향력을 행사하려 할 때, 스칼라 평판 시스템은 이를 막을 수 없음. TrustFlow는 주제별 독립 평판 벡터를 통해 차단.

## 수학 모델

**Update rule** (deviation-based spillover):

$$\delta = w - 0.5 \quad \text{(중성에서의 편차)}$$

$$\text{score}_j[t] = (1 - \alpha) \cdot \text{score}_j[t] + \alpha \cdot (0.5 + \delta \cdot d_t)$$

여기서:
- $\alpha = 0.2$ (EMA update)
- $d_t = 1.0$ if $t = \text{topic}$ (주제 내)
- $d_t = 0.08$ if $t \neq \text{topic}$ (타 주제 스필오버)

**평형 상태 분석** (rate weight=1.0 in finance, 100회 반복):
- finance: 1.0 (완전 상승)
- governance: 0.54 (8% 스필오버)
- transfer ratio: $(0.54 - 0.5)/(1.0 - 0.5) = 0.08$ (목표 10% 미만 충족)

## 구현

```python
# a2a/event_bus.py
class TrustFlowReputation:
    DEFAULT_TOPICS = ("governance", "finance", "tech", "research")
    SPILLOVER_DECAY = 0.08   # cross-topic weight (8%)
    UPDATE_ALPHA = 0.2
    NEUTRAL = 0.5

    def update(self, from_agent, to_agent, topic, weight):
        if topic not in self.topics:
            raise ValueError(f"Unknown topic: {topic}")
        delta = float(weight) - self.NEUTRAL
        for t in self.topics:
            decay = 1.0 if t == topic else self.spillover
            target = self.NEUTRAL + delta * decay
            current = self.vectors[to_agent][t]
            self.vectors[to_agent][t] = (1-self.alpha)*current + self.alpha*target

    def transfer_factor(self, did, primary_topic):
        """Returns transfer ratio per topic."""
        prim = self.vectors[did].get(primary_topic, 0.5)
        return {
            t: (self.vectors[did][t] - 0.5) / (prim - 0.5)
            for t in self.topics if t != primary_topic
        }
```

## 시험 결과 (v2.1.0 E2E)

**시나리오**: 1명의 rater가 finance 전문가에게 100회 만점 평가

| 주제 | 점수 | 비고 |
|---|---|---|
| finance | 1.0000 | target (full boost) |
| governance | 0.5400 | spillover (8%) |
| tech | 0.5400 | spillover (8%) |
| research | 0.5400 | spillover (8%) |

**Transfer factor from finance**: 모든 타 주제 0.0800 (목표 < 0.10 충족 ✅)

## 사용 가이드

TrustFlow는 [[YC3 EigenTrust]] / [[DynaTrust Bayesian]]을 **대체하지 않음**:
- YC3/DynaTrust: 글로벌 평판 (메시지 게이팅, 슬래싱)
- TrustFlow: 주제별 평판 (거버넌스 가중치, 전문가 검증)

```python
# 병행 사용 패턴
yc3_score = trust.get_global_trust(agent)         # L3 메시지 게이팅
finance_reputation = trustflow.get_reputation(agent, "finance")  # L4 가중치
```

## 참고 문헌

- TrustFlow (arXiv 2603.19452, 2026) — 주제별 평판 게이팅 이론
- [[DynaTrust Bayesian]] — Sleeper Agent 방어 (YC3 보완)
- [[YC3 EigenTrust]] — 베이스 평판 알고리즘
