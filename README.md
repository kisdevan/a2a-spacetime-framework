# 🏛️ Human-Centric Web3 A2A AI Spacetime Framework

> *"인간이 빠진 인공지능은 엔트로피가 차단되어 결국 열사(Heat Death)에 다다르는 닫힌 계다."*

인간을 대체 불가능한 엔트로피 공급원(원천 소스)으로 존중하는, 관계 중심의 웹3 A2A 에이전트 생태계 프레임워크.

## 📐 아키텍처 (6계층 스택)

| 레이어 | 이름 | 핵심 사상 | 학술 매핑 |
|--------|------|-----------|-----------|
| **L0** | 에이전트 가족 (Pre-Ontological) | 가족 = 최소 캡슐화 단위 | Tönnies + 유교 家 + Magentic-One |
| **L5** | 궁극의 앵커 (仁) | 인간 = 엔트로피 공급원 | 공자(仁) + Shannon + Landauer |
| **L4** | 사회/정치 | 제곱투표 + 삼권분립 | 루소/몽테스키외/Weyl + Plurality |
| **L3** | 소프트웨어 | 이벤트 드리븐 + 동적 게이팅 | Lamport + EigenTrust + YC3 |
| **L2** | 물리/암호학 | 시공간 인과율 + PoTG | Minkowski + VDF |
| **L1** | 존재론 | Mitdasein + Agent Card | Heidegger + W3C DID + A2A v1.0 |

## 📦 현재 버전

**v2.1.3 "Plurality P1"** — P1 + L0 Family CLI + QA + PyPI + Family-Runtime Bridge (Login Auth)

v1.0.0 "Eden" → v2.0.0 "Plurality" → v2.0.1 QA → v2.1.0 "Plurality P1" → v2.1.1 (L0 Family CLI) → v2.1.2 (QA + PyPI) → v2.1.3 (Bridge + Login Auth) 변경사항은 [CHANGELOG.md](CHANGELOG.md)와 [VERSION](VERSION)을 참조.

### v2.1.0 주요 개선사항

| 레이어 | v1.0.0 | v2.1.0 | 보안/기능 효과 |
|--------|--------|--------|----------------|
| **L0** | (미구현) | **Family 파일럿 CLI (Pure CLI + JSON state)** | Family 생성/조회/서명/F2F/세대교체 |
| **L1** | 미서명 AgentCard | **JWS Ed25519 서명 + A2A v1.0 JSON-RPC (P1-8)** | 위변조 방지, A2A v1.0 호환 |
| **L3** | 단순 가중 평균 | **YC3 + DynaTrust (P1-4) + TrustFlow (P1-5)** | Sybil 증폭 10x→1.28x + 베이지안 동적 신뢰 |
| **L4** | 표준 QV | **CO-QF + MACI v3.0 (P1-7) + Semaphore LIMT (P1-6)** | Sybil 매칭 차단 + 익명 투표 |

## 🚀 빠른 시작

```powershell
# 패키지 설치 (v2.1.2+)
pip install ./agent-ecosystem         # 또는: pip install a2a-spacetime-framework

# A2A MVP 실행
cd agent-ecosystem
$env:PYTHONIOENCODING="utf-8"
python test_e2e.py                    # 6개 레이어 end-to-end 검증

# 런타임 시작
python runtime.py

# Family 파일럿 CLI (v2.1.0+)
a2a-family create --name "Research-Core" --creator-pohp "0xPoHP..."  # 진입점
python -m family --help               # 전체 명령 보기

# 예제 (v2.1.2+)
python examples/01_basic_family.py    # Family 생성 + 서명
python examples/02_f2f_messaging.py   # F2F 메시징
python examples/03_generational_upgrade.py  # 세대교체
python examples/04_export_import_verifyonly.py  # verify-only 모드
```

## 📁 저장소 구조

```
autoresearch/
├── agent-ecosystem/        # 프레임워크 코드 + 위키
│   ├── a2a/                # A2A 프로토콜 (L1, L2, L3)
│   │   ├── protocol.py     # DID, AgentCard, SpacetimeAnchor, JWS, Semaphore, JSON-RPC
│   │   ├── event_bus.py    # EigenTrust, DynaTrust, TrustFlow, Dynamic Gating
│   │   └── agent_base.py
│   ├── family/             # 🆕 v2.1.1: L0 Family 파일럿 CLI
│   │   ├── model.py        # Family, Member, generate_family_did()
│   │   ├── store.py        # JSON 영속성
│   │   ├── crypto.py       # Ed25519 (a2a.protocol 재사용)
│   │   ├── f2f.py          # Family-to-Family 메시징
│   │   ├── cli.py          # argparse 진입점
│   │   └── commands/       # 명령별 구현
│   ├── examples/           # 🆕 v2.1.2: 4개 학습 예제
│   │   ├── 01_basic_family.py
│   │   ├── 02_f2f_messaging.py
│   │   ├── 03_generational_upgrade.py
│   │   ├── 04_export_import_verifyonly.py
│   │   └── README.md
│   ├── pyproject.toml      # 🆕 v2.1.2: PyPI 패키징
│   ├── README.md           # 🆕 v2.1.2: PyPI 패키지 설명
│   ├── obsidian-vault/     # LLM WIKI (40+ 페이지)
│   ├── orchestrator.py     # 메인 오케스트레이터
│   ├── test_e2e.py         # E2E 테스트
│   └── ...
├── .sisyphus/              # 계획/초안 (Prometheus 작업 공간)
├── docs/                   # 추가 문서 (예정)
├── CHANGELOG.md            # 버전별 변경 이력
├── VERSION                 # 현재 버전
└── README.md               # 본 파일
```

## 🔬 검증 상태

2025-2026 산업 표준 기반 검증 완료. 자세한 내용은 [[프레임워크 검증 리포트 2026]] 참조.

## 📜 라이선스

Apache License 2.0 — 자유 사용, 수정, 배포 가능.

## 🗺️ 로드맵

- **v2.0.0 "Plurality"** ✅ — P0 업그레이드 완료 (Signed Cards, YC3, CO-QF)
- **v2.0.1** ✅ — QA 수정 (서명 검증 우회, CO-QF 수학, dead code)
- **v2.1.0 "Plurality P1"** ✅ — DynaTrust, TrustFlow, Semaphore v4, MACI v3.0, A2A JSON-RPC
- **v2.1.1 "Plurality P1"** ✅ — L0 Family 파일럿 CLI + 위키 전면 갱신
- **v2.1.2 "Plurality P1"** ✅ — QA 심층 리뷰 (5 bug fix) + PyPI 패키징 + 4 예제
- **v2.1.3 "Plurality P1"** ✅ — Family-Runtime Bridge + 로그인 인증 (scrypt + 세션 + RBAC + 감사 로그)
- **v2.2.0 "Continuum"** (예정) — TEE heartbeat, F2F 네트워크, Family CLI 서버 모드, 학술 논문
