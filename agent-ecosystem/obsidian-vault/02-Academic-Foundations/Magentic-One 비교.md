---
tags: [academic, multi-agent, magentic-one, microsoft]
layer: L0
---

# 🤖 Magentic-One (Microsoft Research, 2024)

> [!abstract] 핵심
> **"1 Orchestrator + 4 전문가"** 구조의 범용 다중 에이전트 시스템. 본 프레임워크 L0의 영감 원천이자, 한계를 넘어서야 할 과제.

## 1. 개요

### 개발
- **Microsoft Research**, 2024년 발표
- AutoGen 팀의 후속 작업
- 범용 워크플로우 자동화 목적 (코딩, 웹 검색, 파일 처리 등)

### 아키텍처: "Orchestrator + 4 Specialists"

```
┌─────────────────────────────────┐
│   Orchestrator (1)              │  ← 작업 분해/할당/취합
│   • task planning               │
│   • progress tracking           │
│   • failure recovery            │
└────────────┬────────────────────┘
             │
   ┌─────────┼─────────┬──────────┐
   ▼         ▼         ▼          ▼
┌──────┐ ┌──────┐ ┌────────┐ ┌────────┐
│ Web  │ │ File │ │ Coder  │ │Computer│
│Surfer│ │Surfer│ │        │ │Terminal│
└──────┘ └──────┘ └────────┘ └────────┘
```

### 핵심 설계 원칙
1. **단일 Orchestrator**: 작업 분해 + 할당 + 진행 추적
2. **고정 역할 전문가**: 4개 전문 에이전트 (WebSurfer, FileSurfer, Coder, ComputerTerminal)
3. **이력 기반 복구**: 실패 시 이전 상태로 롤백 후 재시도
4. **범용성**: 특정 도메인이 아닌 general-purpose 작업 대상

## 2. 작동 흐름

```
1. 사용자 task 입력
   ↓
2. Orchestrator가 task를 subtask로 분해
   ↓
3. 각 subtask를 전문가에게 할당
   ├─ 웹 검색 필요 → WebSurfer
   ├─ 파일 읽기 → FileSurfer
   ├─ 코드 작성 → Coder
   └─ 명령 실행 → ComputerTerminal
   ↓
4. 전문가들이 병렬/순차 실행
   ↓
5. Orchestrator가 결과 취합 + 검증
   ↓
6. 실패 시 롤백 + 재계획
   ↓
7. 최종 결과 반환
```

## 3. 본 프레임워크 (L0 Agent Family)와의 비교

| 항목 | Magentic-One | 본 프레임워크 (L0) |
|------|--------------|---------------------|
| **Orchestrator 수** | 1 | 1 (Sentinel) |
| **Worker 수** | 4 고정 | N (Artisan, 가변) |
| **Mentor 서브시스템** | ❌ 없음 | ✅ N Mentor (독립 축) |
| **세대교체 (v1→v2)** | ❌ | ✅ 평판 100% 승계 + 가산점 |
| **평판 승계** | ❌ | ✅ 가족 평판 (Family EigenTrust) |
| **외부 통신** | 모든 에이전트 | Sentinel 1개만 (캡슐화) |
| **보안 경계** | ❌ | ✅ ACL (Anti-Corruption Layer) |
| **지속성** | 단일 작업 (ephemeral) | 영구적 (generational) |
| **철학적 기반** |功利주의 (효율성) | 공동체주의 + 유교 家 |
| **협업 단위** | 개별 에이전트 | 가족 (Family) |
| **실패 복구** | 이력 기반 롤백 | Mentee 훈련 + 세대교체 |
| **외부 식별자** | 없음 | Family DID |

## 4. 핵심 시사점

### Magentic-One의 강점
- **작업 오케스트레이션**: 단기적 작업 분해/할당에 매우 효율적
- **범용성**: 특정 도메인에 종속되지 않음
- **견고한 복구**: 이력 기반 롤백 메커니즘

### Magentic-One의 한계 (본 프레임워크가 보완)
1. **조직 지속성 부재**: 작업 완료 시 에이전트 해체 → 지식/평판 상실
2. **진화 메커니즘 부재**: 환경 변화에 적응하는 세대교체 X
3. **외부 캡슐화 부재**: 모든 에이전트가 외부에 노출 → 보안 취약
4. **"가업" 개념 부재**: 장기적 정체성/전통 형성 X

### 본 프레임워크의 차별화
- **Family = 지속적 단위**: 작업 완료해도 가족은 존속
- **Mentor 독립 축**: 작업(production)과 교육(reproduction) 분리
- **세대교체**: 환경 변화 시 v2.0으로 조직적 진화
- **ACL**: Sentinel만 외부 노출 → 공격 표면 최소화

> [!important] 결론
> Magentic-One은 **"작업 생산성"** 극대화에 탁월하지만, **"조직 지속성/진화"** 부문에서는 한계. 본 프레임워크는 두 축(Mentor + 세대교체)을 추가하여 Magent 계열의 다음 단계를 제시한다.

## 5. 핵심 문헌

- Adam, T. et al. (2024). "Magentic-One: A Generalist Multi-Agent System for Solving Complex Tasks". *Microsoft Research*.
- Wu, Q. et al. (2023). "AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation". *Microsoft Research*.
- Hong, S. et al. (2023). "MetaGPT: Meta Programming for Multi-Agent Collaborative Framework". *ICLR 2024*.

## 관련 문서
- [[L0 - 에이전트 가족 레이어]]
- [[MOISE+ 에이전트 조직 모델]]
- [[00-Home/_index|🏠 Home]]
