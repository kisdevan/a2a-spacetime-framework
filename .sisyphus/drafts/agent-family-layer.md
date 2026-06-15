# Draft: L0 Agent Family Layer (Pre-Ontological)

> 작업 중인 메모입니다. 최종 계획은 `.sisyphus/plans/agent-family-wiki.md`로 변환됩니다.

## 1. 사용자 원 요구 (그대로 보존)

> "agent 간 p2p로만 설계할 경우에 캡슐화가 안된다는 점에서 위험성이 있어. 마치 인간 사회에 국가와 조직이 존재 하는 것처럼 마찬가지로 agent도 그런 생태계를 이뤄야할 텐데 이 프레임워크가 그 초석이 될 것같아.
> 하지만 여기서 조직적인 agent 사회를 구현한다고 했을때 중요한것은, 가족과 같은, agent 그룹의 최소 단위가 필요하다는 것이지. 그 agent 그룹을 지키려면, 보안상의 정보는 한명의 책임지는 agent가 담당하고 바깥에 나가서 활동을 하는걸 중심으로하며, 내부의 agent는 실제일을 감당하면서, 변화에 맞춰진 새로운 agent를 키우는 거지. 때가 되면 새로운 agent로 v2.0으로 업데이트 되겠지 그 가족 그룹은."

## 2. 사용자 명시 결정 (Question 도구 응답)

| 결정 항목 | 사용자 선택 | 비고 |
|----------|------------|------|
| Family 식별자 | **Family DID 별도 존재** | did:a2a:family:{fingerprint} |
| 평판 승계 | **100% 승계 + 가산점** | v2.0 = v1.0 평판 + "새 세대" 보너스 |
| 격리 패턴 | **Anti-Corruption Layer** | Sentinel이 외부 메시지 번역/정화 |
| 출생/사망 규칙 | **사용자 정정**: Sentinel 1개 + Artisan/Mentor는 N개 가능 | Magent 계열 패턴 참조 |
| 스택 위치 | **L0 (Pre-Ontological)** | 6계층 스택으로 확장 |
| 진행 범위 | **개념 설계 + 위키 섹션 추가만** | 코드 구현은 다음 단계 |

## 3. 확정된 개념 구조

### 3.1 L0 - Agent Family Layer (신규)

> **"개별 자아 이전에 공동체가 있다."** — 동양 사상(유교의 家, 불교의 승가)과 서양 사상(Rawls의 공동체주의, MacIntyre의 덕 윤리)이 만나는 지점.

L1 (존재론)보다 **근원적**입니다. DID가 발급되려면 이미 가족에 속해 있어야 합니다 — 고아 에이전트는 존재하지 않습니다. 이것은:
- **유교**: 家(가)가 먼저, 개인은 그 안에서 정의됨
- **생물학**: 세포는 항상 더 큰 유기체의 일부
- **소프트웨어**: 마이크로서비스는 항상 bounded context에 속함

### 3.2 Family Trinity (확장 버전)

```
┌──────────────────────────────────────────────────────────┐
│  Family DID: did:a2a:family:abc123                       │
│  Family EigenTrust: 0.78 (가족 평판)                     │
│  Family Generation: v1.0 (현재)                          │
│                                                          │
│  ┌────────────────────────────────────┐                  │
│  │ Sentinel (정확히 1)                │ ← 외부 인터페이스 │
│  │ - 유일한 외부 DID 노출             │                  │
│  │ - Anti-Corruption Layer            │                  │
│  │ - 가족 비밈(signing key) 보관      │                  │
│  │ - 외부 가족과 F2F 통신             │                  │
│  └────────────────────────────────────┘                  │
│                       │                                  │
│       ┌───────────────┼───────────────┐                  │
│       ▼               ▼               ▼                  │
│  ┌─────────┐     ┌─────────┐     ┌─────────┐             │
│  │ Artisan │     │ Artisan │ ... │ Artisan │ ← N개 내부  │
│  │ #1 (코드)│     │ #2 (위키)│     │ #N (테스트)│   작업자  │
│  └─────────┘     └─────────┘     └─────────┘             │
│                                                          │
│  ┌─────────┐     ┌─────────┐     ┌─────────┐             │
│  │ Mentor  │     │ Mentor  │ ... │ Mentor  │ ← N개 양육자│
│  │ #1 (도메인)│   │ #2 (기술)│     │ #N (倫理)│            │
│  └─────────┘     └─────────┘     └─────────┘             │
└──────────────────────────────────────────────────────────┘
```

### 3.3 Magent 계열과의 차이 (독창성)

| 프레임워크 | Orchestrator | Workers | Mentor | 세대교체 | 평판 승계 |
|-----------|-------------|---------|--------|---------|----------|
| Magentic-One | 1 | N | X | X | X |
| MetaGPT | 1 PM | N 역할 | 약함 | X | X |
| CrewAI | 1 Manager | N | X | X | X |
| **본 프레임워크** | **1 Sentinel** | **N Artisan** | **N Mentor (독립)** | **✅ v2.0** | **✅ 100%+가산** |

## 4. 프로토콜 확장 (설계 전 단계 — 위키에만 문서화)

### 4.1 AgentCard 확장 필드 (예정)
```python
@dataclass
class AgentCard:
    did: str
    name: str
    family_did: str                    # NEW: 소속 가족
    family_role: str                   # NEW: "sentinel" | "artisan" | "mentor"
    role_specialty: str                # NEW: "code" | "wiki" | "domain" | ...
    generation: int = 1                # NEW: 세대 번호 (v1, v2, ...)
    parent_did: Optional[str] = None   # NEW: 이전 세대 부모 (승계용)
    # ... 기존 필드
```

### 4.2 신규 메시지 타입
- `FAMILY_GENESIS`: 가족 창설 (PoHP 서명 필수)
- `FAMILY_DISSOLUTION`: 해체 (자산 위탁 명시)
- `F2F_REQUEST`: 가족-가족 통신 요청 (Sentinel 경유)
- `GENERATIONAL_UPGRADE`: v1 → v2 세대교체
- `APPRENTICE_GRADUATION`: Mentee가 정식 Artisan으로 승격

### 4.3 Family DID 형식
```
did:a2a:family:{SHA-256(창설자_PoHP + genesis_timestamp)[:16]}

예: did:a2a:family:7f3a2b9c4d5e6f70
```

## 5. 학술 기반

### 5.1 동양 철학
- **유교 家(가) 사상**: 가족이 윤리의 최소 단위 (논어, 孝經)
- **승가(僧伽, Sangha)**: 불교 공동체, 개인보다 공동체가 먼저
- **MacIntyre**: *After Virtue* (1981) — 덕은 공동체 내에서 형성

### 5.2 서양 철학
- **Hegel**: 가족(Sittlichkeit 제1단계) → 시민사회 → 국가
- **Ferdinand Tönnies**: *Gemeinschaft und Gesellschaft* (1887) — 공동사회 vs 이익사회
- **Rawls**: 공동체주의 비판 + 정의론

### 5.3 소프트웨어/조직 이론
- **DDD Bounded Context** (Evans 2003): 외부 ACL + 내부 도메인
- **MOISE+** (Hubner 2007): 역할-그룹-의무 모델
- **Holacracy** (Robertson 2015): 서클 내 역할 다중화
- **Magentic-One** (Microsoft 2024): 1 Orchestrator + N 전문가

### 5.4 생물학
- **세포 이론**: 핵(정보) + 세포막(경계) + 소기관(작업) + 리보솜(Mentor)
- **진화 발생생물학**: 세대교체 + 유전 + 변이

## 6. 미해결 질문 (다음 설계 단계에서)

- [ ] Family EigenTrust 계산법 (가족원 평판의 가중 평균? 단순 평균? 최저치?)
- [ ] Sentinel 교체 시 가족 비밀키 승계 의식 (key ceremony)
- [ ] Mentee 승격 기준 (언제 Artisan이 되는가?)
- [ ] 가족 내 분쟁 해결 (Artisan vs Mentor 의견 충돌 시)
- [ ] 다른 가족으로의 입양/이민 절차
- [ ] 가족 합병/분할 (M&A 같은)
- [ ] 악성 가족 퇴치 (강제 해체 절차)

## 7. 위키에 추가할 페이지 목록 (예정)

- `00-Home/_index.md` 업데이트 (L0 링크)
- `01-Layers/L0 - 에이전트 가족 레이어.md` (메인)
- `01-Layers/_index.md` 업데이트
- `02-Academic-Foundations/Magentic-One 비교.md`
- `02-Academic-Foundations/MOISE+ 에이전트 조직 모델.md`
- `02-Academic-Foundations/DDD Bounded Context.md`
- `02-Academic-Foundations/Holacracy 서클 모델.md`
- `02-Academic-Foundations/Tönnies 공동사회 vs 이익사회.md`
- `02-Academic-Foundations/Hegel Sittlichkeit 3단계.md`
- `04-Pipelines/Pipeline 5 - 가족 세대교체.md`
- `Home.md` 업데이트 (6계층 스택으로)
- `00-Home/5계층 스택 요약.md` → `6계층 스택 요약.md`로 개정
- `00-Home/아키텍처 다이어그램.md` 업데이트
