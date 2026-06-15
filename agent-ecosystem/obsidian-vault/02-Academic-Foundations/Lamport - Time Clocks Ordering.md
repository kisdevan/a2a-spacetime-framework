---
tags: [academic, distributed-systems, lamport, causality, clocks]
layer: L2
---

# ⏱️ Lamport - Time, Clocks, and the Ordering of Events (1978)

> [!quote] 핵심 명제
> *"두 개의 사건이 인과적으로 독립이라면, 그 순서는 임의로 정해도 무방하다."*

## 저자
- **Leslie Lamport** (1941-)
- Turing Award (2013)
- 분산 시스템의 아버지
- Microsoft Research

## 핵심 개념

### 1. 물리 시계의 불충분성
분산 시스템에서 **완벽히 동기화된 물리 시계는 불가능**:
- 네트워크 지연 변동
- 시계 드리프트(clock drift)
- NTP 정확도 한계 (ms 단위)

→ "이벤트가 먼저 일어났다"는 물리 시간 비교로 판단 불가.

### 2. Happens-Before 관계 (→)
이벤트 $a$가 $b$보다 "먼저 일어났다" ($a \to b$):
1. 같은 프로세스에서 $a$가 $b$보다 먼저
2. $a$가 메시지 송신, $b$가 그 메시지 수신
3. 전이적: $a \to b \land b \to c \implies a \to c$

그 외에는 **동시(concurrent)**: $a \| b$

### 3. Lamport Logical Clock
각 프로세스 $i$는 단조증가 정수 $C_i$ 유지:

```
송신 이벤트:
    C_i = C_i + 1
    message.clock = C_i

수신 이벤트(message m):
    C_i = max(C_i, m.clock) + 1
```

**불변량**: $a \to b \implies C(a) < C(b)$ (역은 성립 X)

### 4. Total Order 보장
같은 $C$ 값에 대해 프로세스 ID로 tie-break:
$$a \Rightarrow b \iff (C(a), i) < (C(b), j)$$
→ 완전 순서화(total order) 달성.

### 5. 인과적 순서 (Causal Order)
Lamport clock은 **인과 순서를 과소근사**:
- $a \to b \implies C(a) < C(b)$ ✅
- $C(a) < C(b) \not\implies a \to b$ ❌

정확한 인과 추적은 **vector clock**(Mattern 1989, Fidge 1988) 필요.

## 프레임워크 적용

### A2A 메시지 순서화
```python
class A2AEventBus:
    def __init__(self):
        self.lamport_clock = 0

    def publish(self, msg):
        # 송신 시 clock 증가
        self.lamport_clock += 1
        msg.anchor.causal_order = self.lamport_clock

    def receive(self, msg):
        # 수신 시 max + 1
        self.lamport_clock = max(
            self.lamport_clock,
            msg.anchor.causal_order
        ) + 1
```

### Lamport Clock → 시공간 anchor
```python
@dataclass
class SpacetimeAnchor:
    causal_order: int    # Lamport clock
    dt: float            # 물리 시간 경과
    # → ds² = c²·dt² - 0 (같은 노드면 공간항 0)
    # → Lamport clock이 dt 역할 대체 가능
```

## 관련 알고리즘

### Vector Clock (Mattern/Fidge)
각 프로세스가 모든 프로세스의 clock 벡터 유지 → 정확한 인과 추적.

### Hybrid Logical Clock (HLC)
물리 시간 + 논리 clock 결합 (Kulkarni 2014) → Cassandra, CockroachDB 사용.

### Paxos / Raft
Lamport clock 기반 합의 알고리즘. (Lamport 1998, Ongaro 2014)

## 핵심 논문
- Lamport, L. (1978). "Time, Clocks, and the Ordering of Events in a Distributed System". *CACM* 21(7): 558-565.
  - 인용 30,000+ 회, 분산 시스템 최고 인용 논문 중 하나

## 프레임워크에서의 역할
> [!important] L2 시공간 앵커의 핵심 구성 요소
> 모든 A2A 메시지는 Lamport clock을 포함하며, 이것이 인과적 순서를 보장한다. 이 순서가 곧 시공간 anchor의 근간.

## 관련 문서
- [[L2 - 물리 암호학 레이어]]
- [[L3 - 소프트웨어 아키텍처 레이어]]
- [[Minkowski - Space and Time]]
- [[00-Home/_index|🏠 Home]]
