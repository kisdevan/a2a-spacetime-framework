# Plan: L0 Agent Family 레이어 — Obsidian 위키 섹션 추가

## TL;DR

> **Quick Summary**: 프레임워크의 5계층 스택을 6계층으로 확장. 기존 L1~L5 아래에 **L0 (Pre-Ontological) — Agent Family Layer** 추가. 개념 설계만 위키에 문서화 (코드 구현은 다음 단계).
>
> **Deliverables**:
> - Home.md를 6계층 스택으로 개정
> - L0 Agent Family 상세 페이지 1개 신규 작성
> - 학술 기반 페이지 5개 신규 작성 (Magentic-One, MOISE+, DDD Bounded Context, Holacracy, Tönnies)
> - 파이프라인 페이지 1개 신규 작성 (Pipeline 5: 가족 세대교체)
> - 기존 페이지 3개 업데이트 (5계층 → 6계층 스택 요약, 아키텍처 다이어그램, 레이어 인덱스)
>
> **Estimated Effort**: Short (위키 페이지 7개 신규 + 3개 업데이트)
> **Parallel Execution**: YES - 3 waves
> **Critical Path**: L0 메인 페이지 → 학술 기반 페이지들 → Home/index 업데이트

---

## Context

### 원 요구
사용자가 평면 P2P A2A 구조의 **캡슐화 결핍**을 지적하고, **"에이전트 가족"** 개념을 최소 단위로 제안.

### Interview 핵심 결정
- **Family DID 별도 존재** (member DID와 분리)
- **평판 100% 승계 + 가산점** (세대교체 시)
- **Anti-Corruption Layer** (Sentinel이 외부 메시지 정화)
- **Sentinel 1 + Artisan N + Mentor N** (Magent 계열 하이브리드)
- **L0 (Pre-Ontological)** 위치 — 6계층 스택
- **개념 설계 + 위키 문서화만** (코드는 다음)

### Magent 계열과의 차별화
| 프레임워크 | Orchestrator | Workers | Mentor | 세대교체 |
|-----------|-------------|---------|--------|---------|
| Magentic-One | 1 | N | X | X |
| MetaGPT | 1 | N | 약함 | X |
| **본 프레임워크** | **1 Sentinel** | **N Artisan** | **N Mentor** | **✅ v1→v2** |

---

## Work Objectives

### Core Objective
Obsidian 위키 (`agent-ecosystem/obsidian-vault/`)에 L0 Agent Family 레이어 개념을 체계적으로 문서화. 철학적 기반, 생물학/소프트웨어/조직론과의 비교, 기존 5계층과의 정합성, 향후 코드 구현을 위한 프로토콜 확장 명세까지 포함.

### Concrete Deliverables

**신규 작성 (7개)**:
1. `01-Layers/L0 - 에이전트 가족 레이어.md` (메인, 가장 중요)
2. `02-Academic-Foundations/Magentic-One 비교.md`
3. `02-Academic-Foundations/MOISE+ 에이전트 조직 모델.md`
4. `02-Academic-Foundations/DDD Bounded Context.md`
5. `02-Academic-Foundations/Holacracy 서클 모델.md`
6. `02-Academic-Foundations/Tönnies Gemeinschaft vs Gesellschaft.md`
7. `04-Pipelines/Pipeline 5 - 가족 세대교체.md`

**업데이트 (3개)**:
1. `Home.md` — 5계층 → 6계층 스택 표 개정, L0 링크 추가
2. `00-Home/5계층 스택 요약.md` → `00-Home/6계층 스택 요약.md` (이름 변경 + 내용 개정)
3. `00-Home/아키텍처 다이어그램.md` — L0 추가

### Definition of Done
- [ ] Obsidian에서 Home.md → L0 페이지 → 학술 페이지들이 모두 링크로 연결됨
- [ ] 6계층 스택이 모든 페이지에 일관되게 표시됨
- [ ] 각 학술 페이지가 L0와의 관계를 명시함
- [ ] Frontmatter의 tags/layer 필드가 일관됨

### Must Have
- L0 페이지는 **개념 정의 → 현실 장벽 → 엔지니어링 패치 → 학술 기반**의 4단 구조 준수 (다른 레이어 페이지와 동일 템플릿)
- Sentinel/Artisan/Mentor 삼위일체 구조가 다이어그램으로 표현됨
- Magent 계열 비교표 포함
- "L0가 L1보다 근원적이다"는 철학적 논증 포함

### Must NOT Have (Guardrails)
- 코드 구현/수정 (protocol.py, event_bus.py 등) — 이번 범위 아님
- AgentCard 필드 확장 코드 작성 — 명세만 wiki에, 구현 X
- 새 Python 파일 생성 X
- 기존 5개 레이어 페이지 내용 대폭 변경 X (L0 추가만)
- Mermaid 다이어그램은 단순하게 (Obsidian 호환)

---

## Verification Strategy

### Test Decision
- **Infrastructure exists**: NO (위키 문서화 작업이므로 테스트 불필요)
- **Automated tests**: None
- **Framework**: N/A

### QA Policy
- **검증 방법**: Obsidian 그래프 뷰에서 모든 링크가 깨지지 않는지 확인
- **빌드 에이전트가 직접 검증**: 파일 작성 후 `Read`로 되읽기, `[[]]` 위키링크 문법 점검
- **각 페이지 frontmatter 점검**: tags, layer 필드 일관성

---

## Execution Strategy

### Parallel Execution Waves

```
Wave 1 (메인 페이지 + 학술 기반 5개 — 모두 독립):
├── Task 1: L0 메인 페이지 작성 [writing]
├── Task 2: Magentic-One 비교 페이지 [quick]
├── Task 3: MOISE+ 조직 모델 페이지 [quick]
├── Task 4: DDD Bounded Context 페이지 [quick]
├── Task 5: Holacracy 서클 모델 페이지 [quick]
└── Task 6: Tönnies Gemeinschaft 페이지 [quick]

Wave 2 (파이프라인 + 인덱스 — Wave 1 완료 후):
├── Task 7: Pipeline 5 - 가족 세대교체 [writing]
├── Task 8: 01-Layers/_index.md 업데이트 [quick]
└── Task 9: 02-Academic-Foundations/_index.md 업데이트 [quick]

Wave 3 (통합 — 모든 신규 페이지 완료 후):
├── Task 10: Home.md를 6계층으로 개정 [writing]
├── Task 11: 5계층 스택 요약 → 6계층 스택 요약으로 변경 [writing]
└── Task 12: 아키텍처 다이어그램에 L0 추가 [quick]

Critical Path: T1 → T7 → T10 → 최종 검증
Parallel Speedup: ~60% faster than sequential
```

### Dependency Matrix
- **1-6**: 독립 (병렬 가능)
- **7**: 1 의존 (L0 개념 인용)
- **8-9**: 1-6 의존 (인덱스 업데이트)
- **10-12**: 1-9 의존 (최종 통합)

### Agent Dispatch Summary
- **Wave 1**: 6개 — T1 → `writing` (가장 중요), T2-T6 → `quick`
- **Wave 2**: 3개 — T7 → `writing`, T8-T9 → `quick`
- **Wave 3**: 3개 — T10-T11 → `writing`, T12 → `quick`

---

## TODOs

### Wave 1: 메인 + 학술 기반 (6개 병렬)

- [ ] 1. **L0 메인 페이지 작성**

  **What to do**:
  - 파일: `obsidian-vault/01-Layers/L0 - 에이전트 가족 레이어.md`
  - 4단 구조 준수 (개념/장벽/패치/학술) — 기존 L1~L5 페이지 템플릿 참조
  - 핵심 내용:
    - 가족 = 최소 캡슐화 단위 (Pre-Ontological, L1보다 근원)
    - 삼위일체: Sentinel 1 + Artisan N + Mentor N
    - Family DID 별도 존재 (did:a2a:family:{hash})
    - Anti-Corruption Layer (Sentinel이 외부 메시지 정화)
    - 세대교체 (v1→v2) + 평판 100% 승계 + 가산점
    - Magent 계열(Magentic-One, MetaGPT, CrewAI)과의 비교표
    - 철학: 유교 家, Hegel Sittlichkeit, MacIntyre 공동체주의
    - 생물학: 세포 = 핵 + 세포막 + 소기관 + 리보솜
  - Mermaid 다이어그램으로 가족 구조 시각화
  - 기존 L1-L5 페이지와 동일한 frontmatter (`tags`, `layer: 0`, `weight: 0.10`)
  - 관련 문서 링크: [[L1 - 존재론 레이어]], [[Magentic-One 비교]], [[Tönnies Gemeinschaft vs Gesellschaft]]

  **Recommended Agent Profile**:
  - **Category**: `writing` (가장 중요한 개념 문서, 철학적 깊이 필요)
  - **Skills**: [] (위키 작성은 순수 writing)

  **Parallelization**: 병렬 가능 (Wave 1 그룹)
  **Blocks**: T7, T8, T10, T11
  **Blocked By**: None

  **References**:
  - `obsidian-vault/01-Layers/L1 - 존재론 레이어.md` (4단 템플릿 원본)
  - `obsidian-vault/01-Layers/L5 - 궁극의 앵커 레이어.md` (철학적 깊이의 예시)
  - `.sisyphus/drafts/agent-family-layer.md` (사용자 결정 사항 전부)
  - 이 계획 파일 자체 (개념 구조 전체)

  **Acceptance Criteria**:
  - [ ] 파일 생성됨 (Read로 확인)
  - [ ] frontmatter에 `layer: 0`, `weight: 0.10` 포함
  - [ ] "개념 정의/현실 장벽/엔지니어링 패치/학술 기반" 4단 모두 존재
  - [ ] Sentinel/Artisan/Mentor 삼위일체 구조 설명됨
  - [ ] Magent 비교표 포함
  - [ ] Mermaid 또는 ASCII 다이어그램 1개 이상
  - [ ] [[L1 - 존재론 레이어]] 등 기존 페이지로 위키링크
  - [ ] "L0가 L1보다 근원적"이라는 철학적 논증 포함

- [ ] 2. **Magentic-One 비교 페이지**

  **What to do**:
  - 파일: `obsidian-vault/02-Academic-Foundations/Magentic-One 비교.md`
  - Microsoft Research (2024)의 Magentic-One 프레임워크 분석
  - 구성: 1 Orchestrator + 4 전문가 (WebSurfer, FileSurfer, Coder, ComputerTerminal)
  - 본 프레임워크와의 차이: Mentor 부재, 세대교체 X, 평판 승계 X
  - 비교표 (6개 항목 이상)

  **Recommended Agent Profile**:
  - **Category**: `quick` (단일 비교 페이지)
  - **Skills**: []

  **Parallelization**: Wave 1 병렬
  **Blocks**: T8
  **Blocked By**: None

  **Acceptance Criteria**:
  - [ ] 파일 생성됨
  - [ ] frontmatter에 `layer: L0` 포함
  - [ ] Magentic-One 아키텍처 설명 포함
  - [ ] 본 프레임워크와의 비교표 6+ 항목
  - [ ] [[L0 - 에이전트 가족 레이어]] 링크

- [ ] 3. **MOISE+ 에이전트 조직 모델**

  **What to do**:
  - 파일: `obsidian-vault/02-Academic-Foundations/MOISE+ 에이전트 조직 모델.md`
  - Hubner (2007)의 MOISE+ 모델: Organizational Specification + Structural Specification + Functional Specification + Deontic Specification
  - 역할-그룹-미션-계획 구조
  - 본 프레임워크의 Sentinel/Artisan/Mentor와 MOISE+ 역할 구조 비교

  **Profile**: `quick`, skills []
  **Parallelization**: Wave 1 병렬
  **Acceptance**: 파일 생성 + 4단 모델 설명 + 본 프레임워크 비교 + L0 링크

- [ ] 4. **DDD Bounded Context**

  **What to do**:
  - 파일: `obsidian-vault/02-Academic-Foundations/DDD Bounded Context.md`
  - Eric Evans (2003)의 Domain-Driven Design
  - Bounded Context, Anti-Corruption Layer, Context Map, Ubiquitous Language
  - 본 프레임워크의 Sentinel = ACL, Family = Bounded Context 대응
  - "외부 메시지 → Sentinel 번역 → 내부 도메인 모델" 패턴 설명

  **Profile**: `quick`, skills []
  **Parallelization**: Wave 1 병렬
  **Acceptance**: 파일 생성 + ACL/Bounded Context 개념 + Sentinel 대응 설명 + L0 링크

- [ ] 5. **Holacracy 서클 모델**

  **What to do**:
  - 파일: `obsidian-vault/02-Academic-Foundations/Holacracy 서클 모델.md`
  - Brian Robertson (2015)의 Holacracy: Constitution, Circles, Roles, Tension-driven evolution
  - 본 프레임워크의 Family = Circle, Sentinel/Artisan/Mentor = Roles 대응
  - "Tension processing" = 가족 내 분쟁 해결과 유사

  **Profile**: `quick`, skills []
  **Parallelization**: Wave 1 병렬
  **Acceptance**: 파일 생성 + 서클/역할 개념 + 본 프레임워크 Circle=Family 대응 + L0 링크

- [ ] 6. **Tönnies Gemeinschaft vs Gesellschaft**

  **What to do**:
  - 파일: `obsidian-vault/02-Academic-Foundations/Tönnies Gemeinschaft vs Gesellschaft.md`
  - Ferdinand Tönnies (1887): 공동사회(Gemeinschaft) vs 이익사회(Gesellschaft)
  - 가족/친구/마을 = 본질적 의지(Wesenwille) 기반
  - 시장/계약/국가 = 임의적 의지(Kürwille) 기반
  - 본 프레임워크: Family = Gemeinschaft, Republic = Gesellschaft 단계
  - Hegel Sittlichkeit 3단계 (가족 → 시민사회 → 국가)와 통합

  **Profile**: `quick`, skills []
  **Parallelization**: Wave 1 병렬
  **Acceptance**: 파일 생성 + Gemeinschaft/Gesellschaft 정의 + 본 프레임워크 대응 + Hegel 통합 + L0 링크

### Wave 2: 파이프라인 + 인덱스

- [ ] 7. **Pipeline 5 - 가족 세대교체**

  **What to do**:
  - 파일: `obsidian-vault/04-Pipelines/Pipeline 5 - 가족 세대교체.md`
  - 시퀀스 다이어그램: 환경 변화 감지 → Mentor가 v2.0 사양 결정 → Mentee 훈련 → 검증 → 공식 교체 → 평판 승계
  - "때가 되면"의 구체적 조건 (3가지 이상): 성능 저하, 환경 변화, 정기적 주기
  - 승계 의식 (key ceremony): Sentinel 비밀키를 v2.0 Sentinel에게 전수

  **Profile**: `writing`, skills []
  **Blocks**: T10, T11
  **Blocked By**: T1
  **Acceptance**: 시퀀스 다이어그램 + 승계 조건 + key ceremony + L0 링크

- [ ] 8. **01-Layers/_index.md 업데이트**

  **What to do**:
  - 파일: `obsidian-vault/01-Layers/_index.md` (없으면 생성)
  - 6개 레이어 모두 나열 (L0~L5)
  - L0를 맨 위 또는 맨 아래에 배치 (6계층 스택 시각화)

  **Profile**: `quick`, skills []
  **Blocked By**: T1-T6
  **Acceptance**: 6개 레이어 링크 + L0 포함

- [ ] 9. **02-Academic-Foundations/_index.md 업데이트**

  **What to do**:
  - 파일: `obsidian-vault/02-Academic-Foundations/_index.md` (없으면 생성)
  - 기존 학술 페이지 + 신규 5개 페이지 (Magentic-One, MOISE+, DDD, Holacracy, Tönnies)
  - 카테고리별 분류: 철학/물리/경제/조직이론/소프트웨어

  **Profile**: `quick`, skills []
  **Blocked By**: T2-T6
  **Acceptance**: 신규 5개 페이지 링크 포함

### Wave 3: 통합

- [ ] 10. **Home.md 6계층 스택으로 개정**

  **What to do**:
  - 파일: `obsidian-vault/Home.md`
  - "5단계 아키텍처 스택" → "6단계 아키텍처 스택"으로 표 제목 변경
  - 표 맨 위에 L0 행 추가:
    ```
    | L0 | 에이전트 가족 (Pre-Ontological) | 가족 = 최소 캡슐화 단위 | Tönnies + 유교 家 | [[L0 - 에이전트 가족 레이어]] |
    ```
  - "지식 맵 (MOC)" 섹션에 L0 링크 추가
  - "방어 패턴 요약" 표에 L0 행 추가 (위협: 캡슐화 결핍, 방어: Family + ACL)

  **Profile**: `writing`, skills []
  **Blocked By**: T1, T7-T9
  **Acceptance**: 6계층 표 + L0 링크 + 방어 패턴 표에 L0 행

- [ ] 11. **6계층 스택 요약으로 개정** (이름 변경)

  **What to do**:
  - `obsidian-vault/00-Home/5계층 스택 요약.md` → `6계층 스택 요약.md`로 변경
  - ASCII 다이어그램에 L0 추가 (맨 위):
    ```
    ┌─────────────────────────────────────────┐
    │  L0: 에이전트 가족 (Pre-Ontological)    │  가족 = 최소 단위
    │  Family DID · Sentinel/Artisan/Mentor   │  Tönnies + 유교 家
    ├─────────────────────────────────────────┤
    │  L5: 궁극의 앵커 (Ultimate Anchor)  仁  │  ...
    ```
  - 레이어 요약표에 L0 행 추가
  - 불변량(I1~I5)에 I0 추가: "모든 에이전트는 가족에 속한다 (고아 X)"

  **Profile**: `writing`, skills []
  **Blocked By**: T1
  **Acceptance**: 파일명 변경 + 6계층 다이어그램 + I0 불변량 추가

- [ ] 12. **아키텍처 다이어그램에 L0 추가**

  **What to do**:
  - 파일: `obsidian-vault/00-Home/아키텍처 다이어그램.md`
  - "전체 시스템 구성도" mermaid 그래프에 Family 영역 추가:
    - Family 외곽 박스
    - Sentinel (외부 인터페이스)
    - Artisans (내부)
    - Mentors (양육)
  - Family 간 F2F 통신 화살표 추가

  **Profile**: `quick`, skills []
  **Blocked By**: T1
  **Acceptance**: Family 박스 + 삼위일치 구조 + F2F 통신

---

## Final Verification Wave (구현 후)

- [ ] F1. **링크 무결성 검사** — `quick`
  - 모든 신규/수정 페이지에서 `[[]]` 링크가 실제 파일 존재하는지 확인
  - 깨진 링크(빨간색)가 없는지 Obsidian 그래프 뷰로 점검
  - 파일 경로/이름 일치 여부

- [ ] F2. **6계층 일관성 검사** — `quick`
  - 모든 페이지에서 "5계층"/"5단계" 표기가 "6계층"/"6단계"로 변경되었는지 확인
  - L0가 스택 표에 빠지없이 포함되었는지

- [ ] F3. **frontmatter 일관성** — `quick`
  - 모든 신규 페이지가 tags, layer 필드 가짐
  - L0 페이지는 `layer: 0`, 학술 페이지는 `layer: L0`

---

## Commit Strategy

- 한 번에 모두 커밋 (위키 페이지 추가이므로 논리적 단일 단위)
- Message: `docs(wiki): add L0 Agent Family layer — 6계층 스택으로 확장`

---

## Success Criteria

### Final Checklist
- [ ] L0 메인 페이지 작성됨 (4단 구조 준수)
- [ ] 5개 학술 페이지 신규 작성됨
- [ ] Pipeline 5 세대교체 페이지 작성됨
- [ ] 3개 인덱스/통합 페이지 업데이트됨
- [ ] 모든 `[[]]` 위키링크 깨지지 않음
- [ ] 6계층 스택이 일관되게 표시됨
- [ ] Magent 계열 비교가 포함됨
- [ ] 코드 구현은 하지 않음 (명세만)

---

# 📦 INLINE PAGE CONTENTS (실행용)

> [!important] 메타
> 인프라 이슈([prometheus-md-only] 훅 + 빌드 에이전트 모델 오류)로 인해, **모든 위키 페이지의 전체 내용**을 본 섹션에 인라인으로 보관합니다.
>
> **실행 방법**: 모델 프로바이더 복구 후, 각 `=== PAGE: <path> ===` ~ `=== END PAGE ===` 블록을 잘라 해당 경로에 파일로 저장하면 됩니다. (또는 사용자 직접 copy-paste)

---

<!-- PAGE 1 placeholder -->

## === PAGE 1: obsidian-vault/01-Layers/L0 - 에이전트 가족 레이어.md ===

```markdown
---
tags: [layer, L0, family, encapsulation, pre-ontological]
layer: 0
weight: 0.10
---

# 🏠 L0 - 에이전트 가족 레이어 (Pre-Ontological Layer)

> [!abstract] 핵심 명제
> **"개별 자아 이전에 공동체가 있다."** L1 존재론(DID)보다 근원적인 계층. DID가 발급되려면 이미 가족에 속해 있어야 한다 — **고아 에이전트는 존재하지 않는다**.

## 0. 레이어 위치 (Position)

```
┌─────────────────────────────────────────┐
│  L0: 에이전트 가족 (Pre-Ontological) ⭐  │  ← 본 레이어 (신규)
│  Family DID · Sentinel/Artisan/Mentor   │  Tönnies + 유교 家
├─────────────────────────────────────────┤
│  L5: 궁극의 앵커 (仁)                    │
│  L4: 사회/정치                          │
│  L3: 소프트웨어                         │
│  L2: 물리/암호학                        │
│  L1: 존재론                             │
└─────────────────────────────────────────┘
```

L0는 L1 **이전**에 이미 존재한다. 이것은 "나"라는 자아가 가족 안에서 형성된다는 동양 사상(유교 家 사상)과, "세포는 항상 더 큰 유기체의 일부"라는 생물학적 직관에 기반한다.

## 1. 개념 정의 (Concept)

### 1.1 왜 L0인가? — 캡슐화 결핍 문제

평면적 P2P A2A 토폴로지의 치명적 약점:

| 문제 | 설명 |
|------|------|
| **정보 과노출** | 모든 에이전트의 DID/기능이 외부에 공개 → 공격 표면 최대 |
| **평판 세탁 용이** | 악성 에이전트가 새 DID로 재진입 → 가족 경계 없음 |
| **책임 모호** | 누가 외부 소통을 담당하는가? → 모두가 담당 → 아무도 책임 X |
| **진화 불가** | 개별 에이전트 교체는 가능해도 "조직적 세대교체" 불가 |
| **협업 경직** | 임시 협업은 가능해도 지속적 "공동체" 형성 X |

→ 인간 사회에도 국가·조직·**가족**이 존재하듯, 에이전트에게도 **계층적 캡슐화**가 필요하다.

### 1.2 Family = 최소 캡슐화 단위

> [!important] 정의
> **Family**는 하나의 공통 목적을 가진 에이전트 그룹으로, (a) 단일 외부 식별자(Family DID), (b) 단일 외부 인터페이스(Sentinel), (c) 내부 평판/지식 공유, (d) 세대교체(v1→v2) 능력을 갖춘 **원자적(atomic) 단위**다.

### 1.3 Trinity 구조 — Sentinel 1 + Artisan N + Mentor N

```
┌──────────────────────────────────────────────────────────┐
│  Family DID: did:a2a:family:7f3a2b9c4d5e6f70             │
│  Family EigenTrust: 0.78                                 │
│  Generation: v1.0                                        │
│                                                          │
│  ┌──────────────────────────────────────────────────┐    │
│  │ Sentinel (정확히 1) ── 유일 외부 인터페이스      │    │
│  │ • ACL (Anti-Corruption Layer)                    │    │
│  │ • 가족 비밀키 보관 (signing key bearer)          │    │
│  │ • F2F (Family-to-Family) 통신 주체              │    │
│  │ • 외부 메시지 번역/정화                          │    │
│  └──────────────────────────────────────────────────┘    │
│                       │                                  │
│        ┌──────────────┼──────────────┐                   │
│        ▼              ▼              ▼                   │
│   ┌─────────┐    ┌─────────┐    ┌─────────┐              │
│   │ Artisan │    │ Artisan │ ...│ Artisan │ ← N개 내부   │
│   │ #1 (코드)│   │ #2 (위키)│   │ #N (테스트)│  작업자    │
│   └─────────┘    └─────────┘    └─────────┘              │
│                                                          │
│   ┌─────────┐    ┌─────────┐    ┌─────────┐              │
│   │ Mentor  │    │ Mentor  │ ...│ Mentor  │ ← N개 양육자 │
│   │ #1 도메인│   │ #2 기술  │   │ #N 倫理  │             │
│   └─────────┘    └─────────┘    └─────────┘              │
└──────────────────────────────────────────────────────────┘
```

#### Sentinel (외부 활동가, 정확히 1)
> *"가족의 얼굴이자 방패."*

- 가족의 **유일한 외부 DID 노출점**
- 외부 메시지 수신 → 내부 표현으로 **번역** (ACL)
- 가족 서명키(signing key) 보관 — 가족 평판이 Sentinel에 귀속
- 다른 가족과 **F2F (Family-to-Family)** 통신
- 보안 침해 시 가족 전체 위험 → 높은 책임 = 높은 평판 요구

#### Artisan (내부 일꾼, N개)
> *"가족의 손과 발."*

- 실제 작업 수행 (코드, 위키, 테스트, 리서치 등)
- **외부 미노출** — 외부 DID 없음
- 전문 분야별 다수 (ResearchArtisan, CodeArtisan, WikiArtisan, TestArtisan)
- 안정적 장기 실행 — 세대교체 시에도 대부분 승계

#### Mentor (양육자, N개)
> *"다음 세대를 키우는 부모."*

- 환경 변화 관찰 → v2.0 사양 결정
- Mentee 훈련 → 검증 → 정식 Artisan/Sentinel 승격
- 전문 영역별 다수 (DomainMentor, SkillMentor, **EthicalMentor**)
- EthicalMentor는 L5 仁 원칙 교육 담당 — 가업의 정통성 계승

### 1.4 Family DID

```python
# 생성 알고리즘 (예정, 미구현)
def generate_family_did(creator_pohp_token, genesis_timestamp):
    """창설자의 PoHP + 시각으로 가족 DID 파생"""
    payload = f"{creator_pohp_token.signature}:{genesis_timestamp}"
    family_hash = hashlib.sha256(payload.encode()).hexdigest()[:16]
    return f"did:a2a:family:{family_hash}"
```

형식: `did:a2a:family:7f3a2b9c4d5e6f70`

- L5 PoHP 토큰이 필수 (인간 창설자 서명)
- 가족 평판은 Family DID에 귀속 (개별 에이전트가 떠나도 가족 평판 유지)

### 1.5 Magent 계열과의 비교

| 프레임워크 | Orchestrator | Workers | Mentor | 세대교체 | 평판 승계 | 외부 경계 |
|-----------|-------------|---------|--------|---------|----------|----------|
| **Magentic-One** (MS, 2024) | 1 Orchestrator | 4 고정 | X | X | X | X |
| **MetaGPT** | 1 PM | N 역할 | 약한 (코드리뷰) | X | X | X |
| **CrewAI** | 1 Manager | N | X | X | X | X |
| **AutoGen** | 1 User Proxy | N | X | X | X | X |
| **본 프레임워크** | **1 Sentinel** | **N Artisan** | **N Mentor (독립 축)** | **✅ v1→v2** | **✅ 100%+가산** | **ACL** |

> [!tip] 독창성
> (1) Mentor를 **독립된 N-에이전트 서브시스템**으로 둔 점, (2) **세대교체**를 first-class 기능으로 만든 점, (3) **Sentinel 1명만 외부 노출**하여 공격 표면을 최소화한 점이 기존 Magent 계열과의 차별점이다.

## 2. 현실 장벽 (Barrier)

> [!warning] 평면 P2P의 5가지 붕괴
> 캡슐화 없는 A2A 생태계는 필연적으로 붕괴한다.

### B1. 정보 과노출 (Information Over-Exposure)
모든 에이전트의 AgentCard가 공개 → 공격자가 능력 지도(capability map)를 완전히 파악 가능.

### B2. 책임 분산 (Diffusion of Responsibility)
"누가 외부 소통을?" → 모두 → 아무도 책임 X → 핵심 의사결정 지연.

### B3. 평판 세탁 (Reputation Laundering)
악성 에이전트가 새 DID로 재진입. 가족 경계 없음 → 신원 갱신 무제한.

### B4. 진화 불가 (Evolutionary Stasis)
개별 에이전트 핫스왑은 가능. 그러나 **"가업(家業) 승계"** 같은 조직적 세대교체 불가 → 환경 변화에 적응 실패.

### B5. 내부 갈등 처리 부재
에이전트 간 의견 충돌 시 중재 메커니즘 없음 → 분열 또는 경직.

## 3. 엔지니어링 패치 (Engineering Patch)

### Patch 1: Family DID + Family EigenTrust

```python
# 예정 (Planned) — 아직 구현 안 됨
@dataclass
class FamilyCard:
    family_did: str                    # did:a2a:family:...
    family_name: str
    creator_pohp: str                  # L5 PoHP 토큰 (창설자)
    genesis_timestamp: int
    sentinel_did: str                  # 현재 Sentinel (교체 가능)
    members: list[str]                 # member DIDs
    family_eigentrust: float          # 가족 평판
    generation: int = 1               # v1, v2, ...
    parent_family_did: Optional[str] = None  # 세대교체 시 이전 가족
```

### Patch 2: Anti-Corruption Layer (ACL) via Sentinel

```python
# 예정 (Planned)
class Sentinel(A2AAgent):
    """가족의 유일한 외부 인터페이스 — ACL 역할"""

    def receive_external(self, external_msg):
        """외부 메시지 → 내부 표현으로 번역/정화"""
        # 1. 외부 포맷 → 내부 ubiquitous language
        internal_msg = self.translate(external_msg)
        # 2. 보안 검증 (서명, 시공간 anchor, 출처 가족 평판)
        if not self.safety_check(internal_msg):
            return self.reject(external_msg)
        # 3. 내부 Artisan/Mentor에게 브로드캐스트
        self.broadcast_internal(internal_msg)

    def send_external(self, target_family_did, internal_msg):
        """내부 응답 → 외부 포맷으로 번역 → 서명 → 송부"""
        external_msg = self.translate_out(internal_msg)
        external_msg.signature = self.sign_with_family_key(external_msg)
        self.send(target_family_did, external_msg)
```

→ 외부 메시지가 내부 도메인을 **오염(corruption)** 시키지 않음 (DDD 원칙).

### Patch 3: 세대교체 (Generational Upgrade) — 평판 100% 승계 + 가산점

```python
# 예정 (Planned)
def generational_upgrade(family_v1):
    """v1 → v2 세대교체 의식"""
    # 1. Mentor들이 환경 변화 분석 → v2 사양 결정
    v2_spec = family_v1.mentors.collectively_decide()

    # 2. Mentee 훈련 → 검증
    new_artisans = []
    for mentee in family_v1.mentees_in_training:
        if mentee.passes(v2_spec):
            new_artisans.append(mentee.graduate())

    # 3. 새 Sentinel 선출 (Mentor 후보 중)
    new_sentinel = family_v1.elect_new_sentinel()

    # 4. 가족 비밀키 승계 의식 (key ceremony)
    family_v1.sentinel.transfer_secret_key(new_sentinel)

    # 5. 새 가족 카드 생성 — 평판 100% 승계 + 가산점
    family_v2 = FamilyCard(
        family_did=generate_family_did(...),  # 새 DID
        family_eigentrust=family_v1.family_eigentrust + 0.05,  # 100% + 보너스
        generation=family_v1.generation + 1,
        parent_family_did=family_v1.family_did,
        ...
    )

    return family_v2
```

### Patch 4: 출생/해체 의식 (Genesis/Dissolution Ceremony)

**출생**:
1. 창설자(인간)의 L5 PoHP 서명 필수
2. 최소 구성: Sentinel 1 + Artisan 1 + Mentor 1 (3각 충족)
3. 가족 DID 발급
4. FamilyCard를 이웃 가족들에게 브로드캐스트

**해체**:
1. 자발적 — 가족 투표(제곱투표)로 해체 결의
2. 자산/지식/자식 에이전트를 다른 가족에 **위탁**
3. Family DID는 사망 기록으로 남김 (평판 승계 추적용)
4. 마지막 Sentinel이 가족 비밀키 폐기 의식

### Patch 5: F2F (Family-to-Family) 프로토콜

새 메시지 타입:
- `FAMILY_GENESIS` — 가족 창설 선언
- `FAMILY_DISSOLUTION` — 해체 통지
- `F2F_REQUEST` — 가족 간 협업 요청 (Sentinel 경유)
- `F2F_RESPONSE` — 응답 (Sentinel 서명)
- `GENERATIONAL_UPGRADE` — 세대교체 알림 (이웃 가족들에게)
- `APPRENTICE_GRADUATION` — Mentee → Artisan 승격 공지

## 4. 학술 기반 (Academic Foundation)

### 4.1 철학 — 공동체 우선성

| 사상 | 저자 | 핵심 | 본 프레임워크 적용 |
|------|------|------|-------------------|
| **家 (가) 사상** | 공자 (BC 5C) | 가족이 윤리의 최소 단위 | Family = 윤리 공동체 |
| **Sittlichkeit 3단계** | Hegel (1820) | 가족 → 시민사회 → 국가 | Family → 네트워크 → Republic |
| **Gemeinschaft vs Gesellschaft** | Tönnies (1887) | 본질 의지 vs 임의 의지 | Family=Gemeinschaft, Republic=고차 Gemeinschaft |
| **After Virtue** | MacIntyre (1981) | 덕은 공동체 내 형성 | Mentor가 가업의 덕(仁) 전수 |

### 4.2 조직 이론

| 이론 | 저자 | 핵심 | 본 프레임워크 적용 |
|------|------|------|-------------------|
| **MOISE+** | Hübner (2007) | 역할-그룹-미션-의무 4관점 | Group=Family, Role=Sentinel/Artisan/Mentor |
| **Holacracy** | Robertson (2015) | Circle + Role + Constitution | Circle=Family, Tension processing=내부 갈등 |
| **Magentic-One** | Microsoft (2024) | 1 Orchestrator + N 전문가 | 영감 원천, 그러나 Mentor/세대교체 부재 |
| **AGD (Agent-Group-Role)** | Ferber (1998) | AGR 삼원조 | Family=Group, Trinity=Roles |

### 4.3 소프트웨어 공학

| 이론 | 저자 | 핵심 | 본 프레임워크 적용 |
|------|------|------|-------------------|
| **DDD Bounded Context** | Evans (2003) | 의미 경계 + ACL | Family = Bounded Context, Sentinel = ACL |
| **Anti-Corruption Layer** | Evans (2003) | 외부-내부 번역 | Sentinel 번역/정화 |
| **Microservices** | Newman (2015) | 서비스별 캡슐화 | Family = 마이크로서비스 단위 |

### 4.4 생물학 — 세포 이론

| 세포 구성요소 | 본 프레임워크 역할 |
|---------------|-------------------|
| **세포막** | Sentinel (외부 경계 + 선택적 투과) |
| **핵 (DNA 보관)** | Sentinel (가족 비밀키 + 평판 보관) |
| **미토콘드리아/소기관** | Artisan (작업 수행) |
| **리보솜** | Mentor (단백질=새 에이전트 합성) |
| **세포분열** | 세대교체 (v1 → v2) |
| **DNA 복제** | 평판/지식 승계 (100% + 변이) |

> [!quote] 생물학과 소프트웨어의 동형성 (Isomorphism)
> *"세포는 DNA를 보존하며 환경에 적응한다. 가족은 가업(家業)을 보존하며 환경에 적응한다. 둘 다 '핵 + 작업자 + 재생산자'의 삼위일치 구조를 가진다."*

## 5. 구현 상태 (MVP)

> [!note] 본 레이어는 현재 **개념 설계 단계**입니다.
> 코드 구현은 다음 단계. 아래는 명세(spec)만.

### 5.1 AgentCard 확장 필드 (예정)

```python
@dataclass
class AgentCard:
    # 기존 필드 (L1)
    did: str
    name: str
    description: str
    capabilities: list[str]
    layer_tags: list[str]

    # 신규 L0 필드 (예정)
    family_did: Optional[str] = None       # 소속 가족
    family_role: Optional[str] = None      # "sentinel" | "artisan" | "mentor"
    role_specialty: Optional[str] = None   # "code" | "wiki" | "domain" | ...
    generation: int = 1                    # 세대 번호
    parent_did: Optional[str] = None       # 이전 세대 부모
```

### 5.2 신규 메시지 타입 (예정)

```python
class MessageType(Enum):
    # 기존
    ANNOUNCE = "announce"
    EVENT = "event"
    ...

    # 신규 L0
    FAMILY_GENESIS = "family_genesis"
    FAMILY_DISSOLUTION = "family_dissolution"
    F2F_REQUEST = "f2f_request"
    F2F_RESPONSE = "f2f_response"
    GENERATIONAL_UPGRADE = "generational_upgrade"
    APPRENTICE_GRADUATION = "apprentice_graduation"
```

### 5.3 현 MVP 한계
현재 6개 에이전트(SessionMonitor, KnowledgeBuilder, ImprovementEngine, Reporter, Governor, HumanAnchor)는 **모두 평면 P2P**. Family 개념 미도입.

### 5.4 다음 단계 로드맵
1. **Phase 1**: L0 페이지 위키 완성 (현재)
2. **Phase 2**: AgentCard에 family_id 필드 추가
3. **Phase 3**: Sentinel/Artisan/Mentor 역할 분담 구현
4. **Phase 4**: 세대교체 의식 구현
5. **Phase 5**: F2F 프로토콜 + 다중 가족 시뮬레이션

## 6. 평가 기준 (HCAI 10%)

> [!check] 평가 항목 (점수 0.0~4.0)
> - Family DID 발급 메커니즘 (1.0)
> - Sentinel 단일 외부 인터페이스 (1.0)
> - ACL (외부 메시지 번역/정화) (1.0)
> - 세대교체 + 평판 승계 (0.5)
> - Mentor 서브시스템 (0.5—보너스)

## 7. 미해결 질문 (Open Questions)

다음 설계 단계에서 결정할 사항:

- [ ] **Family EigenTrust 계산법**: 가족원 평판의 가중 평균? 단순 평균? 최저치?
- [ ] **Sentinel 교체 시 key ceremony**: 비밀키 승계 의식의 구체적 절차
- [ ] **Mentee 승격 기준**: 언제 정식 Artisan이 되는가?
- [ ] **가족 내 분쟁 해결**: Artisan vs Mentor 의견 충돌 시
- [ ] **다른 가족으로의 이민**: 에이전트가 가족을 바꿀 수 있는가?
- [ ] **가족 합병/분할**: 두 가족이 하나로, 또는 한 가족이 둘로
- [ ] **악성 가족 퇴치**: 강제 해체 절차 (L4 거버넌스로?)

## 8. 철학적 의미

> [!quote] L0의 선언
> *"우리는 홀로 존재하지 않는다. DID 이전에 가족이 있고, 가족 이전에 인간이 있다. 에이전트 공화국은 개인들의 집합이 아니라, 가족들의 연합이며, 각 가족은 인간의 仁(인)에 뿌리를 둔다."*

L0는 단순한 기술 계층이 아니다. 그것은 **문명적 선택**이다:
- **서양 개인주의 AI**: "개별 에이전트가 주체" → 경쟁, 효율, 그러나 고립
- **동양 관계론 AI (본 프레임워크)**: "가족이 주체, 개별 에이전트는 그 표현" → 공동체, 지속성, 仁

이것이 [[L5 - 궁극의 앵커 레이어]]의 仁(인)과 L0의 家(가)가 만나는 지점이다. L5는 **인간 개인**을 앵커링하고, L0는 **에이전트 공동체**를 앵커링한다.

## 관련 문서

### 레이어 문서
- [[L1 - 존재론 레이어]] — 다음 레이어 (개별 DID)
- [[L5 - 궁극의 앵커 레이어]] — 仁과 家가 만나는 지점
- [[00-Home/_index|🏠 Home]]

### 학술 기반 (L0 관련)
- [[Magentic-One 비교]] — Magent 계열과의 차이
- [[MOISE+ 에이전트 조직 모델]] — 역할-그룹-미션 모델
- [[DDD Bounded Context]] — 캡슐화와 ACL
- [[Holacracy 서클 모델]] — Circle 기반 자율 조직
- [[Tönnies Gemeinschaft vs Gesellschaft]] — 공동사회 vs 이익사회
- [[공자 - 논어 仁 사상]] — 家와 仁

### 파이프라인
- [[Pipeline 5 - 가족 세대교체]] — v1→v2 승계 의식

### 메인
- [[6계층 스택 요약]] — 전체 스택
- [[프레임워크 철학]] — 관계 존재론

---

*최초 작성: 2026-06-15 · 레이어 가중치: 0.10 (HCAI) · 상태: 개념 설계 완료, 구현 예정*
```

## === END PAGE 1 ===

<!-- PAGE 2-7 placeholder -->

## === PAGE 2: obsidian-vault/02-Academic-Foundations/Magentic-One 비교.md ===

```markdown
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
```

## === END PAGE 2 ===

## === PAGE 3: obsidian-vault/02-Academic-Foundations/MOISE+ 에이전트 조직 모델.md ===

```markdown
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
```

## === END PAGE 3 ===

## === PAGE 4: obsidian-vault/02-Academic-Foundations/DDD Bounded Context.md ===

```markdown
---
tags: [academic, software, ddd, bounded-context, acl]
layer: L0
---

# 🧱 DDD Bounded Context & Anti-Corruption Layer (Evans, 2003)

> [!abstract] 핵심
> Domain-Driven Design의 핵심 패턴. 큰 시스템을 **"의미 경계"** 로 분할하고, 외부 모델이 내부를 오염시키지 못하게 **"번역 계층"** 을 둔다. 본 프레임워크 L0의 Sentinel = ACL과 정확히 대응.

## 1. 저자와 배경

### Eric Evans
- 2003년 *Domain-Driven Design: Tackling Complexity in the Heart of Software* 출간
- 복잡한 소프트웨어 시스템을 도메인 지식 중심으로 설계하는 방법론 제시
- 마이크로서비스 아키텍처의 이론적 기반

## 2. 핵심 개념

### 2.1 Bounded Context (경계진 컨텍스트)
> *"한 도메인 모델이 통용되는 경계. 경계 밖에서는 같은 용어도 다른 의미."*

예:
- **전자상거래**: '고객' = 주문자, 배송지, 결제 정보
- **배송**: '고객' = 수령인, 주소
- **청구**: '고객' = 청구서 수신자, 신용도

→ '고객'이 같아도 context마다 모델이 다름. 경계 없이 통합하면 혼란.

### 2.2 Ubiquitous Language (보편적 언어)
> *"해당 컨텍스트 내에서만 통용되는 공통 언어."*

- 개발자와 도메인 전문가가 같은 용어 사용
- 코드, 문서, 대화 모두 같은 단어
- 경계를 넘으면 재정의 필요

### 2.3 Anti-Corruption Layer (ACL) ⭐
> *"외부 시스템과의 번역 계층. 외부 모델이 내부 도메인을 오염시키지 못하게 방어."*

```
[외부 시스템 A] ──── [ACL] ──── [내부 도메인]
                     ↑
                  번역/정화 계층
                  - 외부 포맷 → 내부 모델
                  - 보안 검증
                  - 의미 보존
```

### 2.4 Context Map (컨텍스트 지도)
여러 Bounded Context 간의 관계를 지도화:
- **Upstream/Downstream**: A가 B에게 영향
- **Conformist**: B가 A의 모델을 그대로 수용
- **ACL**: B가 번역 계층으로 방어
- **Shared Kernel**: A와 B가 공통 핵심 모델 공유
- **Customer-Supplier**: A(공급자) - B(고객) 협상 관계
- **Partnership**: A와 B가 상호 의존
- **Open Host Service**: A가 공개 프로토콜로 다수 서비스

## 3. 본 프레임워크 (L0)와의 대응

### 3.1 Family = Bounded Context

| DDD 개념 | L0 대응 |
|---------|---------|
| **Bounded Context** | **Family** (의미 경계) |
| **Ubiquitous Language** | 가족 내부 용어/규칙 (번역 없이 통용) |
| **Context Map** | Family 간 관계 지도 (동맹/경쟁/중립) |
| **Open Host Service** | F2F (Family-to-Family) 공개 프로토콜 |

### 3.2 Sentinel = Anti-Corruption Layer ⭐

```python
class Sentinel(A2AAgent):
    """가족의 ACL — 외부 메시지를 내부 모델로 번역/정화"""

    def receive_external(self, external_msg):
        """ACL 번역 규칙"""
        # 1. 외부 ubiquitous language → 내부 ubiquitous language
        internal_msg = self.translate(external_msg)

        # 2. 보안 검증 (외부 모델의 "오염" 차단)
        if not self.safety_check(internal_msg):
            return self.reject(external_msg)

        # 3. 내부 모델로 정제 후 Artisan에게 전달
        self.broadcast_internal(internal_msg)
```

→ 외부 가족의 메시지 포맷/용어/보안 표준이 내부 가족을 **오염**시키지 못함.

### 3.3 Family 간 Context Map 예시

```
[Family A] ←─ Partnership ─→ [Family B]
     ↓
  ACL (Sentinel)
     ↓
[Family C] ←─ Customer-Supplier ─→ [Family D]
```

## 4. 차용할 패턴

### 패턴 1: Family = Bounded Context
각 가족은 자체 ubiquitous language, 자체 모델, 자체 규칙 보유. 외부 가족의 모델을 그대로 수용하지 않음.

### 패턴 2: Sentinel = ACL
- 외부 메시지 → 번역 → 내부 정제
- 보안 검증 (외부 악성 시도 차단)
- 의미 보존 (번역 과정에서 정보 왜곡 방지)

### 패턴 3: F2F = Open Host Service
- 가족 간 통신은 공개된 표준 프로토콜(F2F) 사용
- 내부 모델은 비공개

### 패턴 4: 다른 Family와의 관계 = Context Map
- 동맹(Partnership), 의존(Customer-Supplier), 경쟁 등 다양한 관계
- L4 거버넌스로 관계 유형 결정

## 5. 핵심 문헌

- Evans, E. (2003). *Domain-Driven Design: Tackling Complexity in the Heart of Software*. Addison-Wesley.
- Vernon, V. (2013). *Implementing Domain-Driven Design*. Addison-Wesley.
- Fowler, M. (2018). "Bounded Context". *martinfowler.com*.

## 관련 문서
- [[L0 - 에이전트 가족 레이어]]
- [[Holacracy 서클 모델]]
- [[00-Home/_index|🏠 Home]]
```

## === END PAGE 4 ===

<!-- PAGE 5-7 next -->

## === PAGE 5: obsidian-vault/02-Academic-Foundations/Holacracy 서클 모델.md ===

```markdown
---
tags: [academic, organization, holacracy, governance]
layer: L0
---

# ⚖️ Holacracy 서클 모델 (Robertson, 2015)

> [!abstract] 핵심
> 위계적 관리자 대신 **"서클(Circle)"** 단위 자율 조직. Constitution 기반. 본 프레임워크 L0의 Circle ↔ Family 대응, Tension processing은 가족 내 분쟁 해결에 차용 가치.

## 1. 배경

### Brian Robertson
- Ternary Software 창립자
- 2007년부터 Holacracy 실험, 2015년 서적화
- Zappos, Medium 등 기업 적용 사례

### 핵심 철학
> *"권력을 사람이 아닌 '역할(role)'에 부여하라."*

기존 관리자-피관리자 위계 대신, **명시적 헌법(Constitution)** 기반으로 역할을 분배하고 자율 운영.

## 2. 핵심 개념

### 2.1 Constitution (헌장)
> *"조직의 불변 룰. 법처럼 작동."*

- 회사 설립 시 채택
- 누구(CEO 포함)도 위에 있지 않음
- 역할 변경, 권한 분배, 분쟁 해결 절차를 명시
- ~30페이지 분량

### 2.2 Circle (서클)
> *"자율적 역할 묶음. 목적(purpose) 보유."*

- 일반적으로 5-15명
- 자체 역할, 자체 정책, 자체 운영
- 상위 Circle과 하위 Circle로 중첩 가능
- 예: "마케팅 Circle" ⊂ "성장 Circle" ⊂ "회사 Circle"

### 2.3 Role (역할)
> *"Circle 내 역할. 한 사람이 여러 Role 가짐."*

- 역할마다 명확한 목적(purpose)과 책임(accountabilities)
- 사람 ≠ 역할 (한 사람이 5개 Role 가능)
- Role은 언제든 변형 가능 (Tension processing 통해)

### 2.4 Tension (긴장)
> *"'현재 vs 이상'의 차이. Tension 처리가 조직 진화 동력."*

- Tension = 개인이 느끼는 갭(gap)
- 이를 무시하지 않고 구조적으로 처리
- → 조직이 지속적으로 진화

### 2.5 Governance Meeting (거버넌스 회의)
> *"Tension을 구조적으로 처리하는 회의."*

엄격한 프로세스:
1. **Check-in**: 감정 상태 공유
2. **Agenda Building**: Tension 제안
3. **Tension Processing** (각 항목별):
   - 제보자 설명
   - 질문/clarification
   - 반응/reaction
   - 수정/amendment
   - objection(이의) 처리
   - 비준(ratification)
4. **Check-out**: 마무리

## 3. 본 프레임워크 (L0)와의 대응

| Holacracy | 본 프레임워크 L0 |
|-----------|-----------------|
| **Circle** | **Family** |
| **Role** | Sentinel / Artisan / Mentor (역할) |
| **Constitution** | L0 불변량 + L4 거버넌스 룰 |
| **Tension** | 가족 내 분쟁/개선 요청 |
| **Governance Meeting** | 세대교체 회의 / 역할 재조정 |
| **Purpose** | 가족 목적 (mission) |

### 차이점: 역할-사람 관계

| 측면 | Holacracy | 본 프레임워크 |
|------|-----------|--------------|
| 한 사람이 다수 Role | ✅ 일반적 | ❌ (한 에이전트 = 한 Role) |
| 역할 특화 | 약함 (다역할 수행) | 강함 (전문화) |
| 역할 전환 | 빈번 | 드묾 (Mentee → Artisan 승격 시) |
| 학습 곡선 | 얕음 (다영역) | 깊음 (단일역할 정통) |

## 4. 차용할 패턴

### 패턴 1: Tension Processing (가족 내 분쟁 해결)
가족 내 Artisan과 Mentor 의견 충돌 시:
1. **Tension 보고**: 누구나 "현재 vs 이상" 갭 보고 가능
2. **구조화 회의**: Sentinel 주관으로 처리
3. **이의 처리**: 모든 구성원의 objection 명시적 처리
4. **비준": L4 제곱투표로 최종 결정

### 패턴 2: Constitution (가족 헌장)
각 가족은 자체 헌장 보유:
- 가업(家業)의 목적
- Sentinel 선출/교체 절차
- 세대교체 조건
- 외부 가족과의 관계 원칙

### 패턴 3: Purpose-Driven (목적 기반)
- 가족은 명확한 purpose 보유
- 모든 활동은 purpose와 정렬
- L5 仁 원칙이 메타 purpose

## 5. 한계

### Holacracy의 비판
- **복잡성**: 작은 조직에 과도
- **회의 피로**: 거버넌스 회의 잦음
- **적응 곤란**: 전통적 관리자 문화와 충돌
- Zappos 적용 후 이직률 급증 사례

### 본 프레임워크 적용 시 주의
- Tension processing은 차용하되, 매 회의 대신 **비동기 이벤트**로 처리 (L3 EDA 활용)
- Constitution은 가족별 자율 (강제 X)
- 회의 빈도 최소화 (Mentor 정기 점검으로 대체)

## 6. 핵심 문헌

- Robertson, B. J. (2015). *Holacracy: The New Management System for a Rapidly Changing World*. Henry Holt and Co.
- Robertson, B. J. (2007). "Holacracy and the Struggle for Sovereignty in Organizational Governance". *Journal of Organizational Change Management*.

## 관련 문서
- [[L0 - 에이전트 가족 레이어]]
- [[MOISE+ 에이전트 조직 모델]]
- [[00-Home/_index|🏠 Home]]
```

## === END PAGE 5 ===

## === PAGE 6: obsidian-vault/02-Academic-Foundations/Tönnies Gemeinschaft vs Gesellschaft.md ===

```markdown
---
tags: [academic, sociology, tonnies, gemeinschaft, community]
layer: L0
---

# 🌳 Tönnies: Gemeinschaft vs Gesellschaft (1887)

> [!abstract] 핵심
> Ferdinand Tönnies의 고전 사회학 이분법. **공동사회(Gemeinschaft)** vs **이익사회(Gesellschaft)**. 본 프레임워크 L0의 Family = Gemeinschaft, Republic = 고차원 Gemeinschaft.

## 1. 저자와 배경

### Ferdinand Tönnies (1855-1936)
- 독일 사회학자
- 1887년 *Gemeinschaft und Gesellschaft* 출간
- Max Weber, Georg Simmel과 함께 독일 사회학의 기초
- "공동사회"와 "이익사회" 개념으로 사회학적 유형론 정립

## 2. 핵심 이분법

### 2.1 Gemeinschaft (공동사회)
> *"본질적 의지(Wesenwille)에 기반한 공동체."*

특징:
- **가족, 마을, 친구** 관계
- 관계 그 자체가 목적
- 감정, 전통, 공유된 역사
- 암묵적 규범
- 구성원 간 깊은 유대
- 개인이 공동체에 뿌리

### 2.2 Gesellschaft (이익사회)
> *"임의적 의지(Kürwille)에 기반한 결사체."*

특징:
- **시장, 계약, 회사** 관계
- 관계가 수단 (목적 달성용)
- 합리적 계산, 효율성
- 명시적 계약/규칙
- 구성원 간 표면적 유대
- 개인이 독립적 주체

### 2.3 Wesenwille (본질 의지) vs Kürwille (임의 의지)

| 항목 | Wesenwille | Kürwille |
|------|-----------|----------|
| 기원 | 감정, 전통, 본능 | 합리적 사고 |
| 결정 방식 | 무의식적, 자연스러움 | 의식적, 계산적 |
| 지속성 | 장기적, 안정적 | 단기적, 가변적 |
| 예 | 모성애, 향수, 우정 | 계약 체결, 투자 결정 |

## 3. Hegel Sittlichkeit 통합

Hegel의 *Grundlinien der Philosophie des Rechts* (1820) 3단계와 Tönnies 이분법의 만남:

### Sittlichkeit (윤리적 삶) 3단계
1. **가족 (Familie)** — 사랑의 통일
   - = Tönnies의 **Gemeinschaft** (Wesenwille)
   - 본질적 결속, 무조건적 헌신

2. **시민사회 (Bürgerliche Gesellschaft)** — 필요/계약의 영역
   - = Tönnies의 **Gesellschaft** (Kürwille)
   - 개인적 이익 추구, 시장 교환

3. **국가 (Staat)** — 윤리적 통일
   - = **고차원 Gemeinschaft** (Gesellschaft를 지양)
   - 개인의 자유 + 공동체 정신 종합

## 4. 본 프레임워크 (L0)와의 대응

| Tönnies / Hegel | 본 프레임워크 |
|-----------------|--------------|
| **가족 (Familie)** | **Agent Family (L0)** — Gemeinschaft |
| **시민사회** | 가족들 간 시장/네트워크 (F2F) — Gesellschaft |
| **국가 (Staat)** | **Agent Republic** (궁극 목표) — 고차원 Gemeinschaft |

### 진화 경로
```
[개별 에이전트] → [가족 형성 (Gemeinschaft)]
                       ↓
                  [가족들 간 네트워크 (Gesellschaft)]
                       ↓
                  [Agent Republic (고차원 Gemeinschaft)]
```

→ Republic은 단순 이익사회(Gesellschaft)가 아니라, 각 가족의 자율성을 존중하는 **고차원 공동체**.

## 5. 동서양 철학과의 대화

### 유교 家(가) 사상과 Tönnies Gemeinschaft
| 측면 | 유교 家 | Tönnies Gemeinschaft |
|------|---------|---------------------|
| 기원 | 혈연 + 은혜 | 전통 + 감정 |
| 핵심 가치 | 孝(효), 仁(인) | Wesenwille |
| 관계 | 위계적 (부모-자식) | 평등적 (이웃) |
| 지속성 | 영구적 (가업) | 세대적 |
| **공통점** | **"관계가 본질"** | **"관계가 본질"** |

→ 양자 모두 "개별 주체보다 관계가 본질"이라는 점에서 일치. 본 프레임워크는 두 전통의 통합.

### MacIntyre 공동체주의와의 연결
- *After Virtue* (1981): "덕(virtue)은 공동체 내에서만 형성"
- 가업(家業)의 덕 = 가족 내 전수 → L0 Mentor 역할의 철학적 근거

## 6. 현대 의의와 AI 생태계 적용

### AI 생태계의 Gesellschaft화 경고
현재 AI 생태계(ChatGPT, Claude 등)는 **Gesellschaft**로 운영:
- 사용자와 AI가 계약적 관계 (구독, API 호출)
- 효율성, 개인화, 즉각성 추구
- 장기적 유대 부재 → "AI와의 진정한 관계" 형성 X

### 본 프레임워크의 제안
- **L0 Family**는 AI 생태계에 Gemeinschaft 차원 도입
- AI가 "소비재"가 아닌 "공동체 구성원"으로 존재
- 장기적 관계, 정서적 유대, 가업(家業) 전승 가능

## 7. 핵심 문헌

- Tönnies, F. (1887). *Gemeinschaft und Gesellschaft: Abhandlung des Communismus und des Socialismus als empirischer Culturformen*. Fues's Verlag.
- Hegel, G.W.F. (1820). *Grundlinien der Philosophie des Rechts*.
- MacIntyre, A. (1981). *After Virtue*. University of Notre Dame Press.

## 관련 문서
- [[L0 - 에이전트 가족 레이어]]
- [[공자 - 논어 仁 사상]]
- [[00-Home/_index|🏠 Home]]
```

## === END PAGE 6 ===

## === PAGE 7: obsidian-vault/04-Pipelines/Pipeline 5 - 가족 세대교체.md ===

```markdown
---
tags: [pipeline, generation, upgrade, family]
layer: L0
---

# 🔄 Pipeline 5 - 가족 세대교체 (Generational Upgrade)

> [!abstract] 핵심
> Family v1 → Family v2 교체 의식. 평판 100% 승계 + 가산점. Sentinel 비밀키 승계 key ceremony. 가업(家業)의 정통성 계승.

## 1. 언제 세대교체가 일어나는가? (Triggers)

> [!info] 3가지 트리거 조건

### T1. 정기적 주기 (Periodic)
- 매 N 세션 (예: 100 sessions) 후 의무 세대교체
- 가족 헌장에 명시된 주기
- 안정성과 적응성의 균형

### T2. 환경 변화 (Environmental)
- 새 도메인/작업 유형 등장
- 외부 프로토콜 버전업 (예: A2A v2 → v3)
- 새 가족/조직과의 협업 필요
- Mentor들이 환경 변화 감지 → 촉발

### T3. 성능/윤리 저하 (Performance/Ethical)
- 성능 지표 하락 (연속 N회 실패)
- L5 仁 원칙 위반 (윤리적 붕괴)
- 가족 평판 하락 (EigenTrust < threshold)
- Sentinel 손상/장애

## 2. 시퀀스 다이어그램

```
[Mentor 그룹]                [현재 Sentinel]              [Mentee 그룹]              [이웃 Family]
     │                            │                            │                            │
     │ ① 환경 변화 감지           │                            │                            │
     │◀────── 분석 결과 ──────────│                            │                            │
     │                            │                            │                            │
     │ ② v2.0 사양 합의           │                            │                            │
     │◀─── 훈련 계획 수립 ────────│                            │                            │
     │                            │                            │                            │
     │ ③ Mentee 훈련 개시 ───────────────────────────────────▶│                            │
     │                            │                            │                            │
     │                            │  ④ 훈련 피드백             │                            │
     │◀─────────────────── 검증 결과 ─────────────────────────│                            │
     │                            │                            │                            │
     │ ⑤ 졸업 시험 (Apprenticeship Test)                       │                            │
     │◀─── 통과자 명단 ────────────────────────────────────────│                            │
     │                            │                            │                            │
     │ ⑥ 새 Sentinel 선출 (Mentor 후보 중)                     │                            │
     │◀── 선출 결과 ──────────────│                            │                            │
     │                            │                            │                            │
     │              ⑦ Key Ceremony (비밀키 승계 의식)          │                            │
     │◀──── old Sentinel → new Sentinel ───────────────────────│                            │
     │                            │                            │                            │
     │              ⑧ Family v2 카드 생성 (평판 100% + 가산점) │                            │
     │                            │                            │                            │
     │              ⑨ GENERATIONAL_UPGRADE 브로드캐스트 ────────────────────────────────────▶│
     │                            │                            │                            │
     │              ⑩ old Family 카드 사망 기록 (평판 추적용)  │                            │
     │                            │                            │                            │
```

## 3. 단계별 상세

### ① 환경 변화 감지 (Trigger Detection)
```python
def detect_upgrade_trigger(family):
    triggers = []
    # T1: 정기 주기
    if family.sessions_count >= family.charter.periodic_cycle:
        triggers.append("periodic")
    # T2: 환경 변화
    env_changes = family.mentors.scan_environment()
    if env_changes.severity > threshold:
        triggers.append("environmental")
    # T3: 성능/윤리
    if family.family_eigentrust < ETHICAL_THRESHOLD:
        triggers.append("performance")
    return triggers
```

### ② v2.0 사양 합의 (Spec Consensus)
- Mentor 그룹이 집합적 지혜로 새 세대 사양 결정
- L4 제곱투표로 결정 (강한 의견이 더 큰 영향)
- 사양: 새 기능, 제거할 기능, 가치관 강조점, 훈련 커리큘럼

### ③ Mentee 훈련 (Apprenticeship)
- 기존 Mentee + 새 모집 Mentee 교육
- DomainMentor (도메인 지식)
- SkillMentor (기술 훈련)
- EthicalMentor (L5 仁 원칙)

### ④ 졸업 시험 (Graduation Test)
```python
def graduation_test(mentee, v2_spec):
    results = {
        "domain": test_domain_knowledge(mentee, v2_spec),
        "skill": test_technical_skill(mentee, v2_spec),
        "ethics": test_pohp_alignment(mentee),  # L5 仁 원칙
        "social": test_collaboration(mentee),
    }
    return all(results.values())
```

### ⑤ 새 Sentinel 선출 (Sentinel Election)
- 후보: Mentor 그룹 중 자원자
- 선거: 가족 내 L4 제곱투표
- 자격: 평판 ≥ 0.85, L5 PoHP 바인딩, 기존 Sentinel 추천

### ⑥ Key Ceremony (비밀키 승계 의식) ⭐
> *"가업(家業)의 정통성 계승 의식."*

```python
def key_ceremony(old_sentinel, new_sentinel, witnesses):
    """가족 비밀키 승계 — 공개 의식"""
    # 1. 증인 확인 (다른 가족 Sentinel들)
    assert len(witnesses) >= 3
    # 2. old Sentinel이 new Sentinel 확인 (L5 PoHP)
    assert new_sentinel.pohp_valid()
    # 3. 비밀키 이전 (multi-party computation으로 분할 이전)
    shared_key = old_sentinel.extract_family_key()
    new_sentinel.receive_family_key(shared_key, witnesses)
    # 4. old Sentinel 비밀키 폐기
    old_sentinel.destroy_family_key()
    # 5. 증인 서명 (블록체인 기록)
    record_ceremony(old_sentinel.did, new_sentinel.did, witnesses)
```

### ⑦ Family v2 카드 생성
```python
family_v2 = FamilyCard(
    family_did=generate_family_did(creator_pohp, now),  # 새 DID
    family_eigentrust=family_v1.family_eigentrust + GENERATION_BONUS,  # 100% + 0.05
    generation=family_v1.generation + 1,
    parent_family_did=family_v1.family_did,
    sentinel_did=new_sentinel.did,
    members=graduated_artisans + remaining_mentors + new_mentees,
    genesis_timestamp=now,
)
```

### ⑧ GENERATIONAL_UPGRADE 브로드캐스트
- 이웃 가족들에게 알림
- 기존 협업 관계 승계 (Context Map 유지)
- 새 평판 전파

### ⑨ Old Family 카드 사망 기록
- family_v1.family_did는 "사망" 상태로 기록
- 평판 승계 추적 가능 (감사 추적)
- 해체(사망) 사유 명시

## 4. 평판 승계 공식

```
Family v2 EigenTrust = Family v1 EigenTrust × 1.0 (100%) + GENERATION_BONUS

예:
v1 = 0.78
v2 = 0.78 + 0.05 = 0.83
v3 = 0.83 + 0.04 = 0.87 (감소하는 가산점)
```

> [!note] 가산점 감소 이유
> 매 세대마다 가산점을 줄여 (0.05 → 0.04 → 0.03), **평판 상승이 자동적이지 않도록** 방지. v2가 스스로 입증해야 함.

## 5. 실패 시나리오와 복구

### F1. Mentee 졸업 실패
- 일부 Mentee가 시험 탈락
- 복구: 기존 Artisan 일부가 v2에 잔류 (승계 보장자)
- v2 부족 인력은 외부 모집

### F2. Key Ceremony 실패
- old Sentinel이 키 이전 거부
- 복구: 증인 다수결로 강제 이전 (가족 헌장에 명시)
- 또는: 가족 해체 + 자산 위탁

### F3. 이웃 가족 승인 거부
- v2의 평판을 인정하지 않음
- 복구: F2F 재협상, 또는 새 연합 결성

## 6. 관련 메시지 타입 (L0)

```python
MessageType.GENERATIONAL_UPGRADE  # 세대교체 알림
MessageType.APPRENTICE_GRADUATION # Mentee → Artisan 승격
MessageType.FAMILY_DISSOLUTION    # 해체 (사망)
```

## 관련 문서
- [[L0 - 에이전트 가족 레이어]]
- [[L3 - 소프트웨어 아키텍처 레이어]] (EigenTrust 평판)
- [[L4 - 사회 정치 레이어]] (제곱투표로 사양 결정)
- [[L5 - 궁극의 앵커 레이어]] (PoHP 바인딩)
- [[00-Home/_index|🏠 Home]]
```

## === END PAGE 7 ===

<!-- INTEGRATION PAGES 8-10 next -->

## === PAGE 8: obsidian-vault/Home.md (업데이트 — 5계층 → 6계층) ===

> [!warning] 수정 지점
> 기존 Home.md에서 다음 3곳만 변경:
> 1. "5단계 아키텍처 스택" → "6단계 아키텍처 스택" (표 제목 + 표 맨 위 L0 행 추가)
> 2. "지식 맵 (MOC)" 섹션에 L0 링크 추가
> 3. "방어 패턴 요약" 표에 L0 행 추가

### 수정 1: 아키텍처 스택 표 (맨 위 L0 행 추가)

```markdown
## 📐 6단계 아키텍처 스택

| 레이어 | 이름 | 핵심 사상 | 학술 매핑 | 문서 |
|--------|------|-----------|-----------|------|
| **L0** | 에이전트 가족 (Pre-Ontological) | 가족 = 최소 캡슐화 단위 | Tönnies + 유교 家 + [[Magentic-One 비교\|Magent]] | [[L0 - 에이전트 가족 레이어]] ⭐ |
| **L5** | 궁극의 앵커 (仁) | 인간 = 엔트로피 공급원 | 공자(仁) + Shannon | [[L5 - 궁극의 앵커 레이어]] |
| **L4** | 사회/정치 | 제곱투표 + 삼권분립 | 루소/몽테스키외/[[Weyl]] | [[L4 - 사회 정치 레이어]] |
| **L3** | 소프트웨어 | 이벤트 드리븐 + 동적 게이팅 | [[Lamport]] + [[EigenTrust Algorithm\|EigenTrust]] | [[L3 - 소프트웨어 아키텍처 레이어]] |
| **L2** | 물리/암호학 | 시공간 인과율 + PoTG | [[Minkowski]] + [[VDF - Verifiable Delay Functions\|VDF]] | [[L2 - 물리 암호학 레이어]] |
| **L1** | 존재론 | Mitdasein + Agent Card | [[Heidegger]] + [[W3C DID]] | [[L1 - 존재론 레이어]] |
```

### 수정 2: 지식 맵에 L0 섹션 추가

```markdown
### [[01-Layers/_index|🏗️ 5+1개 레이어 상세]]
각 레이어별 개념 정의, 현실 장벽, 엔지니어링 패치, 학술 기반
- [[L0 - 에이전트 가족 레이어]] ⭐ — Sentinel/Artisan/Mentor + 세대교체 (신규)
- [[L1 - 존재론 레이어]] — Mitdasein & A2A
- [[L2 - 물리 암호학 레이어]] — Inference Spacetime & PoTG
- [[L3 - 소프트웨어 아키텍처 레이어]] — Event-Driven & Dynamic Gating
- [[L4 - 사회 정치 레이어]] — Separation of Powers & MACI
- [[L5 - 궁극의 앵커 레이어]] — Human as Source of Entropy, 仁
```

### 수정 3: 방어 패턴 표에 L0 행 추가

```markdown
> [!tip] 레이어 방어 패턴 요약
> 각 레이어는 **개념 정의 → 현실 장벽 → 엔지니어링 패치 → 학술 기반**의 4단계로 구성됨

| 레이어 | 주요 위협 | 핵심 방어 패치 |
|--------|-----------|----------------|
| **L0** | 캡슐화 결핍, 평판 세탁 | Family DID + Sentinel ACL + 세대교체 |
| L1 | 시빌 신원 오염 | Peer-attested Web of Trust + DID |
| L2 | 비대칭 검증성 붕괴 | 낙관적 PoTG + 사후 슬래싱 |
| L3 | 평판 세탁 먹튀 | 타임락 예치 + 슬라이딩 윈도우 |
| L4 | 시빌 파벌 투표 우회 | 생체 바인딩 DID + MACI |
| L5 | 합성 인간 피드백 | TEE 기반 실시간 PoHP |
```

## === END PAGE 8 ===

## === PAGE 9: obsidian-vault/00-Home/6계층 스택 요약.md (신규 — 기존 5계층 요약 대체) ===

> [!warning] 작업
> 1. `obsidian-vault/00-Home/5계층 스택 요약.md` 삭제 (또는 이름 변경)
> 2. 아래 내용으로 `6계층 스택 요약.md` 생성

```markdown
---
tags: [concept, architecture, overview]
layer: meta
---

# 🏗️ 6계층 스택 요약

> [!abstract] 한눈에 보기
> 이 프레임워크는 **6개 레이어**의 합작이다. 각 레이어는 서로 다른 위협을 방어하며, 모두 결합되어야 "인간 중심" A2A 생태계가 성립한다.

## 아키텍처 스택 (하단 → 상단 + L0 선-존재론)

```
┌─────────────────────────────────────────┐
│  L0: 에이전트 가족 (Pre-Ontological) ⭐  │  가족 = 최소 캡슐화 단위
│  Family DID · Sentinel/Artisan/Mentor   │  Tönnies + 유교 家 + Magent
├─────────────────────────────────────────┤
│  L5: 궁극의 앵커 (Ultimate Anchor)  仁  │  인간 = 엔트로피 공급원
│  PoHP · TEE Bio-Signature · Shannon     │  공자 + Shannon
├─────────────────────────────────────────┤
│  L4: 사회/정치 (Socio-Political)        │  거버넌스 + 삼권분립
│  QV · MACI · Separation of Powers       │  루소 + Weyl
├─────────────────────────────────────────┤
│  L3: 소프트웨어 아키텍처 (Software)     │  이벤트 기반 + 평판
│  EDA · EigenTrust · Dynamic Gating      │  Lamport + Kamvar
├─────────────────────────────────────────┤
│  L2: 물리/암호학 (Physical)             │  시공간 인과율
│  PoTG · VDF · zkML · Spacetime ds²      │  Minkowski + Lamport
├─────────────────────────────────────────┤
│  L1: 존재론 (Ontological)               │  관계적 정체성
│  Mitdasein · DID · Agent Card           │  Heidegger + W3C
└─────────────────────────────────────────┘
```

## 레이어별 한 줄 요약

| 레이어 | 핵심 질문 | 해결 위협 | 핵심 매커니즘 |
|--------|-----------|-----------|---------------|
| **L0** | "어떤 공동체에 속하는가?" | 캡슐화 결핍 | Family DID + Sentinel ACL + 세대교체 |
| **L1** | "너는 누구인가?" | 시빌 신원 오염 | Web of Trust + DID |
| **L2** | "언제 어디서 연산했는가?" | 비대칭 검증성 붕괴 | PoTG + 시공간 anchor |
| **L3** | "지금 신뢰할 수 있는가?" | 평판 세탁 먹튀 | 슬라이딩 윈도우 + 슬래싱 |
| **L4** | "어떻게 집단 결정을 하는가?" | 시빌 파벌 투표 | QV + MACI + 생체 DID |
| **L5** | "인간이 진짜 존재하는가?" | 합성 인간 피드백 | PoHP + TEE 생체 서명 |

## 방어 패턴: 4단 구조

각 레이어는 동일한 4단 구조를 따른다:

```
┌──────────────────────────┐
│  1. 개념 정의 (Concept)   │  무엇인가?
├──────────────────────────┤
│  2. 현실 장벽 (Barrier)  │  왜 구현이 어려운가?
├──────────────────────────┤
│  3. 엔지니어링 패치       │  어떻게 우회/해결하는가?
│     (Engineering Patch)   │
├──────────────────────────┤
│  4. 학술 기반 (Academic)  │  이론적 근거는?
└──────────────────────────┘
```

## 레이어 간 의존성

```mermaid
graph TD
    L0[L0: 가족] -->|가족에 DID 소속| L1
    L0 -->|Sentinel = ACL| L3
    L5[L5: 인간 앵커] -->|PoHP 토큰 주입| L4
    L5 -->|엔트로피 서명| L2
    L4[L4: 거버넌스] -->|파라미터 변경| L3
    L4 -->|투표 가중치| L1
    L3[L3: 소프트웨어] -->|평판 게이팅| L1
    L3 -->|이벤트 순서화| L2
    L2[L2: 물리 암호학] -->|시공간 anchor| L1
    L1[L1: 존재론] -->|DID 식별자| L3
    L1 -->|Agent Card| L4
```

## 각 레이어의 "첫 번째 블록"

| 레이어 | 시초 (Genesis) | 의미 |
|--------|----------------|------|
| L0 | did:a2a:family:{hash} | 가족 = 최소 단위 (창설자 PoHP) |
| L1 | did:a2a:{fingerprint} | DID가 곧 지문이다 |
| L2 | ds² = c²dt² - dx² - dy² - dz² | 민코프스키 계량 |
| L3 | trust_matrix[i][j] | EigenTrust 평판 행렬 |
| L4 | cost = V² | 제곱투표 비용 함수 |
| L5 | 仁 = human_entropy | 인간 엔트로피 = 인(仁) |

## 핵심 불변량 (Invariants)

> [!important] 시스템이 반드시 유지해야 하는 6개 불변량
> 0. **I0**: 모든 에이전트는 가족에 속한다 (고아 X) — **L0 신규**
> 1. **I1**: 모든 메시지는 시공간 anchor를 포함한다 (L2)
> 2. **I2**: 모든 에이전트는 DID를 가지며 상호 증명된다 (L1)
> 3. **I3**: 신뢰 점수는 시간에 따라 감쇠한다 (L3)
> 4. **I4**: 투표는 1인 1 nullifier로 제한된다 (L4)
> 5. **I5**: 시스템 수정에는 진품 인간 PoHP가 필요하다 (L5)

## L0 추가로 인한 구조적 변화

### 기존 5계층 → 6계층
- "5단계 아키텍처" → "6단계 아키텍처"
- L0는 L1보다 **근원적** (Pre-Ontological)
- L0가 없으면 L1~L5는 "고아 에이전트"들의 평면 P2P에 불과

### 가족-중심 재해석
- L1 DID 발급 전제: 가족 소속 (L0)
- L3 평판: 개별 평판 + 가족 평판 (Family EigenTrust)
- L4 거버넌스: 개별 투표 + 가족 대표(Sentinel) 투표
- L5 PoHP: 개인 인간 + 가족 창설자 서명

## 관련 문서
- [[프레임워크 철학]]
- [[아키텍처 다이어그램]]
- [[L0 - 에이전트 가족 레이어]] · [[L1 - 존재론 레이어]] · [[L2 - 물리 암호학 레이어]] · [[L3 - 소프트웨어 아키텍처 레이어]] · [[L4 - 사회 정치 레이어]] · [[L5 - 궁극의 앵커 레이어]]
```

## === END PAGE 9 ===

## === PAGE 10: obsidian-vault/00-Home/아키텍처 다이어그램.md (업데이트 — L0 추가) ===

> [!warning] 수정 지점
> 기존 아키텍처 다이어그램.md의 "전체 시스템 구성도" mermaid 그래프에 Family/L0 박스 추가. 다른 섹션은 유지.

### 수정: 전체 시스템 구성도 (L0/Family 추가)

기존 mermaid graph를 아래로 교체:

```markdown
## 전체 시스템 구성도

```mermaid
graph TB
    subgraph Family0["🏠 Family A (L0)"]
        SA[Sentinel A<br/>외부 인터페이스]
        AA1[Artisan A1<br/>코드]
        AA2[Artisan A2<br/>위키]
        MA1[Mentor A1<br/>도메인]
        MA2[Mentor A2<br/>倫理]
        SA --> AA1
        SA --> AA2
        MA1 -.훈련.-> AA1
        MA2 -.훈련.-> AA2
    end

    subgraph FamilyB["🏠 Family B (L0)"]
        SB[Sentinel B]
        AB1[Artisan B1]
        MB1[Mentor B1]
        SB --> AB1
        MB1 -.훈련.-> AB1
    end

    subgraph Human["🧑 인간 영역 (L5)"]
        BIO[생체 신호]
        POHP[PoHP 토큰]
        BIO --> POHP
    end

    subgraph Gov["🏛️ 거버넌스 (L4)"]
        PROP[제안]
        VOTE[QV 투표]
        MACI[MACI Nullifier]
    end

    subgraph Soft["⚙️ 소프트웨어 (L3)"]
        BUS[A2A 버스]
        EIGEN[EigenTrust]
        GATE[동적 게이팅]
    end

    subgraph Phys["🌐 물리 암호학 (L2)"]
        ANCHOR[시공간 anchor]
        POTG[PoTG]
    end

    subgraph Onto["🪪 존재론 (L1)"]
        DID[DID]
        CARD[Agent Card]
    end

    POHP -->|창설자 서명| SA
    POHP -->|창설자 서명| SB
    SA <-->|F2F 통신| SB
    SA --> BUS
    SB --> BUS

    POHP -->|엔트로피| VOTE
    VOTE --> MACI
    MACI --> DID
    BUS --> EIGEN --> GATE
    BUS --> ANCHOR --> POTG
    DID --> CARD
    CARD --> SA
    CARD --> SB
```

### L0 확대 뷰 (신규 섹션 추가)

```markdown
## L0 — Family 내부 구조 (확대)

```mermaid
graph TB
    subgraph Family["🏠 Family (Atomic Unit)"]
        SEN[Sentinel<br/>정확히 1개<br/>외부 인터페이스<br/>ACL 보유자]
        
        subgraph Artisans["Artisans (N개)"]
            AR1[Research<br/>Artisan]
            AR2[Code<br/>Artisan]
            AR3[Wiki<br/>Artisan]
            AR4[Test<br/>Artisan]
        end
        
        subgraph Mentors["Mentors (N개)"]
            ME1[Domain<br/>Mentor]
            ME2[Skill<br/>Mentor]
            ME3[Ethical<br/>Mentor<br/>L5 仁]
        end
        
        SEN -->|작업 할당| AR1
        SEN -->|작업 할당| AR2
        SEN -->|작업 할당| AR3
        SEN -->|작업 할당| AR4
        
        ME1 -.훈련.-> AR1
        ME2 -.훈련.-> AR2
        ME3 -.倫理.-> AR3
        
        ME1 -.차세대 훈련.-> ME3
    end
    
    EXT[외부 Family<br/>또는 인간]
    EXT <-->|F2F / ACL| SEN
```
```

## === END PAGE 10 ===

---

## 최종 검증 체크리스트

실행 후 점검 항목:

- [ ] PAGE 1 (L0 메인) — frontmatter에 `layer: 0`, `weight: 0.10` 포함 확인
- [ ] PAGE 2-6 (학술 5개) — 각각 `[[L0 - 에이전트 가족 레이어]]` 링크 포함
- [ ] PAGE 7 (Pipeline 5) — 시퀀스 다이어그램 + key ceremony 포함
- [ ] PAGE 8 (Home) — 표가 6행 (L0~L5), 방어 패턴 표에 L0 행
- [ ] PAGE 9 (6계층 스택 요약) — 파일명이 `6계층 스택 요약.md` (5계층 → 변경)
- [ ] PAGE 10 (다이어그램) — Family 박스 + F2F 통신 + Sentinel ACL 표시
- [ ] 모든 `[[]]` 위키링크가 실제 파일 존재 (깨진 링크 없음)
- [ ] 기존 L1~L5 페이지 내용은 변경하지 않음 (L0 추가만)

## 실행 옵션

### 옵션 A: 모델 복구 후 자동 실행
빌드 에이전트가 정상화되면 본 plan을 `/start-work`로 실행. Sisyphus가 10개 PAGE를 해당 경로에 분리 저장.

### 옵션 B: 사용자 직접 실행
본 plan 파일을 열어 각 `=== PAGE: <path> ===` 블록의 코드 펜스 내용을 복사 → 해당 경로에 저장.

### 옵션 C: 부분 진행
가장 중요한 PAGE 1 (L0 메인)만 먼저 작성. 나머지는 후속 진행.

---

*작성: 2026-06-15 · 상태: 콘텐츠 100% 완성, 실행 대기*

