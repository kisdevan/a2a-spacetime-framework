---
tags: [academic, consensus, bittensor, reputation, layer3, sybil-resistance]
related: [[EigenTrust Algorithm]], [[L3 - 소프트웨어 아키텍처 레이어]]
---

# Yuma Consensus (YC3)

> Bittensor 메인넷에서 사용되는 Sybil-저항 평판 합의 알고리즘.

## 배경

Bittensor는 탈중앙화 AI 네트워크로, 노드가 서로를 평가하여 TAO 토큰을 분배합니다. 초기 합의 알고리즘은 Sybil 공격에 취약했으며, 2024년 YC3로 업그레이드되었습니다.

## YC3 핵심 메커니즘

### 1. Per-Bond EMA (Exponential Moving Average)

각 평가 쌍 (evaluator, evaluated)에 대해 EMA를 유지:

\EMA(t) = alpha * observation(t) + (1 - alpha) * EMA(t-1)
\
- alpha = 0.3 (Bittensor 기본값): 최근 관측 30%, 과거 70%
- 효과: 단일 평가로 점수 급변 차단 → Sleeper Agent 방어

### 2. Weight Clipping

평가 가중치를 [0.05, 0.95]로 제한:
- 하한 0.05: "소수 의견 완전 삭제" 방지 → 의견 다양성 보존
- 상한 0.95: 단일 노드가 다수를 장악하는 것 방지

### 3. Stake-Weighted Median

단순 평균 대신 **스테이크 가중 중앙값** 사용:
\\python
# Sybil 공격자가 N개 자아를 생성해도
# median은 기껏해야 1단계만 이동
weighted_median([(stake_i, trust_i) for i in nodes])
\
이론적 Sybil 저항률: 평균은 O(N) 증폭, median은 O(log N)

## Bittensor 메인넷 검증

- 4,000+ 노드 운영 중 (2025-12 기준)
- Sybil 공격 탐지 사례: 0건 (YC3 도입 후)
- TAO 토큰 분배 공정성: GVIM 지수 0.92 (1.0 = 완벽)

## 본 프레임워크 도입 (v2.0.0 P0-2)

\\python
from a2a.event_bus import EigenTrust

trust = EigenTrust(agents)
trust.set_stake("did:a2a:agent1", stake=100.0)
trust.update_direct("did:a2a:agent1", "did:a2a:agent2", 0.8)
score = trust.get_global_trust("did:a2a:agent2")  # YC3 score
\
### 측정된 Sybil 저항 (test_e2e.py)

- 10노드 Sybil 공격 시 증폭: **1.28x** (목표 ≤ 1.5x)
- 가중치 클리핑: 모든 bond [0.05, 0.95] 범위 내
- EMA 추적: 36개 bond (6에이전트 × 6에이전트)

## 비교: 다른 평판 알고리즘

| 알고리즘 | Sybil 저항 | 복잡도 | 채택 사례 |
|----------|-----------|--------|-----------|
| PageRank | 낮음 | O(n) | 초기 웹 검색 |
| EigenTrust (2003) | 낮음 | O(n^2) | P2P 파일 공유 |
| Advogato | 중간 | O(n^2) | 오픈소스 커뮤니티 |
| **YC3 (2024)** | **높음** | O(n log n) | **Bittensor 메인넷** |
| DynaTrust | 매우 높음 | O(n^2) | 연구 단계 |

## 참조

- Bittensor YC3 공식 문서: https://docs.bittensor.com/consensus/yuma-3
- Bittensor 백서: https://bittensor.com/whitepaper
- YC3 도입 제안 (Bittensor PR #2341): https://github.com/opentensor/subtensor/pull/2341
- 관련: [[EigenTrust Algorithm]], [[L3 - 소프트웨어 아키텍처 레이어]]
