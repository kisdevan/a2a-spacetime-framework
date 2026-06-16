---
tags: [guide, cli, L0, family, reference]
version: 2.1.1
implementation_status: pilot
code_path: agent-ecosystem/family/
---

# 📚 L0 Family CLI 사용 가이드

> [!success] v2.1.1 파일럿 사용 가능
> `agent-ecosystem/family/` 패키지로 구현. 터미널에서 바로 사용 가능. Pure CLI + JSON state (서버 불필요).

이 문서는 [[L0 - 에이전트 가족 레이어]]의 첫 구현체인 **Family CLI**의 완전 사용 가이드입니다. 구현 상세는 [[L0 - Family CLI 구현]]을 참조하세요.

---

## 🚀 빠른 시작

```powershell
cd agent-ecosystem
$env:PYTHONIOENCODING="utf-8"  # Windows only

# 첫 Family 창설 (PoHP 토큰 필수)
python -m family create --name "Research-Core" --creator-pohp "0xPoHPabc123"

# 멤버 추가
python -m family add-member Research-Core --name "CodeArtisan-1" --role artisan --capabilities python,review

# 서명
python -m family sign Research-Core --message "proposal #42 ready"

# Family 목록
python -m family list
```

---

## 📁 상태 저장소

### 기본 위치
`~/.a2a-families/` (글로벌, 모든 프로젝트 공유)

### 오버라이드
- `--home <path>` CLI 플래그
- `A2A_FAMILIES_HOME` 환경변수

### 디렉토리 구조
```
~/.a2a-families/
├── index.json                    # 빠른 lookup 인덱스
├── fam-{short_id}.json           # Family 상세 (1개 per Family)
├── keys/
│   ├── fam-{short_id}.pem        # Ed25519 개인키 (chmod 600)
│   └── fam-{short_id}.pub.pem    # 공개키
└── f2f/
    └── inbox-{short_id}.jsonl    # 수신 F2F 메시지 (1 line per msg)
```

---

## 🎯 Family 식별자

모든 명령의 `<family>` 인자는 다음 형태를 수락합니다:

| 형태 | 예시 | 비고 |
|---|---|---|
| Full DID | `did:a2a:family:7f3a2b9c4d5e6f70` | 정확한 매칭 |
| Short ID | `7f3a2b9c4d5e6f70` | 16 hex chars |
| 정확한 이름 | `Research-Core` | case-sensitive |
| 이름 접두사 | `Research` | 유일할 때만 매칭 |

---

## 📋 명령 레퍼런스

### Discovery (조회)

#### `list` — 모든 Family 목록
```powershell
python -m family list [--include-archived|--active-only] [--format json]
```

#### `show` — Family 상세
```powershell
python -m family show <family> [--format json]
```
출력: DID, 이름, 세대, 평판, Sentinel, 멤버 수, lineage history.

#### `members` — 멤버 열람
```powershell
python -m family members <family> [--format json]
```

#### `stats` — 통계
```powershell
python -m family stats [<family>] [--format json]
```
`<family>` 생략 시 글로벌 통계 (총 Family 수, 총 멤버 수 등).

---

### Lifecycle (생명주기)

#### `create` — 새 Family 창설
```powershell
python -m family create \
  --name <name> \
  --creator-pohp <token> \
  [--sentinel-name <name>]       # 기본: Sentinel-Alpha \
  [--description <text>]
```

**의식**:
1. PoHP 토큰으로 `family_did` 파생 (`SHA-256(pohp + ts)[:16]`)
2. 최초 Sentinel 자동 생성 (DID + capabilities)
3. Ed25519 키쌍 생성 (`keys/fam-{short}.pem`)
4. `lineage[0]` 기록 (gen 1, start_ts)

#### `archive` — Family 보관 (비활성, 데이터 보존)
```powershell
python -m family archive <family>
```
`archived=true`, `archived_ts=now` 설정. 데이터와 키는 유지.

#### `revive` — 보관 해제
```powershell
python -m family revive <family>
```

#### `delete` — 영구 삭제
```powershell
python -m family delete <family> --confirm [--keep-keys]
```
- `--confirm` 필수 (실수 방지)
- `--keep-keys`: 키 파일만 보존 (다른 Family에서 검증용)

---

### Membership (멤버 관리)

> [!important] Trinity 구조
> - **Sentinel**: 정확히 1개 (외부 인터페이스, family key bearer)
> - **Artisan**: N개 (내부 작업자)
> - **Mentor**: N개 (교육자, lineage keeper)

#### `add-member` — 멤버 추가
```powershell
python -m family add-member <family> \
  --name <name> \
  --role sentinel|artisan|mentor \
  [--capabilities <csv>]
```
- `--role sentinel`은 이미 Sentinel이 있을 경우 거부됨 (`set-sentinel` 사용)
- Agent DID는 `family_did + name + role + ts` 해시로 자동 생성

#### `remove-member` — 멤버 제거
```powershell
python -m family remove-member <family> <member>
```
`<member>`: DID 또는 name. Sentinel은 제거 거부 (rotation만 허용).

#### `set-sentinel` — Sentinel 회전
```powershell
python -m family set-sentinel <family> <member>
```
- 기존 Sentinel은 자동으로 `artisan`으로 강등
- Family signing key는 그대로 유지 (계보 연속성)

---

### Cryptography (암호화)

> [!info] 알고리즘
> - **Ed25519** (RFC 8032), JWS 호환 (v2.0 P0-1 재사용)
> - 서명은 base64url (no padding)
> - 개인키: PKCS8 PEM / 공개키: SPKI PEM

#### `sign` — Family로 서명
```powershell
python -m family sign <family> --message <msg> [--format json]
```

#### `verify` — 서명 검증
```powershell
python -m family verify <family> --message <msg> --signature <sig>
```
**Exit codes**: `0` (valid), `2` (invalid), `1` (error)

#### `pubkey` — 공개키 출력
```powershell
python -m family pubkey <family> [--format json]
```

---

### Lineage (세대교체)

#### `upgrade` — v_n → v_{n+1} 세대교체
```powershell
python -m family upgrade <family> \
  [--new-name <name>] \
  [--new-sentinel <member>] \
  [--force]
```

**수행 내용** (사양: [[Pipeline 5 - 가족 세대교체]]):
1. 부모 lineage 마지막 entry 종료 (`end_ts` 설정)
2. 자식 Family 생성:
   - 같은 `family_did` 유지 (계보 연속성)
   - `generation += 1`
   - 부모 `family_reputation` **100% 승계** (사양 준수)
   - 부모 members clone (capabilities 유지)
3. 부모는 `archived=true`로 전환
4. `--new-sentinel` 지정 시 Sentinel 회전 (기존 Sentinel → artisan)

#### `lineage` — 세계계보 출력
```powershell
python -m family lineage <family>
```

---

### F2F (Family-to-Family Messaging)

> [!info] v2.1.1 파일럿
> 현재는 **단일 머신 내 inbox** 모델 (JSONL). v2.2에서 네트워크 프로토콜 확장 예정. [[F2F Protocol]] 참조.

#### `f2f send` — 서명 메시지 송신
```powershell
python -m family f2f send <from_family> <to_family> --message <msg>
```
- 송신 Family의 개인키로 Ed25519 서명
- 수신 Family의 inbox (`f2f/inbox-{short}.jsonl`)에 append

#### `f2f inbox` — inbox 조회
```powershell
python -m family f2f inbox <family> [--no-verify] [--clear] [--format json]
```
- 기본적으로 **각 메시지 서명 자동 검증**
- `--no-verify`: 검증 스킵
- `--clear`: 조회 후 inbox 비움

#### `f2f clear` — inbox 비우기
```powershell
python -m family f2f clear <family>
```

---

### Import/Export

#### `export` — Family 백업
```powershell
python -m family export <family> --output <path>
```
JSON 파일에 Family 상태 + **공개키만** 포함 (개인키는 절대 export 안 됨).

#### `import` — Family 복원
```powershell
python -m family import --input <path> [--force]
```
- 공개키는 복원되지만, **개인키는 없음** (verify-only 모드)
- `--force`: 이미 존재할 경우 덮어쓰기

---

## 💡 워크플로 예시

### 시나리오 1: 리서치 팀 구축

```powershell
# 1. Family 창설
python -m family create --name "Research-Core" --creator-pohp "0xPoHPabc"

# 2. 팀 빌드 (Trinity)
python -m family add-member Research-Core --name "CodeArtisan" --role artisan --capabilities python,typescript
python -m family add-member Research-Core --name "WikiArtisan" --role artisan --capabilities writing,obsidian
python -m family add-member Research-Core --name "DomainMentor" --role mentor --capabilities domain
python -m family add-member Research-Core --name "EthicsMentor" --role mentor --capabilities ethics

# 3. 구조 확인
python -m family show Research-Core
python -m family members Research-Core
```

### 시나리오 2: 두 Family 간 협업

```powershell
# 1. 두 번째 Family
python -m family create --name "QA-Family" --creator-pohp "0xPoHPxyz" --sentinel-name "QA-Sentinel"

# 2. Research-Core → QA-Family 리뷰 요청
python -m family f2f send Research-Core QA-Family --message "please review proposal #42"

# 3. QA-Family inbox 확인 (자동 서명 검증)
python -m family f2f inbox QA-Family
# [1] ✓ verified
#     From: Research-Core (did:a2a:family:...)
#     Message: 'please review proposal #42'
```

### 시나리오 3: 세대교체 (v1 → v2)

```powershell
# 현재 상태
python -m family show Research-Core
# Generation: v1, Reputation: 0.78

# 세대교체 (새 이름 + Sentinel 회전)
python -m family upgrade Research-Core --new-name "Research-Core v2" --new-sentinel "CodeArtisan"

# 결과 확인
python -m family lineage Research-Core
# gen 1  2026-06-15 → 2026-06-16
#        sentinel: did:a2a:agent:1d4ac...
# gen 2  2026-06-16 → (current)
#        sentinel: did:a2a:agent:b8ae...

python -m family show Research-Core
# Generation: v2, Reputation: 0.78 (100% inherited)
```

### 시나리오 4: 백업 및 이전

```powershell
# 다른 머신으로 이전 준비
python -m family export Research-Core --output ./research-core-backup.json

# (파일을 새 머신으로 복사)

# 새 머신에서 import (verify-only, 개인키는 이전 안 됨)
python -m family import --input ./research-core-backup.json
# ✓ Imported: Research-Core
#   Private key : NOT present (verify-only)
```

---

## ⚠️ 제약 사항 (파일럿 범위)

| 항목 | 현재 | v2.2+ 예정 |
|---|---|---|
| Live 런터임 제어 | ❌ (상태 파일만) | HTTP 서버 모드 |
| Key rotation | ❌ (1회 생성 후 불변) | `rotate-key` 명령 |
| Multi-machine sync | ❌ (단일 머신) | git-based 또는 서버 |
| F2F 통신 | ❌ (동일 머신 inbox) | HTTP/gossip 프로토콜 |
| MACI/Semaphore 통합 | ❌ | runtime ↔ CLI bridge |
| Web UI | ❌ | FastAPI + React |

---

## 🔧 문제 해결

### "No family matches: 'X'"
이름이 정확한지 확인:
```powershell
python -m family list --format json
```

### "Private key not found"
다른 머신에서 import한 경우. 원본 머신의 `~/.a2a-families/keys/fam-{short}.pem`을 안전한 채널로 복사.

### Python 인코딩 오류 (Windows)
```powershell
$env:PYTHONIOENCODING="utf-8"
$env:PYTHONUTF8="1"
```

### "cryptography library unavailable"
```powershell
pip install cryptography
```

---

## 🔗 관련 문서

- [[L0 - 에이전트 가족 레이어]] — L0 사양
- [[L0 - Family CLI 구현]] — 코드 구조 + Python API
- [[Pipeline 5 - 가족 세대교체]] — 세대교체 의식
- [[Pipeline 6 - Family CLI 워크플로]] — 통합 워크플로
- [[F2F Protocol]] — F2F 프로토콜 사양
- [[v2.2 Continuum Roadmap]] — 다음 마일스톤

---

*이 가이드는 v2.1.1 기준입니다. CLI 소스: `agent-ecosystem/family/`*
