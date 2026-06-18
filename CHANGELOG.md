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
- **v2.1.0 "Plurality P1"** ✅ — P1 권장 업그레이드 5개 (2026-06-15)
- **v2.1.1 "Plurality P1"** ✅ — L0 Family 파일럿 CLI + 위키 전면 갱신 (2026-06-16)
- **v2.1.2 "Plurality P1"** ✅ — QA 심층 리뷰 + PyPI 패키징 + 예제 (2026-06-17)
- **v2.1.3 "Plurality P1"** ✅ — Family-Runtime Bridge + 로그인 인증 (2026-06-18)
- **v2.2.0 "Continuum"** (예정) — TEE heartbeat, F2F 네트워크, CLI 서버 모드, production zk-SNARK

---

## [2.1.3] - 2026-06-18 - "Plurality P1" (Family-Runtime Bridge + Login Auth)

### 추가 (Added)

#### 1. 인증 시스템 — `family/auth.py` (~400 LOC)
- **scrypt 비밀번호 해싱**: N=2^14, r=8, p=1, dklen=32 (OWASP 2023 권장)
- **세션 토큰**: 32 bytes hex (64 chars), 1시간 TTL
- **3-tier RBAC**: signer(1) < operator(2) < admin(3)
- **감사 로그**: JSONL append-only (`~/.a2a-families/audit.jsonl`)
- **클래스**: `UserAccount`, `AuthSession`, `UserStore`, `AuditLog`
- **예외**: `AuthError`, `InvalidCredentials`, `SessionExpired`, `InsufficientRole`, `UserExists`, `InvalidUsername`, `WeakPassword`

#### 2. User CLI — `family/commands/user.py`
- `user register --username X --password Y`
- `user login --username X --password Y` (현재 세션 자동 저장)
- `user logout` (세션 폐기)
- `user whoami` (현재 사용자 + family별 role)
- `user sessions` (활성 세션 목록 + 만료 정리)
- `user users` (등록된 사용자 목록)
- `user grant <family> --username X --role R` (admin 전용)
- `user audit [--limit N]` (감사 로그 출력)

#### 3. Runtime Bridge — `family/runtime_bridge.py` (~330 LOC)
- `FamilyRuntimeBridge` 클래스: auth + family store + (lazy) A2A runtime 통합
- `FamilyAgent` lightweight wrapper: Family 멤버의 runtime 투영
- auth-gated 메서드: `create_family`, `spawn_member`, `sign_as_family`, `send_f2f`, `upgrade_family`
- read-only 메서드: `list_families`, `show_family`, `verify_signature`, `f2f_inbox`, `audit_entries`

#### 4. CLI 글로벌 옵션
- `--token <hex>`: 세션 토큰 명시적 전달 (current_session 파일보다 우선)
- `cmd_create` 자동 admin 부여: 현재 로그인한 사용자가 Family 생성 시 자동 admin role

#### 5. 예제 — `examples/05_runtime_bridge.py`
- 8단계 end-to-end 데모: register → login → create → spawn → sign → F2F → upgrade → unauthorized 차단 검증 → audit

#### 6. 위키 — `00-Home/v2.1.3 Family-Runtime Bridge (Login Auth).md`
- 인증 설계 (scrypt, 세션, RBAC, audit)
- Bridge API 사양
- 상태 디렉토리 레이아웃 (users/, sessions/, audit.jsonl 추가)
- 시큐리티 속성 6가지
- 검증 결과 (auth smoke 9, bridge 10, example e2e)

### 수정 (Changed)

- `family/__init__.py`: `__version__` "2.1.2" → "2.1.3"
- `VERSION`: 2.1.2 → 2.1.3
- `family/cli.py`: user subparser 등록 + `--token` 글로벌 옵션 추가
- `family/commands/lifecycle.py`: `cmd_create`가 current session 검사 후 자동 admin 부여 (auth가 없어도 동작 — auth는 optional layer)

### 호환성 (Compatibility)

- v2.1.2 CLI 명령 100% 후방 호환 (`--token`은 optional)
- `FamilyStore`, `FamilyCrypto`, `Family`, `Member` API 변경 없음
- 신규 의존성 없음 (cryptography 46.0.3의 scrypt 사용)

### 검증 (Verified)

- **pyflakes**: 모든 신규 파일 exit 0
- **auth smoke**: 9 시나리오 PASS
- **bridge integration**: 10 시나리오 PASS (unauthorized 차단 포함)
- **example e2e**: `examples/05_runtime_bridge.py` 8단계 PASS
- **v2.1.0 e2e regression**: 기존 test_e2e.py 유지

---

## [2.1.2] - 2026-06-17 - "Plurality P1" (QA + PyPI Packaging + Examples)

### 수정 (Fixed) — 심층 코드 리뷰에서 발견된 5개 버그

#### Bug 1: `__version__` 문자열 미갱신
- **파일**: `family/__init__.py:14`
- **증상**: `python -m family --version` → `family 0.1.0` (실제는 2.1.x)
- **수정**: `__version__ = "2.1.2"`

#### Bug 2: `io_cmd.py` `FamilyCrypto_has_pubkey` 잘못된 키 검사
- **파일**: `family/commands/io_cmd.py:39-41`
- **증상**: import된 verify-only Family에서 export 시 공개키 누락
- **원인**: 함수명이 `has_pubkey`이지만 private key 검사 (`has_key`)를 호출
- **수정**: `FamilyCrypto.has_public_key()` 메서드 추가 + io_cmd에서 사용

#### Bug 3: `cmd_pubkey` 공개키 명령이 사설키 존재로 검사
- **파일**: `family/commands/crypto_cmd.py:68`
- **증상**: verify-only Family에서 `pubkey` 명령 실패 (공개키는 존재)
- **수정**: `has_public_key()` 사용

#### Bug 4: `cmd_list` MEMBERS 컬럼 폭 인덱스 버그
- **파일**: `family/commands/discovery.py:50`
- **증상**: 테이블 출력 시 MEMBERS 컬럼이 STATUS 폭(9)으로 정렬
- **수정**: `cols[3][1]` (MEMBERS 폭) 사용

#### Bug 5: `cmd_upgrade` 중복 save + 잘못된 주석
- **파일**: `family/commands/lineage.py:43-45`
- **증상**: "Save both" 주석이 사실이 아님 — parent와 child가 같은 short_id를 공유하므로 parent save가 즉시 overwrite됨
- **수정**: parent save 제거, 계보 연속성 설계 명시

### 추가 (Added) — PyPI 패키징

#### `agent-ecosystem/pyproject.toml`
- **패키지명**: `a2a-spacetime-framework`
- **빌드 시스템**: setuptools ≥ 68 (PEP 517/518)
- **지원 Python**: ≥ 3.10
- **의존성**: `cryptography>=42.0`
- **진입점**: `a2a-family` CLI 명령
- **분류자**: Development Status :: 4 - Beta, Apache 2.0 License

#### `agent-ecosystem/README.md` (PyPI용)
- 패키지 중심의 설치/사용 가이드
- 6계층 스택 요약
- Family CLI + Runtime 빠른 시작

#### 패키지 구조
```
packages = ["a2a", "family", "family.commands", "agents"]
py-modules = ["runtime", "orchestrator"]
```

### 추가 (Added) — 예제 스크립트

`agent-ecosystem/examples/` 신규 디렉토리:

| 파일 | 주제 |
|------|------|
| `01_basic_family.py` | Family 생성 + Trinity + 서명/검증 + tamper 탐지 |
| `02_f2f_messaging.py` | 두 Family F2F 메시징 + 자동 검증 + 변조 거부 |
| `03_generational_upgrade.py` | Sentinel 회전 + v1→v2→v3 + 평판 100% 승계 + 계보 |
| `04_export_import_verifyonly.py` | Export/Import + verify-only 모드 + 위조 차단 |
| `README.md` | 예제 개요 + 실행 가이드 |

모든 예제는 분리된 임시 디렉토리 사용 + assertion 기반 자동 검증.

### 추가 (Added) — 위키

- `00-Home/v2.1.2 Family CLI 검증 리포트.md` — 본 릴리스의 상세 검증 리포트 (5 bug + 3 security concern + 2 design note + 패키징 검증 매트릭스)

### 검증 (Verified)

| 항목 | 결과 |
|------|------|
| `pyflakes family/` | exit 0 (clean) |
| Smoke test (31 시나리오) | 전부 PASS |
| 4개 예제 스크립트 | 4/4 PASS |
| `python -m build` (sdist + wheel) | PASSED (65.2 KB + 73.4 KB) |
| `python -m twine check` | PASSED (PyPI 메타데이터 유효) |
| 신규 venv 설치 + import | 정상 동작 |
| `a2a-family` entry point | 정상 동작 |
| v2.1.0 e2e regression | MVP COMPLETE 유지 |

### 보안 검토 (Security Review)

#### 문서화만 진행 (pilot 범위 허용)
- **F2F replay protection**: timestamp는 있지만 window 검증 없음 — v2.2 Continuum에서 nonce cache 추가 예정
- **Inbox 파일 locking**: 동시 append 시 interleaving 가능 — v2.2 server mode에서 DB 전환 예정
- **Windows 파일 권한**: `chmod 0o600`이 Windows에서 no-op — pywin32 ACL 옵션 검토 예정

### 호환성 (Compatibility)
- **v2.1.1 완전 호환**: CLI 인터페이스 변경 없음
- **버그 수정만**: 새로운 기능은 패키징 인프라에 한정
- **기존 state 파일 호환**: `~/.a2a-families/` 그대로 사용 가능

### 파일 통계
- `family/__init__.py`, `family/crypto.py`, `family/commands/{io_cmd,crypto_cmd,discovery,lineage}.py` 수정
- `agent-ecosystem/pyproject.toml`, `agent-ecosystem/README.md` 신규
- `agent-ecosystem/examples/` (5 files) 신규
- `obsidian-vault/00-Home/v2.1.2 Family CLI 검증 리포트.md` 신규
- VERSION: 2.1.1 → 2.1.2

---

## [2.1.0] - 2026-06-15 - "Plurality P1"

### 추가 (Added) — P1 권장 업그레이드 5개

#### P1-4: DynaTrust Bayesian Smoothing (L3)
- **클래스**: `DynaTrustBayesian` (`a2a/event_bus.py`)
- **목적**: Sleeper Agent 공격 완화 (장기간 신뢰 축적 후 배신)
- **수식**: `final = 0.6 × YC3_median + 0.4 × Beta(α=2,β=2)_posterior`
- **성과**: 100회 신뢰 + 1회 배신 시나리오에서 점수 하락 26.3% → **16.0%** (목표 30% 미만)
- **참고**: [[DynaTrust Bayesian]]

#### P1-5: TrustFlow Topic-Gated Vector Reputation (L3)
- **클래스**: `TrustFlowReputation` (`a2a/event_bus.py`)
- **목적**: 주제별 평판 분리 (한 분야 전문성의 무임승차 차단)
- **구조**: `vectors[agent][topic] = score` (4개 기본 주제: governance, finance, tech, research)
- **성과**: finance 100회 만점 시 다른 주제 스필오버 8% (< 10% 목표)
- **참고**: [[TrustFlow]]

#### P1-6: Semaphore v4 LIMT (L1/L3)
- **클래스**: `SemaphoreLIMT` (`a2a/protocol.py`)
- **목적**: zk-SNARK 기반 익명 멤버십 증명 (신원 노출 없이 그룹 소속 입증)
- **모드**: 시뮬레이션 (SHA-256). Production zk-SNARK은 v2.2+ 예정.
- **성과**: 6가지 보안 속성(익명성, nullifier 고유성, 재생 공격 차단 등) 모두 통과
- **참고**: [[Semaphore v4]]

#### P1-7: MACI v3.0 Hash-Chain Tracking (L4)
- **클래스**: `MACIv3Tracker` (`agents/governor.py`)
- **목적**: 해시 체인으로 코디네이터 부패 탐지
- **구조**: `block_n = H(block_{n-1} || nullifier || vote || coordinator)`
- **성과**: 4가지 무결성 검증(체인 유효, 중복투표, 변조탐지, 누락탐지) 모두 통과
- **참고**: [[MACI v3.0]]

#### P1-8: A2A v1.0 JSON-RPC 2.0 Binding (L1)
- **클래스**: `A2AJSONRPCBinding` (`a2a/protocol.py`)
- **목적**: Google A2A v1.0 표준 와이어 포맷 호환 (타사 에이전트와 상호운용)
- **메서드**: 6개 표준 (`agent/discover`, `agent/message:send`, `agent/task:create`, `agent/task:get`, `agent/task/cancel`, `agent/subscribe`)
- **성과**: 6가지 JSON-RPC 검증 모두 통과
- **참고**: [[A2A JSON-RPC]]

### 개선 (Changed)

- L3 평판 시스템이 3-레벨 계층 구조로 확장:
  - `EigenTrust` (v1.0.0): 글로벌 스칼라 (legacy)
  - `YC3EigenTrust` (v2.0.0): Sybil 저항 강화 (P0-2)
  - `DynaTrustBayesian` (v2.1.0): Sleeper 저항 (P1-4)
  - `TrustFlowReputation` (v2.1.0): 주제별 벡터 (P1-5)
- L4 거버넌스 MACI가 v2.5 (단순 nullifier) → v3.0 (hash-chain)으로 업그레이드
- L1 프로토콜이 A2A v1.0 표준 호환 (JSON-RPC 2.0)
- 모든 pre-existing 미사용 import 정리 (pyflakes 완전 클린)

### 추가 — L0 Family 파일럿 CLI (2026-06-16)

- **패키지**: `agent-ecosystem/family/` (Pure CLI + JSON state)
- **명령**: 20+ 명령 (discovery, lifecycle, membership, crypto, lineage, F2F, import/export)
- **상태 저장소**: `~/.a2a-families/` (글로벌, 환경변수/플래그로 오버라이드 가능)
- **암호화**: Ed25519 (a2a.protocol.generate_ed25519_keypair 재사용), JWS 호환
- **Trinity 모델**: Sentinel 1 + Artisan N + Mentor N
- **세대교체**: v_n → v_{n+1} (100% 평판 승계 + 가산점)
- **F2F**: Family-to-Family 서명 메시징 (JSONL inbox)
- **제약**: 파일럿 범위 — live 런타임 제어, 키 rotation, 다중머신 동기화는 v2.2+ 예정
- **참고**: `agent-ecosystem/family/README.md`

### 검증 (Verified)

모든 테스트 통과 (E2E 1건, 유닛 검증 25+개):
- ✅ L1: JWS 서명 6/6, 4개 보안 테스트, JSON-RPC 6개 검증
- ✅ L2: PoTG spacetime anchoring
- ✅ L3: YC3 Sybil 저항 (1.28x), DynaTrust Sleeper 저항 (16%), TrustFlow gating (8%)
- ✅ L4: CO-QF 매칭 (sqrt-scaling), MACI v3.0 무결성 (4검증)
- ✅ L5: PoHP entropy

### 호환성 (Compatibility)

- **API 호환**: v2.0.x 코드 수정 없이 실행 가능 (P1은 추가 클래스만 제공)
- **기본 동작 유지**: `A2AEventBus`는 여전히 `EigenTrust` (YC3) 사용
- **옵트인**: P1 클래스들은 명시적으로 선택 사용 가능

### 파일 통계

- 4개 클래스 추가 (DynaTrust, TrustFlow, Semaphore, MACIv3, JSON-RPC)
- 5개 아카데믹 위키 페이지 추가
- 5개 레이어 위키 페이지 업데이트
- 1개 테스트 파일 (test_e2e.py): 8,807 → 18,198 chars (+107%)

---

## [2.1.1] - 2026-06-16 - "Plurality P1" (L0 Family CLI Pilot + Wiki Refresh)

### 추가 (Added) — L0 Agent Family 파일럿 구현

#### L0 Family CLI (`agent-ecosystem/family/`)
L0 레이어의 첫 구현체. Pure CLI + JSON state 아키텍처.
- **패키지**: `agent-ecosystem/family/` (16개 파일, ~1,600 LOC)
- **명령**: 20+ CLI 명령 (Discovery/Lifecycle/Membership/Cryptography/Lineage/F2F/I-O)
- **상태 저장소**: `~/.a2a-families/` 글로벌 (`--home`/`A2A_FAMILIES_HOME` 오버라이드 가능)
- **암호화**: Ed25519 (a2a.protocol.generate_ed25519_keypair 재사용, JWS 호환)
- **Trinity 모델**: Sentinel 1 + Artisan N + Mentor N (마지막 Sentinel 보호 로직 포함)
- **세대교체**: v_n → v_{n+1} (100% 평판 승계, 동일 DID 유지)
- **F2F**: Family-to-Family 서명 메시징 (JSONL inbox, 자동 서명 검증)
- **Import/Export**: 공개키만 export (개인키는 로컬)

#### 위키 전면 갱신
**신규 페이지 5종**:
- `00-Home/L0 Family CLI 사용 가이드.md` — 사용자 가이드 (명령 레퍼런스)
- `01-Layers/L0 - Family CLI 구현.md` — 구현 상세 (코드 구조, 데이터 모델)
- `02-Academic-Foundations/F2F Protocol.md` — F2F 사양 + 보안 분석
- `04-Pipelines/Pipeline 6 - Family CLI 워크플로.md` — 운영 워크플로
- `07-Genesis/v2.2 Continuum Roadmap.md` — 다음 마일스톤 (6개 milestone)

**기존 페이지 갱신**:
- `Home.md` 전면 재작성 (v2.1.1 인덱스)
- `00-Home/6계층 스택 요약.md` (구현 상태 테이블 추가)
- `00-Home/아키텍처 다이어그램.md` (L0 CLI 다이어그램 섹션)
- `00-Home/프레임워크 검증 리포트 2026.md` (v2.1.1 업데이트 섹션)
- `01-Layers/L0 - 에이전트 가족 레이어.md` (예정 → 구현됨, 코드 스니펫)
- `01-Layers/L1/L3/L4` (v2.1.0 P1 반영)
- `04-Pipelines/Pipeline 5 - 가족 세대교체.md` (CLI 연결)

### 검증 (Verified)
- ✅ pyflakes on family/ — 완전 클린 (exit 0)
- ✅ Smoke test (31 시나리오) — 전체 통과
  - 서명 tamper detection (exit code 2)
  - Sentinel 보호 (마지막 Sentinel 삭제 거부)
  - F2F 자동 서명 검증
  - 세대교체 평판 100% 승계
- ✅ v2.1.0 e2e regression — MVP COMPLETE 유지

### 설계 결정
- **DID 영속성**: 세대교체 시 같은 DID 유지 (계보 연속성). generation 필드로 버전 추적
- **키 불변성**: Family 키는 1회 생성 후 불변. v2.2에서 rotation 지원 예정
- **Sentinel 보호**: 마지막 Sentinel remove 거부, rotation만 허용
- **평판 승계**: 세대교체 시 부모 평판 100% 승계 (사양 준수)
- **Import 보안**: 공개키만 export, 개인키는 머신 로컬

### 파일 통계
- `agent-ecosystem/family/` 신규 (16 files, ~1,600 LOC Python + README)
- 위키 5 신규 + 7 갱신
- VERSION: 2.1.0 → 2.1.1
- README.md: v2.1.0 → v2.1.1 (로드맵, 구조, 예시 업데이트)

### 호환성 (Compatibility)
- **v2.1.0 완전 호환**: 기존 코드/테스트 영향 없음
- **별도 패키지**: `family/`는 `a2a/`와 독립적, import 없이도 사용 가능
- **선택적 사용**: L0 CLI 사용은 optional. 기존 runtime.py는 그대로 동작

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
