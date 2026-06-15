---
tags: [academic, economics, mechanism-design, quadratic-voting]
layer: L4
---

# 🗳️ Weyl - Quadratic Voting (2013)

> [!quote] 핵심 제안
> *"1인 1표의 평등은 담합에 취약하다. 강한 선호가 약한 선호보다 더 큰 영향력을 갖되, 한계 비용은 증가해야 한다."*

## 저자
- **E. Glen Weyl** (1985-)
- Microsoft Research Principal Researcher
- Radical Markets (2018) 저자
- Yale PhD (경제학)

## 핵심 개념

### 1. 1인 1표의 문제
**Arrow의 불가능성 정리** (1951): 완벽한 투표 시스템은 불가능.
- Condorcet 역설: A>B, B>C, C>A (순환)
- 부의 집중: 1인 1표라도 부자가 정치 영향력 과대
- 강도 무시: "약간 찬성"과 "매우 찬성" 동일

### 2. QV 공식
투표 수 $V$개를 구매할 때:
$$\text{cost} = V^2$$
영향력:
$$\text{influence} = \sqrt{V}$$

| 투표 수 V | 비용 V² | 영향력 √V |
|-----------|---------|-----------|
| 1 | 1 | 1.00 |
| 2 | 4 | 1.41 |
| 3 | 9 | 1.73 |
| 5 | 25 | 2.24 |
| 10 | 100 | 3.16 |

### 3. 수학적 직관
- 평균: (투표수) = (영향력)² = 비용의 제곱근
- 누군가 10표를 사려면 100 크레딧, 다른 10명이 각 1표(1 크레딧) = 10 크레딧
- **다수의 약한 선호 vs 소수의 강한 선호** → 다수 승리 (민주적)
- 그러나 강한 선호는 영향력 행사 가능 (소수 권리 보호)

### 4. 예산 제약 (Budget Constraint)
각 투표자에게 주기적 credit 부여 (분기당 100 크레딧):
- 한 투표에 모든 크레딧 쓰면 → 10표
- 다음 투표에 크레딧 없음 → 무투표
- 신중한 배분 강제 → 시간적 분산

### 5. 강도-정확도 정리 (Weyl & Posner 2015)
특정 가정 하에서 QV는:
- 개인의 **진실한 선호 강도**를 정확히 드러냄
- 사회적 후생(social welfare)을 극대화
- 담합 저항성 (collusion resistance)

## 프레임워크 적용

### QV + MACI 결합
```python
@dataclass
class QuadraticVote:
    proposal_id: str
    voter_did: str
    credits: int       # V
    direction: int     # +1 / -1
    nullifier: str     # MACI 중복 방지

    @property
    def influence(self) -> float:
        import math
        return math.copysign(math.sqrt(self.credits), self.direction)

    @property
    def cost(self) -> int:
        return self.credits ** 2
```

### Governor 집계
```python
def tally_proposal(prop):
    for_votes = sum(v.influence for v in prop.votes if v.direction > 0)
    against_votes = sum(abs(v.influence) for v in prop.votes if v.direction < 0)
    return {
        "passed": for_votes > against_votes,
        "margin": for_votes - against_votes,
    }
```

## QV vs 다른 메커니즘

| 방식 | 비용 | 영향력 | 장점 | 단점 |
|------|------|--------|------|------|
| 1인 1표 | 0 | 1 | 단순 | 강도 무시 |
| 1표당 N달러 | 선형 | 선형 | 유연 | 부의 지배 |
| **QV** | **V²** | **√V** | **강도+평등** | 복잡 |
| Approval | 0 | 0/1 | 단순 | 강도 X |
| Ranked | 0 | 복잡 | 전체 순서 | Condorcet 역설 |

## 실제 적용 사례
- **Colorado 하원** (2019): 예산 우선순위 QV 실험
- **Gitcoin Grants** (2020-): 오픈소스 자금 조달 QV
- **EthGlobal hackathons**: 프로젝트 평가
- **Boulder 시의회** (2021)

## 핵심 저서
- Weyl, E. G. (2013). "Quadratic Vote Buying". Working paper.
- Posner, E. A. & Weyl, E. G. (2015). "Voting Squared: Quadratic Voting in Democratic Politics". *Vanderbilt Law Review*.
- Weyl, E. G. (2018). *Radical Markets*. Princeton UP.

## 비판
- **부자 우대?**: 크레딧 예산이 동일하면 부의 직접 영향 X, 그러나 credit 시장 형성 시 우회 가능
- **심리학적 저항**: "돈으로 표를?" → credit 화폐화 방지 설계 필요
- **복잡성**: 대중 설명 난해

## 관련 문서
- [[L4 - 사회 정치 레이어]]
- [[MACI - Minimal Anti-Collusion]]
- [[00-Home/_index|🏠 Home]]
