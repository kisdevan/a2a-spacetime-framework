# A2A Spacetime Framework — Web App Demo

> **Human-Centric Web3 A2A AI Spacetime Framework** 의 6계층 런타임(Agent Family · L0–L5)을
> 브라우저에서 시각화하고 조작하는 데모 웹앱. FastAPI + Vanilla JS + WebSocket 기반.

이 웹앱은 터미널 CLI(`family_cli.py`)와 **동일한 Family Runtime Bridge**를 공유하므로,
브라우저에서 만든 Family · F2F 메시지 · 서명은 CLI에서도 그대로 보입니다(역방향도 동일).

---

## 1. 빠른 시작

### 요구사항
- Python 3.10+ (3.13 권장)
- Windows / macOS / Linux

### 설치 및 실행

```powershell
# 저장소 루트에서
pip install fastapi uvicorn[standard] cryptography

# 데모 데이터와 함께 기동 (권장 첫 실행)
python webapp\run.py --reset

# 또는 기본 포트(8765) 그대로
python webapp\run.py
```

기동 후 브라우저에서 **http://127.0.0.1:8765** 열기.

> 💡 **처음이라면?** 페이지를 열면 자동으로 튜토리얼 오버레이가 시작됩니다.
> 우상단 **`?`** 버튼으로 언제든 다시 볼 수 있습니다.

### 커맨드라인 옵션

| 옵션 | 기본값 | 설명 |
|------|--------|------|
| `--host` | `127.0.0.1` | 바인드 호스트 |
| `--port` | `8765` | 바인드 포트 |
| `--reset` | (off) | 상태 디렉토리 초기화 후 데모 시드 재주입 |
| `--reload` | (off) | uvicorn reload (개발용) |

---

## 2. 데모 계정 (`--reset` 시 자동 생성)

| 사용자 | 비밀번호 | 역할 |
|--------|----------|------|
| `alice` | `password123` | **Research-Core** 패밀리 admin + signer |
| `bob`   | `password456` | **QA-Family** 패밀리 admin; Research-Core signer |

데모 패밀리:
- **Research-Core** (gen 1, 4 members) — alice가 admin
- **QA-Family** (gen 1, 3 members) — bob이 admin
- 사전 F2F 메시지 1건 (Research-Core → QA-Family, 서명 검증됨)

---

## 2.5. 🎓 5분 걷어보기 (Walkthrough)

처음부터 끝까지 따라하면 모든 핵심 기능을 체험할 수 있습니다.

### Step 1 — 로그인

1. 브라우저에서 http://127.0.0.1:8765 접속
2. 자동 팝업 튜토리얼이 뜨면 "다음 →" 버튼으로 한번 읽거나 "건너뛰기"
3. 우상단 **로그인** 버튼 클릭
4. `alice` / `password123` 입력 후 **로그인**
5. 우상단에 `alice` 아바타와 역할(admin, signer)이 표시되는지 확인

### Step 2 — 대시보드 확인

1. 사이드바 **◆ 대시보드** 클릭
2. 통계 카드 4종 확인:
   - **총 패밀리 수**: 2 (Research-Core, QA-Family)
   - **활성 패밀리**: 2
   - **사용자 수**: 2 (alice, bob)
   - **감사 이벤트**: 시드로 인해 10+
3. **하단 LIVE 띠** — 깜빡이는 빨간 점 옆에 최근 감사 로그가 흐름

### Step 3 — 패밀리 네트워크 그래프

1. 사이드바 **⬡ 패밀리 네트워크** 클릭
2. **vis-network** 그래프에서 두 개의 노드(R, QA)와 F2F 엣지 확인
3. 노드를 드래그해서 위치 바꿔보기
4. 노드 클릭 → 우측 패널에 상세 정보

### Step 4 — 패밀리 상세 조회

1. 사이드바 **⬢ 패밀리 관리** 클릭
2. **Research-Core** 행의 **상세** 버튼 클릭
3. 표시되는 정보:
   - **DID**: `did:a2a:family:602eda7a0dad33a9`
   - **세대**: gen 1
   - **멤버**: Sentinel 1 + Artisan N + Mentor N (Trinity 구조)
   - **평판**: 0.5 (기본값)
   - **라인지도**: 부모/자식 패밀리 관계

### Step 5 — 멤버 추가

1. Research-Core 상세 화면에서 **+ 멤버 추가** 버튼 (admin 권한 필요)
2. 폼 입력:
   - 이름: `Coder-2`
   - 역할: `artisan`
   - 역량: `python, review`
3. **추가** 클릭 → 멤버 리스트에 새 항목 추가됨
4. **감사 로그**에 `member_spawn` 액션 기록 확인

### Step 6 — F2F 메시지 송신

1. Research-Core 상세 화면에서 **↗ 메시지 송신** 클릭
2. 폼:
   - **from**: Research-Core (자동 선택)
   - **to**: QA-Family
   - **message**: `안녕하세요, 리뷰 부탁드립니다`
3. **송신** 클릭 → 성공 토스트
4. 사이드바 **↔ F2F 메시징** 클릭
5. inbox 선택: **QA-Family**
6. 리스트에 새 메시지 (verified=true) 확인 — Ed25519 서명이 자동 검증됨

### Step 7 — 메시지 서명 + 변조 감지

1. **⬢ 패밀리 관리** → Research-Core **상세**
2. **✎ 서명** 버튼 클릭
3. 메시지 입력: `proposal #42 ready`
4. **서명** 클릭 → 서명 번들(JSON) 표시
5. 서명 번들에서 `signature` 필드 복사
6. 같은 메시지로 **검증** → `valid: true` 확인
7. 이제 메시지를 `proposal #43 ready`로 살짝 바꿔서 검증 → `valid: false` (tamper detected)

### Step 8 — 세대교체 (Generational Upgrade)

1. Research-Core 상세에서 **⤴ 세대교체** 클릭 (admin 전용)
2. 확인 대화상자 → **확인**
3. 새 패밀리 **Research-Core (gen 2)** 생성
4. **라인지도**에서 gen 1 → gen 2 관계 확인
5. 평판 100% 승계된 것 확인

### Step 9 — 감사 로그 분석

1. 사이드바 **☰ 감사 로그** 클릭
2. 본인이 수행한 모든 액션 시간순 정렬 확인:
   - `login`, `family_view`, `member_spawn`, `f2f_send`, `sign_as_family`, `family_upgrade`
3. 각 엔트리: 타임스탬프, 사용자, 액션, 대상 패밀리
4. **하단 LIVE 띠**에서 새 이벤트 실시간 들어오는지 확인 (WebSocket)

### Step 10 — RBAC 검증

1. **로그아웃** 후 **bob / password456** 으로 재로그인
2. QA-Family에서는 admin 권한 (세대교체 가능)
3. Research-Core에서는 signer 권한만 → 세대교체 버튼이 안 보이거나 클릭 시 403
4. 감사 로그에서 권한 거부 이벤트 확인

---

### 🎯 기대 효과

이 걷어보기를 마치면 다음을 이해하게 됩니다:

- ✅ **Web3 A2A 패턴**: 중앙 서버 없이 패밀리 키 기반 신원
- ✅ **Ed25519 서명**: 메시지 무결성 + 비부인(non-repudiation)
- ✅ **Trinity 구조**: Sentinel/Artisan/Mentor 역할 분담
- ✅ **세대교체**: 계보 영속성(lineage persistence)
- ✅ **감사 추적성**: 모든 권한 액션 영구 기록
- ✅ **실시간 투명성**: WebSocket 기반 이벤트 스트림

---

## 3. 핵심 기능

### 3.1 인증 (Auth)
- 사용자 등록 / 로그인 / 로그아웃
- **scrypt** 비밀번호 해싱 (N=2^14, r=8, p=1)
- 세션 토큰 쿠키(`a2a_session`), **1시간 TTL**
- 3티어 RBAC: `signer` < `operator` < `admin`

### 3.2 패밀리 관리 (Families)
- 패밀리 생성 / 조회 / 목록 / 세대교체(upgrade)
- 멤버 추가 / 역할 부여(grant)
- Family DID: `did:a2a:family:{sha256(creator_pohp + genesis_ts)[:16]}`
- 라인지도(Lineage) — 부모/자식 패밀리 관계 시각화

### 3.3 패밀리간 통신 (F2F)
- 패밀리 키로 메시지 서명 → 상대방 inbox.jsonl에 append
- 수신 측에서 Ed25519 서명 검증
- inbox 조회 / verified 플래그

### 3.4 암호학 (Crypto)
- Ed25519 패밀리 키 쌍 (PEM 저장)
- 메시지 서명 / 검증 (tamper detection)
- 서명 번들: `{family_did, message, signature_b64, public_key_b64, timestamp}`

### 3.5 감사 로그 (Audit) + 실시간 스트림
- 모든 권한 필요 액션 → `audit.jsonl` append
- **WebSocket `/ws/events`** 로 실시간 fan-out (audit tail)
- 대시보드 통계: 패밀리/사용자/이벤트 카운트

### 3.6 그래프 시각화
- **vis-network** 로 패밀리 관계 그래프 렌더링
- 노드 = 패밀리 (색상 = 현재 계층 레벨), 엣지 = F2F 메시지
- L0=gold, L1=purple, L2=blue, L3=green, L4=orange, L5=red

---

## 4. 시스템 구성

```
┌─────────────────────────────────────────────────────────────┐
│  Browser (Vanilla JS)                                       │
│  ├─ index.html (SPA shell)                                  │
│  ├─ app.js (상태관리 + API 호출 + WebSocket)                 │
│  ├─ graph.js (vis-network 그래프)                            │
│  └─ styles.css (다크 테마 + 6계층 팔레트)                     │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP + WebSocket
┌──────────────────────▼──────────────────────────────────────┐
│  FastAPI Server (webapp/server.py)                          │
│  ├─ routes/auth.py      /api/auth/*                         │
│  ├─ routes/families.py  /api/families/*                     │
│  ├─ routes/f2f.py       /api/f2f/*                          │
│  ├─ routes/crypto.py    /api/crypto/*                       │
│  ├─ routes/audit.py     /api/audit/*                        │
│  └─ /ws/events          (WebSocket)                         │
└──────────────────────┬──────────────────────────────────────┘
                       │ Python direct call
┌──────────────────────▼──────────────────────────────────────┐
│  FamilyRuntimeBridge (singleton)                            │
│  └─ webapp.bridge → agent_ecosystem.family.*                │
│     ├─ FamilyStore      (JSONL)                             │
│  ├─ UserStore       (scrypt)                                │
│  ├─ AuditLog        (append-only)                           │
│  ├─ F2F             (Ed25519)                               │
│  └─ Crypto          (sign/verify)                           │
└──────────────────────┬──────────────────────────────────────┘
                       │
                webapp/.a2a-families/
```

> **주의**: CLI(`~/.a2a-families/`)와 웹앱(`webapp/.a2a-families/`)은 **상태 디렉토리가 다름**.
> 이는 데모 환경 분리 목적. 동일한 상태를 공유하려면 `--state-dir` 옵션 사용 (향후 추가 예정).

---

## 5. API 레퍼런스 (요약)

### 인증 (쿠키 불필요: register/login)
| Method | Path | 설명 |
|--------|------|------|
| POST | `/api/auth/register` | `{username, password}` → 사용자 생성 |
| POST | `/api/auth/login` | `{username, password}` → 세션 쿠키 설정 |
| POST | `/api/auth/logout` | 세션 폐기 |
| GET  | `/api/auth/whoami` | 현재 세션 정보 + 역할 목록 |

### 패밀리 (대부분 인증 필요)
| Method | Path | 설명 |
|--------|------|------|
| GET  | `/api/families` | 패밀리 목록 |
| GET  | `/api/families/{id}` | 상세 (members, lineage) |
| POST | `/api/families` | 생성 (admin 자동 부여) |
| POST | `/api/families/{id}/upgrade` | 세대교체 (admin) |
| POST | `/api/families/{id}/grant` | 역할 부여 (admin) |
| GET  | `/api/families/{id}/pubkey` | 공개키 (인증 불필요) |

### F2F / Crypto / Audit
| Method | Path | 설명 |
|--------|------|------|
| POST | `/api/f2f/send` | 서명된 메시지 전송 (signer+) |
| GET  | `/api/f2f/inbox/{id}` | inbox 조회 |
| POST | `/api/crypto/sign` | 메시지 서명 (signer+) |
| POST | `/api/crypto/verify` | 서명 검증 (인증 불필요) |
| GET  | `/api/audit` | 최근 감사 로그 |
| GET  | `/api/audit/stats` | 통계 |
| WS   | `/ws/events` | 실시간 이벤트 스트림 |

---

## 6. E2E 검증 시나리오

다음 13개 시나리오는 `--reset` 상태에서 모두 PASS 했습니다:

1. 헬스체크 `/api/health` → `{status:ok, version:2.1.3}`
2. 인덱스 페이지 서빙 (4281 bytes)
3. 통계: 2 패밀리 / 2 사용자 / 13 감사이벤트
4. alice 로그인 → 세션 쿠키 획득
5. whoami → authenticated=true, alice의 역할 목록
6. 패밀리 목록: Research-Core (4멤버), QA-Family (3멤버)
7. 패밀리 상세 조회
8. 메시지 서명 → 검증 valid=true (tamper detection OK)
9. F2F send (Research-Core → QA-Family) → msg_id 발급
10. F2F inbox: 2건, 모두 verified=true
11. 세대교체: gen 1 → gen 2
12. 감사 로그: login / sign / f2f_send / upgrade 모두 기록
13. WebSocket: API 트리거 → 실시간 audit 이벤트 수신

---

## 7. 문제 해결

### 서버 기동이 멈추는 경우
`bridge.py` 의 싱글톤 초기화가 async 루프 안에서 lazy-init 될 때 hang이 발생할 수 있습니다.
v2.1.3+ 에서는 모듈 로드 시점에 eager init 하도록 수정되었습니다.

```powershell
# 강제 종료 후 재기동
Get-Process python | Stop-Process -Force
python webapp\run.py --reset
```

### 포트 충돌
```powershell
python webapp\run.py --port 8888
```

### 상태 초기화
```powershell
Remove-Item -Recurse -Force webapp\.a2a-families
python webapp\run.py --reset
```

### 한글 깨짐 (Windows)
```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
python webapp\run.py
```

---

## 8. 보안 노트

이 웹앱은 **로컬 데모 목적**입니다:
- 세션 쿠키에 `Secure`/`SameSite` 플래그 미설정 (로컬 HTTP)
- Rate limiting 없음
- CORS 기본 deny (필요시 `server.py` 수정)
- 프로덕션 노출 금지 — `127.0.0.1` 바인드 유지

---

## 9. 라이선스

MIT License. 본 웹앱은 A2A Spacetime Framework v2.1.3 의 일부입니다.
