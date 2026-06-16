---
tags: [academic, protocol, f2f, family, communication]
category: protocol
version: 2.1.1
related_p1: P1-8 (JSON-RPC)
---

# 💌 F2F Protocol (Family-to-Family)

> [!abstract] 핵심
> Family-to-Family 통신 프로토콜. **Sentinel 1명만 외부 노출** (L0 핵심 제약). 모든 F2F 메시지는 송신 Family의 Sentinel이 서명하고, 수신 Family는 공개키로 검증한다.

## 1. 동기 (Motivation)

### 평면 P2P의 문제
평면 P2P A2A 통신 (모든 에이전트가 직접 연결)은 [[L0 - 에이전트 가족 레이어#B1 정보 과노출|L0의 5가지 붕괴]]를 야기한다. 특히:
- 모든 에이전트의 DID/공개키가 외부에 노출 → **공격 표면 최대**
- 어느 에이전트가 "외부 소통 권한"이 있는지 불분명 → **책임 분산**

### Family 단위 캡슐화
L0 Family는 **단일 외부 인터페이스(Sentinel)**만 노출한다. F2F는 Family 간 통신의 유일한 채널이며, 다음을 보장한다:
1. **최소 노출**: N개 멤버 중 1개(Sentinel) DID만 외부 가시
2. **책임 명확**: 외부 메시지의 출처는 항상 Family DID (개인이 아님)
3. **평판 귀속**: 서명은 Family 평판에 누적 (개인 평판이 아님)

## 2. 메시지 스키마 (v2.1.1)

### 송신 측 (Sentinel이 생성)

```json
{
  "msg_id": "f2f-{unix_ts}-{8_hex_rand}",
  "from_family_did": "did:a2a:family:7f3a2b9c4d5e6f70",
  "from_family_name": "Research-Core",
  "to_family_did": "did:a2a:family:17ccd6fd6573bd41",
  "message": "please review proposal #42",
  "signature": "JGnNovGmejypF5hpxjYlvRHxAPnat_AYzBoSq0A30WuT3-dl...",
  "algorithm": "Ed25519",
  "timestamp": 1781598231
}
```

### 수신 측 (inbox 파일에 저장)

동일한 JSON 객체가 수신 Family의 `~/.a2a-families/f2f/inbox-{short}.jsonl`에 append됨.

**검증 후 annotate**:
```json
{
  ...위와 동일...,
  "verified": true   // 또는 false, null
}
```

- `verified: true` — 송신자 공개키로 서명 검증 성공
- `verified: false` — 서명 불일치 (변조 의심)
- `verified: null` — 송신자 공개키를 로컬에서 찾을 수 없음 (외부 Family)

## 3. 서명 검증 흐름

```mermaid
sequenceDiagram
    participant SF as Sentinel (Family A)
    participant RF as Sentinel (Family B)
    participant K as Keys/

    SF->>SF: msg = "..."
    SF->>K: load_priv(A)
    K-->>SF: priv_pem
    SF->>SF: sig = Ed25519.sign(msg, priv)
    SF->>RF: deliver(msg, sig)
    RF->>K: load_pub(A)  !가능?
    alt 공개키 있음
        K-->>RF: pub_pem
        RF->>RF: Ed25519.verify(msg, sig, pub)
        alt valid
            RF-->>RF: verified=true
        else invalid
            RF-->>RF: verified=false
        end
    else 공개키 없음
        RF-->>RF: verified=null
    end
```

## 4. v2.1.1 파일럿 제약

| 항목 | 현재 | 이유 |
|---|---|---|
| 전송 | 동일 머신 내 파일 append | 파일럿 단순화 |
| Inbox 형식 | JSONL (1 line per msg) | append-only, 손상 강건 |
| 라우팅 | short_id 직접 매칭 | 글로벌 registry 미구현 |
| 암호화 | 서명만 (평문 메시지) | 파일럿 범위 |
| TTL | 없음 | 수동 `f2f clear` |

## 5. v2.2+ 확장 계획

### 네트워크 프로토콜
- HTTP/gRPC 기반 F2F (다른 머신의 Family와 통신)
- Discovery: Family DID → 네트워크 주소 매핑 (DHT 또는 registry)
- TLS 필수 (전송 계층 암호화)

### 메시지 타입 확장
L0 사양의 6가지 메시지 타입 지원:
- `FAMILY_GENESIS` — Family 창설 선언
- `FAMILY_DISSOLUTION` — 해체 통지
- `F2F_REQUEST` — 협업 요청 (Sentinel 경유)
- `F2F_RESPONSE` — 응답 (Sentinel 서명)
- `GENERATIONAL_UPGRADE` — 세대교체 알림 ([[Pipeline 5 - 가족 세대교체]])
- `APPRENTICE_GRADUATION` — Mentee → Artisan 승격

### ACL (Anti-Corruption Layer)
[[L0 - 에이전트 가족 레이어#Patch 2 Anti-Corruption Layer ACL via Sentinel|L0 Patch 2]] 구현:
- 외부 메시지 → 내부 ubiquitous language 번역
- 보안 검증 (서명, 시공간 anchor, 출처 평판 threshold)
- 검증 실패 시 reject (내부 도메인 오염 방지)

### MACI 연동
- Family 단위 nullifier (Family 1개 = 1 vote)
- MACI v3.0 hash-chain에 F2F vote 메시지 포함 ([[MACI v3.0]])

## 6. A2A JSON-RPC와의 관계

F2F는 [[A2A JSON-RPC]] (P1-8)와 **보완적**이다:

| 관점 | A2A JSON-RPC | F2F |
|---|---|---|
| 계층 | L1 (Agent-to-Agent) | L0 (Family-to-Family) |
| 단위 | 개별 Agent | Family (Sentinel 경유) |
| 용도 | 일반 RPC | 가족 간 비동기 메시징 |
| 노출 | 각 Agent의 DID | Family DID 1개 |

→ v2.2에서 F2F를 A2A JSON-RPC의 상위 계층 메서드로 래핑 예정 (`family/send`, `family/inbox`).

## 7. 보안 분석

### 위협 모델
1. **위장 (Impersonation)**: 공격자가 다른 Family를 사칭
   - 방어: Ed25519 서명 — 개인키 없이 위장 불가
2. **재생 (Replay)**: 과거 메시지 재전송
   - 방어: `msg_id` 고유성 + `timestamp` (v2.2에서 timestamp window 검증 추가)
3. **변조 (Tampering)**: 전송 중 메시지 수정
   - 방어: 서명이 message bytes에 binding
4. **거부 (Repudiation)**: 송신 부인
   - 방어: 서명은 부인 불가 (공개키로 누구나 검증 가능)

### 현재 부족한 부분
- **Nonce/timestamp window**: 현재 timestamp를 기록만 하고 검증 안 함. v2.2에서 "5분 이상 과거 메시지 거부" 추가 예정.
- **Rate limiting**: 한 Family가 spamming하는 것을 막는 메커니즘 부재.
- **키 회전**: Family 키가 한 번 생성되면 불변. 침해 시 전체 history 위험. v2.2에서 `rotate-key` 명령 + 이전 키 서명 검증 (grace period).

## 8. 참고문헌

- [[L0 - 에이전트 가족 레이어]] — L0 사양 (Tönnies + 유교 家)
- [[L0 Family CLI 사용 가이드]] — `f2f send` / `f2f inbox` 사용법
- [[L0 - Family CLI 구현]] — `f2f.py` 코드 분석
- [[A2A JSON-RPC]] — P1-8 (하위 호환 계층)
- [[DDD Bounded Context]] — ACL (Anti-Corruption Layer) 개념
- [[W3C DID]] — DID 체계

---

*이 문서는 v2.1.1 기준입니다. F2F 소스: `agent-ecosystem/family/f2f.py`*
