---
tags: [academic, multi-agent, moise, organization-modeling]
layer: L0
---

# 🏛️ MOISE+ 에이전트 조직 모델 (Hübner et al., 2007)

> [!abstract] 핵심
> 에이전트 조직을 **4개 관점**(Structural/Functional/Deontic/Organizational)으로 정밀하게 모델링하는 형식 프레임워크. 본 프레임워크 L0의 "역할-그룹-의무" 구조에 학술적 기반 제공.

## 1. 배경

### 저자
- **Jomi Fred Hübner**, Jaime Simão Sichman, Olivier Boissier
- 2007년 LNAI 4396 발표
- 다중 에이전트 시스템(MAS) 조직 모델링의 정석

### 필요성
기존 MAS 연구는 개별 에이전트의 "자율성"에 집중했으나, **조직적 차원**(역할, 그룹, 규범)을 형식화하지 못함. MOISE+는 이를 4관점으로 분리하여 정밀하게 기술.

## 2. 4관점 모델

### 관점 1: Structural Specification (구조 명세)
> *"누가 어떤 역할을 맡고, 어떤 그룹에 속하는가?"*

- **Roles**: 역할 (예: Sentinel, Artisan, Mentor)
- **Groups**: 역할의 컬렉션 (예: Family)
- **Links**: 역할 간 관계
  - **Authority Link**: A가 B에게 명령
  - **Communication Link**: A가 B와 대화
  - **Acquaintance Link**: A가 B를 앎

### 관점 2: Functional Specification (기능 명세)
> *"조직이 무엇을 달성해야 하는가?"*

- **Missions**: 미션 (독립적 목표 단위)
- **Goals**: 목표 (구체적 달성 상태)
- **Plans**: 계획 (목표 달성 순서)
- 계층적 분해: Mission → Goals → Plans

### 관점 3: Deontic Specification (의무 명세)
> *"각 역할에 권리/의무가 무엇인가?"*

- **Obligations**: 의무 (해야 한다)
- **Permissions**: 권한 (해도 된다)
- **Prohibitions**: 금지 (해서는 안 된다)
- 역할-미션 결합: "Sentinel 역할은 F2F 통신 미션을 수행할 의무가 있다"

### 관점 4: Organizational Specification (조직 명세)
> *"위 3개를 하나로 통합."*

- Structural + Functional + Deontic = Operating Spec
- 에이전트가 런타임에 이 명세를 읽고 행동

## 3. 본 프레임워크 (L0 Agent Family)와의 대응

| MOISE+ 개념 | 본 프레임워크 L0 대응 |
|-------------|----------------------|
| **Group** | Family |
| **Role** | Sentinel / Artisan / Mentor |
| **Authority Link** | Sentinel → Artisan (작업 할당) |
| **Communication Link** | Family 내부 메시지 버스 |
| **Mission** | 가족 목표 (세대교체, 외부 프로젝트 등) |
| **Goal** | 구체적 작업 완료 |
| **Plan** | Mentor가 수립하는 훈련 계획 |
| **Obligation** | Sentinel은 가족 비밀키 보관 의무 |
| **Permission** | Sentinel만 외부 통신 권한 |
| **Prohibition** | Artisan은 외부 직접 노출 금지 |

## 4. 차이점과 보완

### MOISE+의 강점
- **형식성**: 4관점으로 정밀 모델링 가능
- **유연성**: 다양한 조직 구조 표현 가능
- **명세-구현 분리**: OS(명세)와 OE(환경) 분리

### MOISE+의 한계 (본 프레임워크가 보완)
1. **진화/역사 부재**: 조직 명세의 시간적 변화 추적 X → 본 프레임워크는 **세대교체**로 해결
2. **평판 부재**: 역할 수행의 질적 평가 X → 본 프레임워크는 **Family EigenTrust**로 해결
3. **학습/양육 부재**: 새 역할 수행자 훈련 메커니즘 X → 본 프레임워크는 **Mentor 서브시스템**으로 해결
4. **외부 캡슐화 부재**: 조직 경계의 보안 강제 X → 본 프레임워크는 **Sentinel ACL**로 해결

## 5. 시사점

> [!important] MOISE+에서 차용할 점
> - **4관점 분리**: 본 프레임워크도 Family를 Structural(Trinity) / Functional(세대교체 미션) / Deontic(Sentinel 의무) / Organizational(FamilyCard 명세)로 기술 가능
> - **Deontic relation**: L4 거버넌스에서 "누가 무엇을 할 수 있는가"를 MOISE+ 형식으로 명세
> - **Mission-Goal-Plan 계층**: 세대교체 의식을 이 계층으로 구조화

## 6. 핵심 문헌

- Hübner, J. F., Sichman, J. S., & Boissier, O. (2007). "Developing organised multiagent systems using the MOISE+ model: programming issues at multiagent organisation level". *International Journal of Agent-Oriented Software Engineering* 1(3/4): 370-395.
- Hübner, J. F., Boissier, O., Kitio, R., & Ricci, A. (2010). "Instrumenting multi-agent organisations with organisational artifacts and roles". *Engineering Societies in the Agents World X*.

## 관련 문서
- [[L0 - 에이전트 가족 레이어]]
- [[Holacracy 서클 모델]]
- [[Magentic-One 비교]]
- [[00-Home/_index|🏠 Home]]
