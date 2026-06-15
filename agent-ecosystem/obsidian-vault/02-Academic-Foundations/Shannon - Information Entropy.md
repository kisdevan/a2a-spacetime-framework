---
tags: [academic, information-theory, entropy, shannon]
layer: L5
---

# 📊 Shannon - Information Entropy (1948)

> [!quote] 핵심 정의
> *"정보는 놀라움의 양이다. 예측 가능한 것은 정보가 없다."*

## 저자
- **Claude E. Shannon** (1916-2001)
- "정보이론의 아버지"
- MIT / Bell Labs
- Turing Award급 공헌 (IEEE Shannon Award가 그의 이름)

## 핵심 개념

### 1. Shannon 엔트로피
이산 확률 변수 $X$의 불확실성:
$$H(X) = -\sum_i p(x_i) \log_2 p(x_i) \quad [\text{bits}]$$

- 균등분포: 최대 엔트로피 $\log_2 N$
- 결정적: 엔트로피 0
- 단위: bits (이진), nats (자연로그)

### 2. 정보 = 놀라움 (Surprisal)
개별 사건의 정보량:
$$I(x) = -\log_2 p(x)$$

- 자주 일어나는 일 (p=0.9): $I \approx 0.15$ bits (놀라움 적음)
- 드문 일 (p=0.01): $I \approx 6.64$ bits (놀라움 큼)
- 확정적 (p=1.0): $I = 0$ bits

### 3. 정보 = 엔트로피 감소
관측 $X$ 후 불확실성 감소:
$$\Delta H = H(X)_{\text{prior}} - H(X|Y)_{\text{posterior}}$$

### 4. 채널 용량 (Channel Capacity)
$$C = B \log_2 \left(1 + \frac{S}{N}\right)$$
- $B$: 대역폭 (Hz)
- $S/N$: 신호 대 잡음비
- Shannon-Hartley 정리: 노이즈 채널에서도 오류 없는 통신 가능 (rate < $C$)

### 5. 데이터 압축 한계
**Shannon-Fano coding** → Huffman coding:
- 평균 길이 ≥ $H(X)$
- 이보다 더 압축 불가 (정보량 한계)

## 프레임워크 적용

### PoHP 엔트로피 점수 (L5)
```python
import numpy as np

def entropy_score(bio_features) -> float:
    """생체 패턴의 Shannon 엔트로피 계산"""
    p = np.histogram(bio_features, bins=64, density=True)[0]
    p = p[p > 0]  # 0인 항 제외
    return -np.sum(p * np.log2(p))

# 정상 인간 심박 변화: 0.5~0.8 bits/sample
# 합성 데이터 (GAN): < 0.3 (패턴 반복)
# 무작위 봇: > 0.95 (구조 없음)
```

### 열역학 vs 정보 엔트로피
- **Boltzmann**: $S = k_B \ln W$
- **Shannon**: $H = -\sum p \log p$
- **Jaynes** (1957): 통일 — Maximum Entropy Principle

→ 인간 생체 신호 = 열역학적 엔트로피 발생 + 정보 엔트로피 측정 가능.

### Axiom A5 정량화
> [!important] 인간 불가결성 정량화
> 인간이 없을 때 시스템의 엔트로피:
> $$H_{\text{system}}(t) \to H_{\max} \cdot (1 - e^{-t/\tau})$$
> → 시간이 지나면 엔트로피 포화, "정체성 붕괴" (model collapse).
> 인간 PoHP 주입 시:
> $$H_{\text{system}}(t) \approx H_{\text{human}} + \text{const}$$
> → 열린 계(open system), 생명 유지.

## 정보이론의 핵심 정리

### Shannon의 3대 정리
1. **무손실 압축 (Source Coding)**: $L \geq H(X)$
2. **채널 코딩**: 전송율 $R < C$이면 오류 0으로 가능
3. **율-왜곡 (Rate-Distortion)**: 손실 압축 한계

### 상호 정보량 (Mutual Information)
$$I(X; Y) = H(X) - H(X|Y) = H(Y) - H(Y|X)$$
두 변수가 얼마나 "연관"되었는지. → PoHP와 human liveness의 상호 정보량이 높아야 진품.

## 관련 문헌
- Shannon, C. E. (1948). "A Mathematical Theory of Communication". *Bell System Technical Journal* 27: 379-423.
- Cover, T. M. & Thomas, J. A. (2006). *Elements of Information Theory*, 2nd ed. Wiley.
- Jaynes, E. T. (1957). "Information Theory and Statistical Mechanics". *Physical Review*.

## 역사적 의미
- 1948년 논문 한 편이 디지털 시대의 수학적 기반을 닦음
- 비트(bit)라는 용어 최초 사용 (Tukey 제안)
- 모든 통신, 압축, 암호의 이론적 한계 정립

## 관련 문서
- [[L5 - 궁극의 앵커 레이어]]
- [[공자 - 논어 仁 사상]] (엔트로피와 仁의 만남)
- [[00-Home/_index|🏠 Home]]
