---
tags: [academic, ml-verification, zkml, opml, cryptography]
layer: L2
---

# 🔐 zkML & OpML - ML 추론 무결성 검증

> [!quote] 핵심 문제
> *"이 LLM 출력이 정말 70B 모델에서 나온 것인지, 공격자가 만든 가짜인지 어떻게 증명할 것인가?"*

## 배경: ML 검증의 어려움

| 문제 | 설명 |
|------|------|
| **모델 크기** | GPT-4 추론 one-shot: T초, 메모리 GB |
| **검증 비용** | Full re-run: 10x 비용 |
| **부동소수 오차** | GPU/FPGA마다 미세 차이 |
| **비결정론** | dropout, batch 순서 등 |
| **비대칭성** | 생성 싸, 검증 비싸 → 공격자 유리 |

## zkML (Zero-Knowledge ML)

### 정의
추론 과정을 **zk-SNARK** 회로로 컴파일하여:
- 모델 가중치 $W$ 비공개
- 입력 $x$ 비공개
- 출력 $y$ + 증명 $\pi$ 공개
- 검증자: $\text{verify}(W_{\text{hash}}, x_{\text{hash}}, y, \pi)$

### 주요 프로젝트
| 프로젝트 | 특징 |
|----------|------|
| **EZKL** | PyTorch → Halo2 회로 |
| **Daniel Kang et al.** (2022) | ImageNet 증명 (첫 대규모 zkML) |
| **Modulus Labs** | RockChamber / ZKML |
| **Worldcoin** | Proof of Personhood with zkML |

### 단계
1. 모델을 ONNX / TorchScript로 변환
2. 회로 컴파일 (Halo2, Plonky2, Noir)
3. witness 생성
4. zk-SNARK 증명 생성 (회로당 비용 증가)
5. 온체인 또는 P2P 검증

### 장단점
- ✅ 모델 비공개 (프라이버시)
- ✅ 영지식 (입력 숨김)
- ✅ 간결한 증명 (O(1) 검증)
- ❌ **증명 생성 비용**: 현재 모델 크기 제한 (~1M params practical)
- ❌ 회로 설치 복잡

## OpML (Optimistic ML)

### 정의
**낙관적 검증**(Optimistic Rollup 방식)을 ML에 적용:
1. 제출자가 결과 $y$와 bond(담보) 제출
2. 도전 기간(challenge period, 7일) 동안 누구나 re-run 가능
3. 도전 시: 검증자가 온체인에서 step-by-step 증명
4. 오프체인 계산, 온체인 판정 (interactive verification game)

### 주요 프로젝트
- **Ora (ORAPS)**: OpML SDK
- **AIO**: Arbitrum Orbit 위에 구축
- **Cartesi**: Linux VM 기반 검증

### 핵심: Bisection Game (이분 탐색 게임)
```
검증자: "이 결과 틀렸어"
   │
   ├─ 단계 1: 양측이 T 스텝의 결과 제출
   ├─ 단계 2: 처음 다른 스텝을 이분 탐색으로 찾기
   ├─ 단계 3: 최종 한 스텝만 온체인 검증 (저렴)
   │
   └─ 틀린 측의 담보 몰수
```

### 장단점
- ✅ 증명 생성 비용 거의 0 (오프체인)
- ✅ 큰 모델 가능 (LLM급)
- ✅ 도전자 인센티브 (bond)
- ❌ 지연 (7일 도전 기간)
- ❌ 도전자가 없으면 잘못된 결과 통과 가능

## 비교

| 항목 | zkML | OpML |
|------|------|------|
| **검증** | 즉시 | 7일 후 |
| **모델 크기** | ~1M params | 수십 B 가능 |
| **증명 비용** | 매우 높음 | 낮음 |
| **검증 비용** | O(1) | 도전 시 O(log T) |
| **프라이버시** | 영지식 | X |
| **신뢰 가정** | 수학 | 경제 (bond) |
| **적합 모델** | 작은 ML (이미지 분류) | LLM (GPT급) |

## 프레임워크 적용: PoTG

### L2 - 결합 전략
```
[추론 요청]
   │
   ├─ 모델 크기 < 1M params ──> zkML 증명
   │
   └─ 모델 크기 ≥ 1M params ──> OpML (7일 도전)
```

### 현실적 MVP
- MVP: 시뮬레이션 (단순 hash 기반)
- Phase 2: [[Ritual Infernet]] 또는 [[Ora SDK OpML]] 연동
- Phase 3: 자체 회로 컴파일러 (EZKL fork)

## 학술 기반
- Kang, D., Hashimoto, T., Stoica, I., Sun, Y., et al. (2022). "Scaling up Proof of Sampling for Fundamental ML Inference". *NeurIPS Workshop*. [첫 zkML 실증]
-bunz, B., Fisch, B., & Szepieniec, A. (2020). "Transparent SNARKs from DARK Compilersers". *EUROCRYPT*.
- Ora (2024). "OpML: Optimistic Machine Learning on Blockchain". Technical report.
- Teutsch, J. & Buterin, V. (2019). "A scalable verification solution for blockchains". *Truebit* (OpML 원류).

## 한계 및 도전
- **부동소수**: zk 회로는 정수/유리수만 → fixed-point 근사 필요
- **비선형성**: ReLU, softmax를 회로로 표현하는 비용 큼
- **랜덤성**: dropout, sampling의 결정론화
- **거대 모델**: GPT-4급은 아직 양쪽 모두 미흡

## 관련 문서
- [[L2 - 물리 암호학 레이어]]
- [[VDF - Verifiable Delay Functions]]
- [[03-Tech-Stack/_index|⚙️ 기술 스택]]
- [[00-Home/_index|🏠 Home]]
