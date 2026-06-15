# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
with release codenames.

## Codename Convention

Each major release receives a codename reflecting its theme:
- **v1.0.0 "Eden"** — 초기 스냅샷 (2026-06-15)
- **v2.0.0 "Plurality"** (예정) — Weyl & Tang Plurality 프레임워크 영감
- **v2.1.0 "Continuum"** (장기) — 연속적 진화, TEE 프로토타입

---

## [Unreleased]

### 예정 (v2.0.0 "Plurality")

#### P0 — 필수 (호환성)
- **L1**: Signed Agent Cards 도입 (A2A v1.0 엔터프라이즈 호환)
- **L3**: EigenTrust → YC3 (Yuma Consensus 3) 패턴 업그레이드
  - Stake-weighted median
  - Per-bond EMA scaling
  - Weight clipping
- **L4**: 표준 QV → CO-QF (Connection-Oriented Quadratic Funding) 전환

#### P1 — 권장 (신흥 방어)
- **L3**: DynaTrust Bayesian smoothing 추가 (Sleeper Agent 방어)
- **L3**: TrustFlow topic-gated vector reputation 도입
- **L3**: Semaphore v4 LIMT (익명 평판 질의)
- **L4**: MACI v3.0 기능 추적 (hash-chain, 커스텀 gatekeeping)
- **L1**: A2A v1.0 JSON-RPC 바인딩 명시

자세한 내용은 `.sisyphus/plans/v2.0-release-plan.md` 참조.

---

## [1.0.0] - 2026-06-15 - "Eden"

### 초기 스냅샷 (Initial Baseline)

이 버전은 6계층 Human-Centric Web3 A2A AI Spacetime Framework의 첫 공식 릴리스입니다. 검증된 프로토타입 + LLM WIKI를 포함합니다.

#### 추가 (Added)
- **6계층 아키텍처**: L0 (에이전트 가족) ~ L5 (궁극의 앵커)
- **A2A 프로토콜** (`a2a/protocol.py`): DID 생성, Agent Card, SpacetimeAnchor (L1+L2)
- **이벤트 버스** (`a2a/event_bus.py`): EigenTrust 평판 매트릭스, Dynamic Gating, Slashing (L3)
- **에이전트 생태계**: Session Monitor, Knowledge Builder, Improvement Engine, Reporter, Governor, Human Anchor (6개 에이전트)
- **End-to-End 테스트** (`test_e2e.py`): 6개 레이어 전체 검증
- **LLM WIKI** (35개 마크다운 페이지):
  - `01-Layers/`: L0~L5 상세 문서
  - `02-Academic-Foundations/`: 14개 학술 기반 페이지 (Heidegger, Minkowski, Lamport, Weyl, EigenTrust, Shannon, 공자, VDF, zkML&OpML, Magentic-One, MOISE+, DDD, Holacracy, Tönnies)
  - `00-Home/`: 프레임워크 철학, 6계층 스택 요약, 아키텍처 다이어그램, 검증 리포트
  - `04-Pipelines/`: Pipeline 5 (가족 세대교체)
- **L0 Trinity 패턴**: Sentinel (1) + Artisan (N) + Mentor (N) + ACL + 세대교체
- **PoHP 개념**: TEE-captured 생체 신호 → 엔트로피 토큰
- **거버넌스 설계**: MACI + Quadratic Voting + 삼권분립
- **검증 리포트** (2026-06-15): 6개 librarian 에이전트 병렬 리서치 기반

#### 검증 상태 (Verified)
- ✅ A2A MVP: test_e2e.py 6개 레이어 모두 통과
- ✅ EigenTrust: 6개 에이전트 상호 증명 (trust 0.42~0.53)
- ✅ PoTG: 모든 메시지 시공간 앵커링
- ✅ Slashing: 5개 double-vote 슬래싱 감지
- ✅ Quadratic Voting: 10.0 vs 0.0 투표, 80 credit 소비, MACI nullifier 작동
- ✅ PoHP: entropy=0.523, enclave 서명 검증

#### 문서화 (Documented)
- README.md, VERSION, CHANGELOG.md 생성
- LICENSE (Apache 2.0) 추가
- `.gitignore` (secrets, Python artifacts, OS files 제외)
- Obsidian 보관함 ID: `d58ac76245e1ab9c`

#### 알려진 제한사항 (Known Limitations)
- L0은 개념 설계 + 위키 문서화만 (코드 구현 미완료)
- L1 Agent Card에 서명 기능 미구현 (Signed Agent Cards)
- L3 EigenTrust 단순 가중 평균 사용 (YC3 미도입)
- L4 표준 QV 사용 (CO-QF 미도입)
- L5 PoHP 시뮬레이션만 (실제 TEE 하드웨어 연동 미구현)

이 제한사항들은 v2.0.0 "Plurality"에서 해결 예정.

---

## 버전 명명 규칙 (Versioning Scheme)

```
MAJOR.MINOR.PATCH "Codename"

MAJOR: 레이어 아키텍처 변경 또는 대대적 업그레이드
MINOR: 컴포넌트 추가 또는 호환 가능한 업그레이드
PATCH: 문서 수정, 버그 수정
```

### 예시
- `1.0.0 "Eden"` — 초기 스냅샷
- `2.0.0 "Plurality"` — P0+P1 업그레이드 (8개 컴포넌트)
- `2.0.1` — v2.0.0 문서 수정
- `2.1.0 "Continuum"` — TEE 프로토타입, 논문草稿
