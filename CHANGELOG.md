# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
with release codenames.

## Codename Convention

Each major release receives a codename reflecting its theme:
- **v1.0.0 "Eden"** — 초기 스냅샷 (2026-06-15)
- **v2.0.0 "Plurality"** ✅ — Weyl & Tang Plurality 프레임워크 영감 (2026-06-15)
- **v2.0.1 "Plurality"** ✅ — QA 심층 리뷰 + 보안/정확성 수정 (2026-06-15)
- **v2.1.0 "Continuum"** (장기) — 연속적 진화, TEE 프로토타입

---

## [2.0.1] - 2026-06-15 - "Plurality" (QA Fixes)

### 보안 수정 (Security)

#### CRITICAL: C1 — Signature Bypass via Forged Fallback Flag
- **문제**: `verify_agent_card`가 `jws_payload.fallback=True` 플래그를 서명 검증 **전**에 체크하여, 공격자가 어떤 서명된 카드든 이 플래그를 추가하면 서명 검증을 건너뛸 수 있었음.
- **수정**: 검증 순서 재설계:
  1. 서명 메타데이터 존재 확인
  2. trust_roots 화이트리스트
  3. **서명된** `exp` 클레임으로 만료 검증 (미서명 `expires_at` 무시)
  4. JWS 서명 검증 (유일한 True 반환 지점)
- **Fallback 모드**: 서명자와 검증자 **모두** crypto가 없을 때만 허용.

#### CRITICAL: C2 — CO-QF Quadratic Property Defeat
- **문제**: CO-QF 매칭이 `cost` (= `vote_credits²`)를 사용 → `sqrt(cost) × sqrt(cost) = credits × credits` → 선형 스케일링으로 QV 보호 무력화.
- **수정**: `vote_credits` (선형)를 사용 → `sqrt(credits_i) × sqrt(credits_j)` → 올바른 sqrt 스케일링.
- **영향**: 5명×4크레딧 시나리오에서 매칭 162.4 → **40.6** (올바른 값).

### 개선 (Changed)

#### IMPORTANT: I2 — `sign_agent_card` Returns Card
- **문제**: in-place 변형만, 반환값 None → 체이닝 불가.
- **수정**: 카드를 반환하여 `verify(sign(card, key))` 패턴 가능.

#### IMPORTANT: I3 — Removed Duplicate `coqf_passed` Assignment
- Dead code 제거 (같은 값을 두 번 할당).

#### IMPORTANT: I1 — Expiry Uses Signed `exp` Claim
- **문제**: `expires_at`가 미서명 메타데이터에 저장 → 변조 가능.
- **수정**: 서명된 JWS payload의 `exp` 클레임 사용 → 변조 시 서명 검증 실패.

### 테스트 강화 (Added)
- `test_e2e.py` L1 검증에 4개 보안 테스트 추가:
  - Tamper detection (signed payload 변조 → 서명 실패)
  - Unsigned metadata ignored (expires_at 변조 무시)
  - Expiry enforcement (signed exp 변조 → 거부)
  - Fallback bypass blocked (fallback 플래그 위조 → 서명 필요)
- Snapshot/restore 패턴 도입으로 테스트 간 상태 누수 방지.

### 검증 (Verified)
- ✅ 모든 보안 테스트 통과 (4/4)
- ✅ YC3 Sybil 저항 유지 (1.28x)
- ✅ CO-QF sqrt-scaling 정확 (40.6 = 10 pairs × 4.06)
- ✅ 기존 E2E 시나리오 호환

---

## [2.0.0] - 2026-06-15 - "Plurality"

### P0 — 필수 업그레이드 (3개 완료)

#### 변경 (Changed)
- **L1 → L1**: 미서명 AgentCard → **JWS (EdDSA) 서명 AgentCard**
  - Ed25519 키페어 자동 생성 (`generate_ed25519_keypair`)
  - `sign_agent_card()` / `verify_agent_card()` API
  - W3C DID Document with Ed25519VerificationKey2020
  - 위변조 탐지, 만료 검증, 신뢰 루트 화이트리스트
- **L3 → L3**: 단순 평균 EigenTrust → **YC3 (Yuma Consensus 3)**
  - Per-bond EMA (α=0.3) 시간 평활화
  - Weight clipping [0.05, 0.95] 장악 방지
  - Stake-weighted median (Sybil 저항 핵심)
  - Sybil 증폭: 10x → **1.28x** (7.8x 개선)
- **L4 → L4**: 표준 Quadratic Voting → **CO-QF (Connection-Oriented QF)**
  - Pairwise matching: `2 × C[i,j] × √(amt_i) × √(amt_j)`
  - L3 EigenTrust → L4 connection matrix 자동 구축
  - Gitcoin 89% 채택 알고리즘 (2025)
  - Sybil 노드 매칭 독점 차단

#### 추가 (Added)
- `a2a/protocol.py`:
  - `generate_ed25519_keypair()`, `sign_agent_card()`, `verify_agent_card()`
  - `did_document_for()` (W3C DID Core 호환)
  - `SignedAgentCard` 클래스, `create_signed_card()` 헬퍼
  - `GovernanceProposal.tally_coqf()` (CO-QF 알고리즘)
- `a2a/event_bus.py`:
  - `EigenTrust` 클래스 YC3 업그레이드
  - `bond_ema`, `stakes` 상태 추가
  - `set_stake()`, `get_bond_ema()`, `get_global_trust_legacy_mean()`
  - `sybil_resistance_factor()` (Sybil 공격 시뮬레이션)
  - `register_agent()` (런타임 에이전트 추가)
- `a2a/agent_base.py`: 자동 서명, `verify_card()`, `get_did_document()`
- `agents/governor.py`: `_build_connection_matrix()`, `tally_legacy_qv()`
- `test_e2e.py`: L1/L3/L4 실제 검증 (더 이상 하드코딩 OK 아님)
- 위키 (Obsidian):
  - `02-Academic-Foundations/W3C DID.md` (신규)
  - `02-Academic-Foundations/Yuma Consensus.md` (신규)
  - `02-Academic-Foundations/Plurality Framework.md` (신규)
  - L1, L3, L4 레이어 페이지에 v2.0.0 섹션 추가

#### 검증 (Verified)
- ✅ 6/6 에이전트 카드 JWS 서명 검증
- ✅ 위변조 탐지 (payload 수정 시 서명 무효)
- ✅ 만료 검증 (exp 타임스탬프)
- ✅ 신뢰 루트 화이트리스트 작동
- ✅ Sybil 10노드 공격 시 1.28x 증폭 (목표 1.5x 이내)
- ✅ Weight clipping [0.05, 0.95] 유지
- ✅ 36개 bond EMA 추적 (6 에이전트)
- ✅ CO-QF 매칭 풀: 10개 기여자 쌍, +172.4 community bond bonus
- ✅ Sybil 노드 관계=0 → 매칭=0 (독점 불가)

#### 호환성 (Compatibility)
- A2A v1.0 (Google, 2026-05-28) 호환
- W3C DID Core Spec 1.0 호환
- RFC 7515 (JWS) 호환
- RFC 8032 (Ed25519) 호환
- v1.0.0 데이터와 하위 호환 (레거시 API 유지)

### P1 — 권장 업그레이드 (5개, 예정)

v2.0.1+ "Plurality P1"에서 진행 예정:
- **P1-4**: DynaTrust Bayesian Smoothing (Sleeper Agent 방어)
- **P1-5**: TrustFlow Topic-Gated Vector Reputation
- **P1-6**: Semaphore v4 LIMT (익명 평판 질의)
- **P1-7**: MACI v3.0 Hash-Chain Tracking
- **P1-8**: A2A v1.0 JSON-RPC Binding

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
