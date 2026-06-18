# a2a-spacetime-framework

> **The Human-Centric Web3 A2A AI Spacetime Framework**
>
> *"인간이 빠진 인공지능은 엔트로피가 차단되어 결국 열사(Heat Death)에 다다르는 닫힌 계다."*

관계 중심의 웹3 Agent-to-Agent (A2A) 에이전트 생태계 프레임워크.  인간을 대체 불가능한 엔트로피 공급원으로 존중하며, 6계층 스택으로 다자성(Plurality) 에이전트 공화국을 구성한다.

## 6계층 스택

| 레이어 | 이름 | 핵심 사상 |
|--------|------|-----------|
| **L0** | 에이전트 가족 (Pre-Ontological) | 가족 = 최소 캡슐화 단위 — Trinity (Sentinel/Artisan/Mentor) |
| **L1** | 존재론 (Ontological) | Mitdasein + W3C DID + Ed25519 JWS Agent Cards |
| **L2** | 물리/암호학 | 시공간 인과율 + PoTG (Proof of Trusted Genesis) |
| **L3** | 소프트웨어 | 이벤트 드리븐 + DynaTrust Bayesian + TrustFlow |
| **L4** | 사회/정치 | CO-QF (Constrained Quadratic Funding) + MACI v3.0 + Semaphore v4 |
| **L5** | 궁극의 앵커 (仁) | 인간 = 엔트로피 공급원 (Shannon + Landauer) |

## 설치

```bash
pip install a2a-spacetime-framework
```

또는 소스에서:

```bash
cd agent-ecosystem
pip install .
```

## 빠른 시작

### 1. Family CLI (L0 — Pure CLI + JSON state)

```bash
# 새 Family 생성
a2a-family create --name "Research-Core" --creator-pohp "0xPoHPabc..."

# 멤버 추가 (Trinity 구조)
a2a-family add-member Research-Core --name "Coder-1" --role artisan --capabilities python,review
a2a-family add-member Research-Core --name "Ethics-1" --role mentor --capabilities ethics

# 서명/검증 (Ed25519, JWS 호환)
a2a-family sign Research-Core --message "proposal #42 ready"
a2a-family verify Research-Core --message "..." --signature "..."

# Family-to-Family 메시징
a2a-family create --name "QA-Family" --creator-pohp "0xPoHPxyz..."
a2a-family f2f send Research-Core QA-Family --message "please review"
a2a-family f2f inbox QA-Family

# 세대교체 (평판 100% 승계)
a2a-family upgrade Research-Core --new-name "Research-Core v2"
a2a-family lineage Research-Core
```

### 2. A2A Runtime (L1–L5)

```python
from runtime import A2ARuntime, A2AConfig

# 6개 기본 에이전트로 런타임 시작
runtime = A2ARuntime(A2AConfig())
runtime.start()

# 에이전트 간 메시지 송수신 — 서명/검증/평판/투표 자동 처리
bus = runtime.bus
bus.publish("hello-world", sender_did="did:a2a:agent:...")
```

### 3. E2E 테스트 (모든 레이어 검증)

```bash
python test_e2e.py    # 6개 레이어 end-to-end 시나리오
```

## 핵심 특징

### 암호학 (L1, L2)
- **Ed25519 JWS Agent Cards** — 모든 에이전트가 서명된 DID Card 보유
- **PoTG (Proof of Trusted Genesis)** — VDF 기반 시공간 인과율 증명
- **Semaphore v4 LIMT** — 익명 멤버십 증명 (시뮬레이션)

### 평판 (L3)
- **YC3 (EigenTrust with Sybil Resistance)** — sybil 증폭 10x → 1.28x
- **DynaTrust Bayesian Smoothing** — sleeper agent 방어 (Beta(2,2) 사전분포)
- **TrustFlow Topic Reputation** — 주제 기반 벡터 평판 (spillover decay=0.08)

### 거버넌스 (L4)
- **CO-QF (Constrained QF)** — 자본 매칭 상한으로 sybil 공격 방어
- **MACI v3.0 Hash Chain** — coordinator 무결성 추적 (drop 탐지)
- **Semaphore v4** — 익명 투표 (시뮬레이션)

### 가족 (L0)
- **Trinity 구조** — Sentinel 1 / Artisan N / Mentor N
- **세대교체** — 평판 100% 승계, 계보 연속성 유지
- **F2F (Family-to-Family)** — 서명된 메시지 기반 가족 간 통신

## 패키지 구성

```
agent-ecosystem/
├── a2a/                    # L1–L3 프로토콜
│   ├── protocol.py         # AgentCard, JWS, PoTG, Semaphore, JSON-RPC
│   ├── event_bus.py        # EigenTrust, DynaTrust, TrustFlow
│   └── agent_base.py
├── family/                 # L0 Family CLI
│   ├── model.py            # Family, Member, LineageEntry
│   ├── crypto.py           # Ed25519 (재사용)
│   ├── store.py            # JSON 영속성
│   ├── f2f.py              # Family-to-Family 메시징
│   ├── cli.py              # argparse 진입점
│   └── commands/           # 20+ 명령 구현
├── agents/                 # L4–L5 에이전트
│   └── governor.py         # MACI v3.0, Semaphore
├── runtime.py              # 통합 런타임
├── orchestrator.py         # 메인 오케스트레이터
└── test_e2e.py             # E2E 테스트
```

## 검증 상태

- **pyflakes** — family/, a2a/, agents/, runtime.py 클린
- **Smoke test** — Family CLI 31 시나리오 통과
- **E2E test** — 6계층 통합 시나리오 MVP COMPLETE

자세한 검증 내역은 위키의 [프레임워크 검증 리포트 2026](obsidian-vault/00-Home/프레임워크%20검증%20리포트%202026.md) 참조.

## 로드맵

- **v2.1.x** ✅ — L0 Family CLI + QA + Bridge
- **v2.2.0 "Continuum"** (예정) — TEE heartbeat, F2F 네트워크, CLI 서버 모드, production zk-SNARK

전체 변경 이력: [CHANGELOG.md](../CHANGELOG.md)

## 라이선스

Apache License 2.0
