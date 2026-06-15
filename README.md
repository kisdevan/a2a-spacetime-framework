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

**v1.0.0 "Eden"** — 초기 스냅샷 (6계층 아키텍처 + A2A MVP + LLM WIKI)

최신 릴리스 정보는 [CHANGELOG.md](CHANGELOG.md)와 [VERSION](VERSION)을 참조.

## 🚀 빠른 시작

```powershell
# A2A MVP 실행
cd agent-ecosystem
$env:PYTHONIOENCODING="utf-8"
python test_e2e.py    # 6개 레이어 end-to-end 검증

# 런타임 시작
python runtime.py
```

## 📁 저장소 구조

```
autoresearch/
├── agent-ecosystem/        # 프레임워크 코드 + 위키
│   ├── a2a/                # A2A 프로토콜 (L1, L2, L3)
│   │   ├── protocol.py     # DID, AgentCard, SpacetimeAnchor
│   │   ├── event_bus.py    # EigenTrust, Dynamic Gating
│   │   └── agent_base.py
│   ├── obsidian-vault/     # LLM WIKI (35+ 페이지)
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

- **v2.0.0 "Plurality"** (예정) — P0+P1 업그레이드 (Signed Agent Cards, YC3, CO-QF 등)
- **v2.1.0 "Continuum"** (장기) — TEE-captured heartbeat 프로토타입, 학술 논문
