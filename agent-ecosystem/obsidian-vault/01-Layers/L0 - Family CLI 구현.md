---
tags: [implementation, L0, family, cli, code]
version: 2.1.1
implementation_status: pilot
code_path: agent-ecosystem/family/
loc: 1600
---

# 🛠️ L0 - Family CLI 구현

> [!success] v2.1.1 파일럿
> 16개 Python 파일, ~1,600 LOC. Pure CLI + JSON state 아키텍처. pyflakes 완전 클린. v2.1.0 e2e regression 통과.

[[L0 - 에이전트 가족 레이어]]의 첫 구현체에 대한 기술 문서입니다. 사용법은 [[L0 Family CLI 사용 가이드]]를 참조하세요.

---

## 📦 패키지 구조

```
agent-ecosystem/family/
├── __init__.py              # 554 B   — exports (Family, Member, FamilyStore, ...)
├── __main__.py              # 128 B   — python -m family 진입점
├── cli.py                   # 9.9 KB  — argparse dispatch (20+ subcommands)
├── model.py                 # 14.3 KB — Family, Member, LineageEntry dataclasses
├── crypto.py                # 6.2 KB  — Ed25519 (a2a.protocol 재사용)
├── store.py                 # 8.7 KB  — JSON 영속성 + index + 이름 해석
├── f2f.py                   # 4.6 KB  — F2F 메시징 (JSONL inbox)
├── README.md                # 5.7 KB  — 사용자 가이드
└── commands/
    ├── __init__.py
    ├── discovery.py         # 5.7 KB  — list, show, members, stats
    ├── lifecycle.py         # 2.5 KB  — create, archive, revive, delete
    ├── membership.py        # 3.1 KB  — add-member, remove-member, set-sentinel
    ├── crypto_cmd.py        # 2.2 KB  — sign, verify, pubkey
    ├── lineage.py           # 2.7 KB  — upgrade, lineage
    ├── f2f_cmd.py           # 2.6 KB  — f2f send, inbox, clear
    └── io_cmd.py            # 3.2 KB  — export, import
```

**Total**: 16 files, ~1,600 LOC Python + README.

---

## 🏗️ 아키텍처 결정

### 1. Pure CLI (서버 없음)
git/kubectl/svn 패턴 차용. JSON 파일을 CLI가 직접 조작. v2.2에서 HTTP 서버 레이어를 추가해도 명령어는 동일하게 유지됨 (`--server http://...` 플래그만 추가).

### 2. JSON state (DB 없음)
- 파일당 1 Family (`fam-{short}.json`)
- `index.json`으로 빠른 lookup
- 원자적 쓰기 (tmp + `os.replace`)
- git으로 버전 관리 용이

### 3. Ed25519 재사용 (v2.0 P0-1)
`a2a.protocol.generate_ed25519_keypair`를 import하여 코드 중복 회피. Family 서명 = Agent Card 서명과 동일 알고리즘 (JWS 호환).

### 4. Trinity 모델 강제
- `Member.role`은 `sentinel|artisan|mentor`만 허용 (`__post_init__` 검증)
- `add_member`가 role==sentinel일 경우 기존 Sentinel 존재 시 거부
- `remove_member`가 마지막 Sentinel 제거 거부

---

## 🧬 데이터 모델 (`model.py`)

### `Family` dataclass

```python
@dataclass
class Family:
    family_did: str                    # did:a2a:family:{16 hex}
    family_name: str
    creator_pohp: str                  # L5 PoHP 토큰 (창설자 서명)
    genesis_timestamp: int
    sentinel_did: str                  # 현재 Sentinel의 agent_did
    members: list[Member]
    family_reputation: float = 0.5     # neutral start
    generation: int = 1
    parent_family_did: Optional[str] = None  # 세대교체 시 이전
    description: str = ""
    lineage: list[LineageEntry] = field(default_factory=list)
    archived: bool = False
    archived_ts: Optional[int] = None
```

### `Member` dataclass

```python
@dataclass
class Member:
    agent_did: str                     # did:a2a:agent:{16 hex}
    name: str
    role: str                          # sentinel|artisan|mentor (검증됨)
    capabilities: list[str]
    joined_ts: int
```

### DID 생성 알고리즘

```python
def generate_family_did(creator_pohp: str, genesis_timestamp: int) -> str:
    """L0 사양 §1.4 준수"""
    payload = f"{creator_pohp}:{genesis_timestamp}"
    family_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
    return f"did:a2a:family:{family_hash}"

def generate_agent_did(family_did: str, name: str, role: str, ts: int) -> str:
    """Member DID는 Family에 scoped"""
    payload = f"{family_did}:{name}:{role}:{ts}"
    agent_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
    return f"did:a2a:agent:{agent_hash}"
```

---

## 🔐 암호화 (`crypto.py`)

### `FamilyCrypto` 정적 헬퍼 클래스

| 메서드 | 목적 |
|---|---|
| `generate_keypair()` | Ed25519 키페어 생성 |
| `save_keypair(keys_dir, short_id, priv, pub)` | 키 영속화 (priv: chmod 600) |
| `sign_message(keys_dir, did, short_id, msg)` | 메시지 서명 → `SignatureBundle` |
| `verify_message(keys_dir, did, short_id, msg, sig)` | 서명 검증 |
| `verify_with_public_pem(pub_pem, msg, sig)` | 외부 공개키로 검증 |
| `has_key(keys_dir, short_id)` | 키 존재 여부 |

### `SignatureBundle`

```python
@dataclass
class SignatureBundle:
    family_did: str
    message: str
    signature_b64url: str              # Ed25519 sig, base64url no-pad
    algorithm: str = "Ed25519"
    timestamp: int = 0
```

### 재사용 포인트

```python
# a2a/protocol.py에서 import
from a2a.protocol import (
    generate_ed25519_keypair as _gen_keypair,  # v2.0 P0-1
    _load_public, _load_private,
    _b64url, _unb64url,
)
```

→ **Family 서명 = Agent Card 서명과 동일 알고리즘**, 상호 검증 가능.

---

## 💾 영속성 (`store.py`)

### `FamilyStore` 클래스

```python
class FamilyStore:
    base_dir: str          # ~/.a2a-families/ (또는 override)
    families_dir: str      # = base_dir
    keys_dir: str          # base_dir/keys/
    f2f_dir: str           # base_dir/f2f/
    index_path: str        # base_dir/index.json
```

### 핵심 메서드

| 메서드 | 목적 |
|---|---|
| `list_families(include_archived)` | 인덱스 기반 빠른 목록 |
| `resolve_short_id(query)` | DID/short/name/prefix → short_id |
| `load(short_id)` | JSON → Family 객체 |
| `load_by_query(query)` | 이름/DID로 로드 |
| `save(fam, generate_key_if_missing)` | 원자적 쓰기 + 인덱스 갱신 + 키 생성 |
| `delete(short_id, purge_keys)` | 파일 + 인덱스 + 키 제거 |

### 이름 해석 로직 (`resolve_short_id`)

```
query = "did:a2a:family:7f3a..."  → short_id 직접 추출
query = "7f3a..."                  → short_id로 직접 매칭
query = "Research-Core"            → 정확한 이름 매칭
query = "Research"                 → 유일한 접두사 매칭 (다수면 실패)
```

---

## 💌 F2F 메시징 (`f2f.py`)

### 메시지 스키마

```python
@dataclass
class F2FMessage:
    msg_id: str                    # f2f-{ts}-{8 hex rand}
    from_family_did: str
    from_family_name: str          # 편의를 위해 포함
    to_family_did: str
    message: str
    signature: str                 # Ed25519, base64url
    algorithm: str = "Ed25519"
    timestamp: int = 0
```

### inbox 형식

**JSONL** (1 line per message) at `~/.a2a-families/f2f/inbox-{short}.jsonl`:

```json
{"msg_id":"f2f-1781598231-4afa47cb","from_family_did":"did:a2a:family:...","message":"hi","signature":"...","timestamp":1781598231}
{"msg_id":"f2f-1781598232-c3106ce6","from_family_did":"did:a2a:family:...","message":"bye","signature":"...","timestamp":1781598232}
```

### 자동 서명 검증

`read_inbox(verify=True)` (기본값)는 각 메시지의 송신자 공개키로 서명 검증 후 `verified: true|false|null`을 annotate. `null`은 송신자 키가 로컬에 없어 검증 불가.

---

## 🎯 세대교체 알고리즘 (`Family.upgrade_generation`)

```python
def upgrade_generation(self, new_name=None, new_sentinel_did=None) -> "Family":
    """L0 사양 §3 Patch 3 + v2.1.1 구현 결정

    v2.1.1 결정: 동일한 family_did 유지 + generation 필드 증가
    (사양의 "새 DID 발급"은 별도 모델로 v2.2+ 검토)
    """
    now = int(time.time())

    # 1. 현재 lineage entry 종료
    if self.lineage:
        self.lineage[-1].end_ts = now

    # 2. 자식 Family 생성 (부모의 평판 100% 승계)
    child = Family(
        family_did=self.family_did,           # 동일 (계보 연속성)
        family_name=new_name or f"{self.family_name} (gen {new_gen})",
        creator_pohp=self.creator_pohp,
        genesis_timestamp=now,                # 새 genesis ts
        sentinel_did=new_sentinel_did or self.sentinel_did,
        members=[clone(m) for m in self.members],   # deep clone
        family_reputation=self.family_reputation,   # 100% 승계
        generation=self.generation + 1,
        parent_family_did=self.family_did,    # 역사적 참조
        description=self.description,
        lineage=self.lineage + [new_entry],
    )

    # 3. Sentinel 회전 (옵션)
    if new_sentinel_did != self.sentinel_did:
        child.set_sentinel(new_sentinel_did)  # 기존 → artisan 강등

    # 4. 부모 보관
    self.archive()
    return child
```

---

## 🧪 검증

### pyflakes
```powershell
python -m pyflakes agent-ecosystem/family
# Exit 0 — 완전 클린
```

### Smoke test (31 시나리오)
모든 명령 통과:
- ✅ create / list / show / members / stats
- ✅ add-member / remove-member / set-sentinel (Sentinel 보호 포함)
- ✅ sign / verify (tamper detection: exit code 2)
- ✅ F2F send / inbox (자동 검증)
- ✅ upgrade (lineage 기록)
- ✅ export / import (공개키만)
- ✅ archive / revive / delete

### v2.1.0 regression
기존 `test_e2e.py` (P0 + P1 통합 테스트) 영향 없음. MVP COMPLETE 유지.

---

## 🔗 프레임워크 통합 포인트

| 레이어 | 통합 |
|---|---|
| **L1** | Family DID = `did:a2a:family:{SHA256(pohp+ts)[:16]}` — v2.0 JWS 서명 방식 재사용 |
| **L3** | `bus.trust.get_global_trust(family_did)` = members 평판의 weighted median (v2.2 예정) |
| **L4** | F2F 메시지는 Sentinel 1명만 서명 (일관성) |
| **L5** | `creator_pohp` 필드 필수 — 인간 창설자 서명 없이 Family 생성 불가 |

---

## 🚧 v2.2 마이그레이션 경로

A (Pure CLI) → B (CLI + HTTP server) 마이그레이션은 additive:

1. `family/server.py` 추가 (FastAPI, `127.0.0.1` only)
2. CLI `--server http://...` 플래그 추가
3. 동일한 명령어, 백엔드만 전환
4. JSON state 파일은 source of truth로 유지

→ **v2.1.1 파일럿은 100% CLI**, v2.2에서 live 런타임 제어 필요 시 서버 레이어 추가.

---

## 🔗 관련 문서

- [[L0 - 에이전트 가족 레이어]] — L0 사양
- [[L0 Family CLI 사용 가이드]] — 사용자 가이드
- [[Pipeline 5 - 가족 세대교체]] — 세대교체 의식
- [[Pipeline 6 - Family CLI 워크플로]] — 통합 워크플로
- [[F2F Protocol]] — F2F 사양
- [[A2A JSON-RPC]] — JSON-RPC 바인딩 (P1-8)

---

*이 문서는 v2.1.1 기준입니다. 소스: `agent-ecosystem/family/`*
