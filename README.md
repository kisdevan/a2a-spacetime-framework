# 🏛️ Human-Centric Web3 A2A AI Spacetime Framework

> 🌍 **Languages**: **한국어** (현재) · [English](README.en.md)

> *"인간이 빠진 인공지능은 엔트로피가 차단되어 결국 열사(Heat Death)에 다다르는 닫힌 계다."*

인간을 대체 불가능한 엔트로피 공급원(원천 소스)으로 존중하는, 관계 중심의 웹3 Agent-to-Agent (A2A) 에이전트 생태계 프레임워크. 6계층 스택으로 다자성(Plurality) 에이전트 공화국을 구성한다.

[![Version](https://img.shields.io/badge/version-v2.1.3-blue.svg)](CHANGELOG.md)
[![License](https://img.shields.io/badge/license-Apache%202.0-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-yellow.svg)](https://www.python.org/)
[![Layers](https://img.shields.io/badge/architecture-6%20layers-orange.svg)](#-아키텍처-6계층-스택)

---

## 📐 아키텍처 (6계층 스택)

| 레이어 | 이름 | 핵심 사상 | 학술 매핑 |
|--------|------|-----------|-----------|
| **L0** | 에이전트 가족 (Pre-Ontological) | 가족 = 최소 캡슐화 단위 | Tönnies + 유교 家 + Magentic-One |
| **L1** | 존재론 (Ontological) | Mitdasein + Agent Card | Heidegger + W3C DID + A2A v1.0 |
| **L2** | 물리/암호학 | 시공간 인과율 + PoTG | Minkowski + VDF |
| **L3** | 소프트웨어 | 이벤트 드리븐 + 동적 게이팅 | Lamport + EigenTrust + YC3 |
| **L4** | 사회/정치 | 제곱투표 + 삼권분립 | 루소/몽테스키외/Weyl + Plurality |
| **L5** | 궁극의 앵커 (仁) | 인간 = 엔트로피 공급원 | 공자(仁) + Shannon + Landauer |

---

## 📦 현재 버전

**v2.1.3 "Plurality P1"** — Family CLI + 인증 브릿지 (Login Auth + scrypt + RBAC + Audit Log)

| 버전 | 코드명 | 핵심 | 상태 |
|---|---|---|---|
| v1.0.0 | Eden | 초기 MVP | ✅ |
| v2.0.0 | Plurality | P0 업그레이드 (Signed Cards, YC3, CO-QF) | ✅ |
| v2.0.1 | Plurality | QA 심층 리뷰 | ✅ |
| v2.1.0 | Plurality P1 | DynaTrust + MACI v3.0 + TrustFlow + Semaphore + JSON-RPC | ✅ |
| v2.1.1 | Plurality P1 | L0 Family 파일럿 CLI | ✅ |
| v2.1.2 | Plurality P1 | QA 버그 수정 + PyPI 패키징 + 예제 4종 | ✅ |
| **v2.1.3** | **Plurality P1** | **Family-Runtime Bridge + 로그인 인증** | **✅ 현재** |
| v2.2.0 | Continuum | TEE heartbeat, F2F 네트워크, CLI 서버 모드 (예정) | 🔜 |

변경 상세는 [CHANGELOG.md](CHANGELOG.md) 참조.

---

## 🚀 빠른 시작 (Quick Start)

### 1. 요구사항

- **Python 3.10 이상** ([다운로드](https://www.python.org/downloads/))
- **pip** (Python 설치 시 자동 포함)
- **Git** ([다운로드](https://git-scm.com/downloads))

### 2. 저장소 클론

```bash
git clone https://github.com/<owner>/a2a-spacetime-framework.git
cd a2a-spacetime-framework
```

### 3. 가상환경 생성 (권장)

```bash
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 4. 패키지 설치

```bash
# 저장소 내 패키지 설치 (모든 의존성 자동 설치)
pip install ./agent-ecosystem

# 또는 개발 모드 (소스 수정 시 즉시 반영)
pip install -e ./agent-ecosystem
```

의존성:
- `cryptography>=42.0` (Ed25519 서명, scrypt 해싱)
- `pyflakes>=2.4` (정적 검증, 개발용)

### 5. 설치 확인

```bash
# Family CLI 진입점 확인
a2a-family --version
# 출력: family 2.1.3

# 또는 모듈 직접 실행
python -m family --version
```

---

## 🎯 사용 가이드

### A. Family CLI (L0 — 터미널에서 Family 관리)

Family는 에이전트의 최소 캡슐화 단위. Trinity 구조(Sentinel 1 + Artisan N + Mentor N)를 따른다.

#### A1. Family 생성 + 멤버 구성

```bash
# 새 Family 생성
a2a-family create --name "Research-Core" --creator-pohp "0xPoHPabc123..."

# Trinity 멤버 추가
a2a-family add-member Research-Core --name "Coder-1" --role artisan --capabilities python,review
a2a-family add-member Research-Core --name "Ethics-1" --role mentor --capabilities ethics

# 상태 확인
a2a-family list
a2a-family show Research-Core
```

#### A2. 서명 및 검증 (Ed25519, JWS 호환)

```bash
# Family 키로 서명
a2a-family sign Research-Core --message "proposal #42 ready" --format json

# 서명 검증 (exit code 0 = valid, 2 = invalid)
a2a-family verify Research-Core --message "proposal #42 ready" --signature "<signature_b64>"

# 공개키 추출
a2a-family pubkey Research-Core
```

#### A3. Family-to-Family (F2F) 메시징

```bash
# 두 번째 Family 생성
a2a-family create --name "QA-Family" --creator-pohp "0xPoHPxyz789..."

# 서명된 F2F 메시지 송신
a2a-family f2f send Research-Core QA-Family --message "please review proposal #42"

# 상대방 inbox 조회 (자동 서명 검증)
a2a-family f2f inbox QA-Family
```

#### A4. 세대교체 (Generational Upgrade)

```bash
# v1 → v2 (평판 100% 승계, 계보 영속성)
a2a-family upgrade Research-Core --new-name "Research-Core v2"

# 계보 확인
a2a-family lineage Research-Core
```

### B. 로그인 인증 (v2.1.3 — Family-Runtime Bridge)

scrypt 비밀번호 해싱 + 1시간 세션 토큰 + 3-tier RBAC + 감사 로그.

```bash
# 1. 사용자 등록 (비밀번호 8자 이상)
a2a-family user register --username alice --password password123

# 2. 로그인 (세션 자동 저장)
a2a-family user login --username alice --password password123

# 3. Family 생성 (alice 자동 admin)
a2a-family create --name "My-Family" --creator-pohp "0xPoHPalice..."
# 출력에 "Admin: alice (auto-granted)" 표시

# 4. 권한 부여 (admin만 가능)
a2a-family user register --username bob --password password456
a2a-family user grant My-Family --username bob --role signer

# 5. 현재 사용자 확인
a2a-family user whoami

# 6. 감사 로그 조회
a2a-family user audit
```

**역할 계층** (role hierarchy):

| Role | 권한 |
|---|---|
| `signer` (rank 1) | 서명, 멤버 spawn, F2F 송신 |
| `operator` (rank 2) | signer 권한 + 조회/통계 |
| `admin` (rank 3) | operator + 세대교체, role 부여, 삭제 |

Family 생성자는 **자동 admin**이 됨.

### C. FamilyRuntimeBridge (Python API)

```python
from family.runtime_bridge import FamilyRuntimeBridge

bridge = FamilyRuntimeBridge()

# 로그인
sess = bridge.login("alice", "password123")

# Family 생성 (alice 자동 admin)
fam = bridge.create_family(sess, "Research-Core", "0xPoHPalice")

# 멤버 spawn (signer+ 권한 필요)
agent = bridge.spawn_member(sess, fam.short_id, "Coder-1", "artisan", ["python"])

# Family 서명 (signer+ 권한 필요)
bundle = bridge.sign_as_family(sess, fam.short_id, "proposal ready")

# F2F 메시지 송신
env = bridge.send_f2f(sess, fam.short_id, "QA-Family", "please review")

# 세대교체 (admin 전용)
child = bridge.upgrade_family(sess, fam.short_id, new_name="Research-Core v2")
```

### D. A2A Runtime (L1-L5 전체 스택)

```bash
cd agent-ecosystem
python test_e2e.py        # 6계층 end-to-end 검증
python runtime.py status  # 런타임 상태 출력
python runtime.py cycle   # 전체 주기 1회 실행
```

### D2. 🆕 웹앱 데모 (v2.1.3 — Family Runtime 브라우저 시각화)

Family CLI와 **동일한 Bridge**를 공유하는 FastAPI 웹앱. 브라우저에서 패밀리 생성 / 서명 / F2F / 세대교체 / 감사 로그를 실시간 WebSocket으로 시각화.

```bash
# 의존성 설치
pip install fastapi "uvicorn[standard]"

# 데모 데이터와 함께 기동 (alice/bob + 2개 패밀리 자동 생성)
python webapp\run.py --reset

# 브라우저에서 http://127.0.0.1:8765 접속
```

상세는 **[webapp/README.md](webapp/README.md)** 참조.

### E. 예제 스크립트

```bash
cd agent-ecosystem

python examples/01_basic_family.py                  # Family + 서명
python examples/02_f2f_messaging.py                 # F2F 메시징
python examples/03_generational_upgrade.py          # 세대교체
python examples/04_export_import_verifyonly.py      # Export/Import
python examples/05_runtime_bridge.py                # 🆕 인증 + Bridge end-to-end
```

모든 예제는 분리된 임시 디렉토리를 사용하므로 시스템 `~/.a2a-families/`에 영향을 주지 않음.

---

## 📁 저장소 구조

```
a2a-spacetime-framework/
├── agent-ecosystem/              # 프레임워크 메인
│   ├── a2a/                      # L1-L3 프로토콜
│   │   ├── protocol.py           # DID, AgentCard, JWS, PoTG, Semaphore, JSON-RPC
│   │   ├── event_bus.py          # EigenTrust, DynaTrust, TrustFlow, Dynamic Gating
│   │   └── agent_base.py         # A2AAgent 기본 클래스
│   ├── family/                   # L0 Family CLI
│   │   ├── model.py              # Family, Member, LineageEntry
│   │   ├── store.py              # JSON 영속성
│   │   ├── crypto.py             # Ed25519 (a2a.protocol 재사용)
│   │   ├── f2f.py                # F2F 메시징
│   │   ├── auth.py               # 🆕 v2.1.3: scrypt + 세션 + RBAC
│   │   ├── runtime_bridge.py     # 🆕 v2.1.3: FamilyRuntimeBridge
│   │   ├── cli.py                # argparse 진입점
│   │   └── commands/             # 27+ 명령 구현
│   ├── agents/                   # L4-L5 에이전트 (Governor, Human Anchor, ...)
│   ├── examples/                 # 5개 학습 예제
│   ├── obsidian-vault/           # LLM WIKI (40+ 페이지)
│   ├── runtime.py                # A2ARuntime (6개 기본 에이전트)
│   ├── orchestrator.py           # 메인 오케스트레이터
│   ├── test_e2e.py               # E2E 테스트
│   ├── pyproject.toml            # PyPI 패키징
│   └── README.md                 # PyPI 패키지 설명
├── CHANGELOG.md                  # 버전별 변경 이력
├── VERSION                       # 현재 버전 (2.1.3)
├── LICENSE                       # Apache 2.0
├── webapp/                       # 🆕 v2.1.3: FastAPI 웹앱 데모
│   ├── server.py                 # FastAPI app + lifespan + WebSocket
│   ├── bridge.py                 # Singleton bridge wrapper
│   ├── run.py                    # uvicorn entry + seed
│   ├── routes/                   # auth, families, f2f, crypto, audit
│   ├── static/                   # Vanilla JS + vis-network
│   └── README.md                 # 웹앱 가이드
└── README.md                     # 본 파일
```

### 상태 디렉토리 (`~/.a2a-families/`)

Family CLI의 모든 상태가 저장되는 글로벌 디렉토리.

```
~/.a2a-families/
├── index.json                    # Family lookup index
├── fam-{short_id}.json           # Family state (1개 파일 / Family)
├── keys/
│   ├── fam-{short_id}.pem        # Ed25519 private key (chmod 600)
│   └── fam-{short_id}.pub.pem    # Public key
├── f2f/
│   └── inbox-{short_id}.jsonl    # F2F 메시지 inbox
├── users/                        # 🆕 v2.1.3
│   ├── users.json                # {username -> UserAccount}
│   ├── current_session           # CLI 세션 토큰
│   └── sessions/{token}.json     # 활성 AuthSession
└── audit.jsonl                   # 🆕 v2.1.3 — append-only audit log
```

**오버라이드**: `--home <path>` 옵션 또는 `A2A_FAMILIES_HOME` 환경 변수.

---

## 🧪 검증

### 자동화 테스트

```bash
cd agent-ecosystem

# 1. 정적 분석 (모든 파일 exit 0)
python -m pyflakes a2a/ family/ agents/ runtime.py

# 2. A2A 6계층 end-to-end 시나리오
python test_e2e.py

# 3. 모든 예제 (5개)
Get-ChildItem examples/*.py | ForEach-Object { python $_.FullName }
```

### 검증 결과 (v2.1.3 기준)

- **pyflakes**: 모든 신규/수정 파일 exit 0
- **Family CLI smoke**: 31 시나리오 PASS
- **auth smoke** (v2.1.3): 9 시나리오 PASS
- **bridge integration** (v2.1.3): 10 시나리오 PASS
- **예제 e2e**: 5개 예제 전체 PASS
- **v2.1.0 regression**: `test_e2e.py` MVP COMPLETE 유지

### 수동 검증 시나리오

```bash
# v2.1.3 인증 플로우 통합 테스트
a2a-family user register --username alice --password password123
a2a-family user login --username alice --password password123
a2a-family user whoami                          # admin role 확인
a2a-family create --name "Test" --creator-pohp "0xTest"
a2a-family user audit                           # 감사 로그에 family_create_admin 기록 확인
```

---

## 🩺 트러블슈팅

### Windows에서 깨진 문자 출력 (한글/이모지)

```powershell
$env:PYTHONIOENCODING="utf-8"
$env:PYTHONUTF8="1"
```

PowerShell 프로필에 영구 적용:
```powershell
notepad $PROFILE
# 다음 줄 추가:
# $env:PYTHONIOENCODING="utf-8"
# $env:PYTHONUTF8="1"
```

### `ModuleNotFoundError: No module named 'family'`

`agent-ecosystem/` 디렉토리에서 실행 중인지 확인:
```bash
cd agent-ecosystem
python -m family --help
```

또는 패키지 설치 후 진입점 사용:
```bash
pip install ./agent-ecosystem
a2a-family --help
```

### `cryptography` import 에러

버전이 너무 오래된 경우:
```bash
pip install --upgrade cryptography
# 최소 요구: cryptography >= 42.0
# 권장: cryptography >= 46.0
```

### Family state가 꼬였을 때 초기화

```bash
# 상태 디렉토리 경로 확인
python -c "from family.store import default_base_dir; print(default_base_dir())"

# 백업 후 초기화
mv ~/.a2a-families ~/.a2a-families.backup
# 이제 깨끗한 상태로 시작
```

### `gh CLI` 설치 확인 (이 리포지토리 기여 시)

```bash
gh --version
# 설치 안 된 경우:
# winget install --id GitHub.cli (Windows)
# brew install gh (macOS)
```

### 세션 토큰 만료

v2.1.3 세션은 1시간 TTL. 만료 시 자동 거부됨:
```bash
a2a-family user whoami
# (session expired or invalid) → 재로그인:
a2a-family user login --username <name> --password <pw>
```

### `permission denied` on `keys/*.pem`

```bash
# Windows
icacls keys\fam-*.pem /inheritance:r /grant:r "$env:USERNAME:(R)"

# macOS / Linux
chmod 600 ~/.a2a-families/keys/fam-*.pem
```

---

## 📜 라이선스

[Apache License 2.0](LICENSE) — 자유 사용, 수정, 배포 가능. 상업적 이용 가능.

---

## 🤝 기여

이 프로젝트는 오픈소스입니다. 이슈/PR 환영.

### 기본 흐름

1. Fork & clone
2. 브랜치 생성: `git checkout -b feature/<name>`
3. 커밋 (semantic message)
4. `python -m pyflakes` + `python test_e2e.py` 통과 확인
5. PR 생성

### 커밋 메시지 컨벤션

```
<type>(<layer>): <subject>

- type: feat | fix | docs | refactor | test | chore
- layer: L0 | L1 | L2 | L3 | L4 | L5 | core | docs
```

예시:
```
feat(L0): add scrypt-based password hashing
fix(L1): correct JWS verification bypass
docs(L0): update Family CLI usage examples
```

---

## 🗺️ 로드맵

- **v2.0.0 "Plurality"** ✅ — P0 업그레이드 (Signed Cards, YC3, CO-QF)
- **v2.0.1** ✅ — QA 수정 (서명 검증 우회, CO-QF 수학, dead code)
- **v2.1.0 "Plurality P1"** ✅ — DynaTrust, TrustFlow, Semaphore v4, MACI v3.0, A2A JSON-RPC
- **v2.1.1 "Plurality P1"** ✅ — L0 Family 파일럿 CLI + 위키 전면 갱신
- **v2.1.2 "Plurality P1"** ✅ — QA 심층 리뷰 (5 bug fix) + PyPI 패키징 + 4 예제
- **v2.1.3 "Plurality P1"** ✅ — Family-Runtime Bridge + 로그인 인증 (scrypt + 세션 + RBAC + 감사 로그)
- **v2.2.0 "Continuum"** 🔜 — TEE heartbeat, F2F 네트워크, Family CLI 서버 모드, 학술 논문

---

## 📚 더 읽기

- **[CHANGELOG.md](CHANGELOG.md)** — 버전별 상세 변경 이력
- **[agent-ecosystem/README.md](agent-ecosystem/README.md)** — PyPI 패키지 설명
- **[agent-ecosystem/family/README.md](agent-ecosystem/family/README.md)** — Family CLI 상세 가이드
- **[agent-ecosystem/examples/README.md](agent-ecosystem/examples/README.md)** — 예제 학습 가이드
- **[agent-ecosystem/obsidian-vault/](agent-ecosystem/obsidian-vault/)** — LLM WIKI (40+ 페이지)
  - [v2.1.3 Family-Runtime Bridge (Login Auth)](agent-ecosystem/obsidian-vault/00-Home/v2.1.3%20Family-Runtime%20Bridge%20%28Login%20Auth%29.md)
  - [v2.1.2 Family CLI 검증 리포트](agent-ecosystem/obsidian-vault/00-Home/v2.1.2%20Family%20CLI%20검증%20리포트.md)
  - [L0 - 에이전트 가족 레이어](agent-ecosystem/obsidian-vault/01-Layers/L0%20-%20에이전트%20가족%20레이어.md)

---

## 📞 연락

- **Issues**: [GitHub Issues](../../issues)
- **Discussions**: [GitHub Discussions](../../discussions)

---

<p align="center">
  <sub>Built with 🌿 by the A2A Spacetime Framework contributors.</sub>
</p>
