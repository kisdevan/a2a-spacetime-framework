---
tags: [academic, governance, plurality, glen-weyl, audrey-tang, layer4]
related: [[Weyl - Quadratic Voting]], [[L4 - 사회 정치 레이어]]
---

# Plurality Framework

> Glen Weyl & Audrey Tang (2024). *Plurality: The Future of Collaborative Technology and Democracy*.

## 핵심 철학

> "단일한 정체성이 아니라, **중복되는 정체성들의 합**이 민주주의의 단위다."

Plurality는 개인을 고립된 단위가 아닌, 여러 커뮤니티에 걸친 **관계적 존재**로 봅니다. 기술은 이 관계를 증폭(compute)해야 합니다.

## 4가지 기둥

### 1. Social Identity (사회적 정체성)
개인은 다양한 그룹의 구성원 (가족, 직장, 국가, 취미 등). 투표 시 어느 정체성으로 투표하느냐가 중요.

### 2. Connection-Oriented Resource Allocation
자원 분배 시 개인의 기여도뿐 아니라 **기여자 간 관계**를 반영. 우리의 CO-QF가 이 구현체.

### 3. Quadratic Mechanisms
제곱 메커니즘(QV, QF)으로 부의 영향력을 평탄화. 강자의 힘을 √(x)로, 약자의 힘을 합으로.

### 4. Democratic Technology Stack
기술이 민주주의를 강화해야 함. 블록체인, AI, 소셜 미디어가 협력을 증폭.

## 본 프레임워크 적용 (v2.0.0 P0-3)

\\python
from a2a.event_bus import A2AEventBus
from agents.governor import GovernorAgent

# L3 EigenTrust → L4 connection matrix
bus = A2AEventBus()
gov = GovernorAgent(bus)

# CO-QF: pairwise matching from trust matrix
result = gov.tally_proposal("prop-xxx")
# result["coqf_matching_for"] = 162.4
# result["coqf_net"] = 182.4
\
### L0 가족과 Plurality

L0 에이전트 가족(Sentinel/Artisan/Mentor)은 Plurality의 "작은 커뮤니티" 단위와 일치합니다. 가족은 정체성의 최소 단위이며, 가족 간 연합이 사회를 구성.

## 다른 거버넌스 철학과 비교

| 철학 | 단위 | 관계 인식 | 사례 |
|------|------|-----------|------|
| 자유주의 | 개인 | 약함 | 현대 서구 민주주의 |
| 공동체주의 | 공동체 | 강함 | 전통 부족 사회 |
| **Plurality** | **관계망** | **핵심** | **본 프레임워크** |
| Web3 토크노크라시 | 토큰 | 무 | DAO 기본형 |

## 참조

- Plurality 책 (무료 PDF): https://plurality.net
- Glen Weyl TWIT: https://twitter.com/glenweyl
- Audrey Tang TWIT: https://twitter.com/audreyt
- 관련: [[Weyl - Quadratic Voting]], [[L4 - 사회 정치 레이어]]
