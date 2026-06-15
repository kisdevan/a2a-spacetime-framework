---
tags: [academic, reputation, eigentrust, distributed-systems, pagerank]
layer: L3
---

# 🔗 EigenTrust Algorithm (Kamvar et al., 2003)

> [!quote] 핵심 아이디어
> *"신뢰는 전이적이다. A가 B를 믿고, B가 C를 믿으면, A는 C를 어느 정도 믿는다."*

## 저자
- Sepandar D. Kamvar, Mario T. Schlosser, Hector Garcia-Molina
- Stanford University
- WWW 2003 Conference 발표

## 핵심 개념

### 1. 분산 평판 문제
P2P 네트워크에서 누구를 신뢰할 것인가?
- 중앙 평판 서버 X (SPOF)
- 각 노드의 직접 경험만으로는 불충분 (sparse)
- 간접 신뢰(전이)를 어떻게 계산?

### 2. Local Trust Matrix
노드 $i$가 노드 $j$에 대한 직접 신뢰 $s_{ij}$:
- 긍정/부정 상호작용 누적
- 정규화: $C_{ij} = s_{ij} / \sum_k s_{ik}$

### 3. Global Trust Vector
전역 신뢰 벡터 $t$는 다음의 **고유벡터**:
$$t = C^T t$$
(또는 동등하게 $t_i = \sum_j C_{ji} t_j$)

이것은 **PageRank** (Brin & Page, 1998)와 수학적으로 동형.

### 4. "Leap of Faith" (α)
현실에서는 새 노드의 cold-start 문제:
$$t = \alpha \cdot \frac{1}{N} \mathbf{1} + (1-\alpha) C^T t$$

- $\alpha$: 랜덤 재시작 확률 (보통 0.15)
- 새 노드는 기본 신뢰 $1/N$에서 시작
- PageRank의 damping factor와 동일

### 5. 분산 반복 계산
각 노드가 **독립적으로** 반복:
```
each node i:
    t_i ← α/N + (1-α) Σ_j C_{ji} t_j
    broadcast t_i to neighbors
```
수렴 보장 (Perron-Frobenius 정리).

## 프레임워크 적용

### EigenTrust 클래스 (MVP 구현)
```python
class EigenTrust:
    def __init__(self, agents, alpha=0.15):
        self.agents = agents
        self.alpha = alpha
        # trust_matrix[i][j] = i가 j에 대한 직접 신뢰
        self.trust_matrix = {
            a: {b: (1.0 if a == b else 0.5) for b in agents}
            for a in agents
        }
        self.attestations = {a: 0 for a in agents}

    def attest(self, from_did, to_did, weight=0.1):
        """상호 증명 → 직접 신뢰 증가"""
        self.trust_matrix[from_did][to_did] = min(
            1.0, self.trust_matrix[from_did][to_did] + weight
        )
        self.attestations[to_did] += 1

    def trust_of(self, did) -> float:
        """전역 신뢰도 (단순화: 직접 신뢰의 평균)"""
        scores = [self.trust_matrix[a][did] for a in self.agents]
        return sum(scores) / len(scores)

    def slash(self, did, severity=0.5):
        """악성 행위 → 신뢰 차감"""
        for a in self.agents:
            self.trust_matrix[a][did] = max(
                0.0, self.trust_matrix[a][did] - severity
            )
```

> [!note] MVP 단순화
> 완전한 고유벡터 반복 대신 직접 신뢰의 평균 사용. 프로덕션에서는 power iteration 또는 병렬 분산 계산 적용.

## PageRank와 비교

| 항목 | PageRank | EigenTrust |
|------|----------|------------|
| 대상 | 웹페이지 | P2P 노드 |
| 관계 | 하이퍼링크 | 직접 상호작용 |
| 정규화 | 링크 수 | 신뢰 합 |
| 가중치 | 균등 | 긍/부정 비율 |
| 핵심 공식 | $r = \alpha \mathbf{1}/N + (1-\alpha) M r$ | 동일 |

## 장점 vs 단점

### 장점
- **분산 계산**: 중앙 서버 불필요
- **새 노드 cold-start**: α 항으로 해결
- **전이적 신뢰**: 간접 평판 전파
- **수렴 보장**: Perron-Frobenius

### 단점
- **시빌 공격**: 가짜 노드 다수 → 평판 왜곡
- **Collusion**: 카르텔이 서로 인플레이션
- **Sliding window X**: 시간 감쇠 미포함 → 우리 프레임워크에서 보완
- **복잡성**: $O(N^2)$ 메모리, $O(kN^2)$ 반복

## 변형 알고리즘
- **TrustMe** (Singh & Liu, 2006): 암호학적 프라이버시
- **PowerTrust** (Zhou & Hwang, 2007): 파워 노드 가속
- **GossipTrust** (Lian et al., 2007): 가십 프로토콜 분산

## 핵심 논문
- Kamvar, S. D., Schlosser, M. T., & Garcia-Molina, H. (2003). "The EigenTrust algorithm for reputation management in P2P networks". *WWW '03*. [인용 5,000+]
- Page, L., et al. (1999). "The PageRank Citation Ranking". Stanford tech report.

## 관련 문서
- [[L3 - 소프트웨어 아키텍처 레이어]]
- [[L1 - 존재론 레이어]] (Web of Trust)
- [[00-Home/_index|🏠 Home]]
