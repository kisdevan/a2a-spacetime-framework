---
tags: [academic, cryptography, vdf, delay-function]
layer: L2
---

# ⏳ VDF - Verifiable Delay Functions

> [!quote] 핵심 특성
> *"순차적 연산은 T 스텝 요구하지만, 증명은 O(log T)로 검증된다."*

## 정의
VDF $f: X \to (Y, \pi)$는 다음 3성질을 만족:
1. **Sequential**: $f(x)$ 계산은 $T$회 순차 연산 필요 (병렬화 불가)
2. **Efficiently verifiable**: $(x, y, \pi)$ 검증은 polylog($T$)
3. **Unique**: 각 $x$에 대해 유일한 $y$ (다른 $y$에 대한 유효 증명 X)

## 핵심 알고리즘

### 1. Wesolowski VDF (2018)
- 유한체 위에서의 **반복적 멱승**(repeated squaring)
- $y = x^{2^T} \mod p$
- 증명: $q = \lfloor 2^T / r \rfloor$, $\pi = x^q$
- 검증: $x^{2^T} = \pi^r \cdot y$

### 2. Pietrzak VDF (2019)
- 재귀적 증명: 절반씩 나누며 검증
- $O(\log T)$ 크기 증명
- Wesolowski보다 증명은 크지만, 계산 단순

### 3. T-갱 알고리즘
- RSA 그룹 ($Z_N^*$): $N = p \cdot q$ (알려진 factorization)
- 클래스 그룹 (imaginary quadratic class group): N 불필요
- 최신: 타원곡선 기반 (아직 실험적)

## 프레임워크 적용: PoTG

### 연산 시간 증명
```
[에이전트가 T초 연산 주장]
   │
   ├─ challenge: x = H(session_id, agent_did, t_start)
   ├─ compute: y = VDF(x, T)
   ├─ proof: π
   │
   └─ 제출: (y, π) → 검증자

[검증자]
   │
   ├─ verify(x, y, π, T) ───> bool (빠름: O(log T))
   │
   └─ 통과 → PoTG 발급
```

### 왜 병렬화가 안 되는가?
VDF의 본질:
- 각 스텝은 이전 스텝의 출력에 의존
- $x_{i+1} = x_i^2 \mod p$
- 1000개 GPU를 동원해도 T스텝 시간 단축 불가

→ **시간 = 물리적 비용** 위조 불가.

## 비교: VDF vs PoW vs PoS

| 항목 | PoW (Bitcoin) | PoS (Ethereum) | VDF |
|------|---------------|----------------|-----|
| 비용 형태 | 전력 | 예치 | 시간 |
| 병렬화 | 부분 가능 | X | **불가능** |
| 검증 | 해시 재계산 | 서명 | 영지식 |
| 우회 | 더 빠른 ASIC | 더 많은 돈 | **불가능** |
| 용도 | 합의 | 합의 | **무작위성, 지연** |

## 핵심 응용

### 1. 무작위성 생성 (Randomness Beacon)
- VDF를 public entropy source로 사용
- Ethereum 2.0: RANDAO + VDF (제안)
- 공격자가 결과를 예측하거나 조작 불가

### 2. 검색 저항 (Front-running Resistance)
- DeFi MEV 방어
- 주문 공개 전 T초 지연 강제

### 3. 우리 프레임워크: PoTG (L2)
```
session (2h+) ──> VDF challenge ──> (y, π)
                                     │
                                     └─ 시공간 anchor 발급
                                        (dt ≥ T 강제)
```

## 핵심 문헌
- Boneh, D., Bonneau, J., Bünz, B., & Fuchsbauer, G. (2018). "Verifiable Delay Functions". *CRYPTO 2018*.
- Wesolowski, B. (2019). "Efficient Verifiable Delay Functions". *EUROCRYPT 2019*.
- Pietrzak, K. (2019). "Simple Verifiable Delay Functions". *TCC 2019*.

## 구현체
- **Chia Network**: 클래스 그룹 기반 (prod)
- **Ethereum Foundation VDF**: 연구 중 (2024)
- **Solana**: leader schedule에 사용 (변형)
- **Filecoin**: Proof of Spacetime에 통합

## 한계
- **Trusted setup**: RSA 그룹 사용 시 N 생성 신뢰 필요
- **ASIC 우회**: 극단적 하드웨어로 약간 단축 가능 (granularity 한계)
- **계산량**: T 스텝은 항상 물리적 시간 요구

## 관련 문서
- [[L2 - 물리 암호학 레이어]]
- [[zkML & OpML]]
- [[00-Home/_index|🏠 Home]]
