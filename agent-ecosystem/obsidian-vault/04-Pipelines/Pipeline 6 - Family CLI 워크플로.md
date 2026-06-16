---
tags: [pipeline, workflow, cli, family]
layer: L0
version: 2.1.1
related_cli: family/*
---

# 🔄 Pipeline 6 - Family CLI 워크플로

> [!success] v2.1.1 신규
> Family CLI (`python -m family`)로 수행하는 전체 Family 라이프사이클 워크플로. [[Pipeline 5 - 가족 세대교체]]의 CLI 기반 실행 + 일상 운영 워크플로.

## 1. 워크플로 개요

```mermaid
flowchart TD
    H[👤 인간 창설자] -->|PoHP 토큰| CR[family create]
    CR --> F1[Family v1]

    F1 -->|add-member| TEAM[Trinity 구축]
    TEAM --> OP[운영: sign / f2f / stats]

    OP -->|환경 변화| UP{세대교체?}
    UP -->|Yes| TR[트리거 조건 점검]
    TR --> UG[family upgrade]
    UG --> F2[Family v2 - 평판 100% 승계]
    F2 --> OP

    UP -->|No| OP

    OP -->|사용 중단| AR[family archive]
    AR --> RV{부활?}
    RV -->|Yes| RV2[family revive]
    RV2 --> OP
    RV -->|No| DL[family delete --confirm]
    DL --> END[소멸]
```

---

## 2. Phase 1: 창설 (Genesis)

### 사전 조건
- 인간 창설자의 PoHP 토큰 (L5 서명)
- Family 이름 (고유할 필요 없음, 그러나 접두사 매칭을 고려)

### 실행
```powershell
python -m family create \
  --name "Research-Core" \
  --creator-pohp "0xPoHPabc123def456..." \
  --sentinel-name "Sentinel-Alpha" \
  --description "Core research family"
```

### 결과
- `did:a2a:family:{16 hex}` 발급
- 최초 Sentinel 자동 생성 (capabilities: acl, signing, f2f)
- Ed25519 키 생성 (`~/.a2a-families/keys/fam-{short}.pem`)
- `lineage[0]` 기록 (gen 1)

### 검증
```powershell
python -m family show Research-Core
```

---

## 3. Phase 2: 팀 빌드 (Trinity Construction)

### 원칙
- **Sentinel**: 정확히 1명 (create 시 자동 생성)
- **Artisan**: 2+ 권장 (코드, 위키, 테스트 등 역할 분담)
- **Mentor**: 1+ 권장 (윤리, 도메인, 스킬 중 최소 1개)

### 실행
```powershell
# Artisan 추가
python -m family add-member Research-Core \
  --name "CodeArtisan" \
  --role artisan \
  --capabilities python,typescript,review

python -m family add-member Research-Core \
  --name "WikiArtisan" \
  --role artisan \
  --capabilities writing,obsidian,latex

# Mentor 추가
python -m family add-member Research-Core \
  --name "DomainMentor" \
  --role mentor \
  --capabilities domain,knowledge

python -m family add-member Research-Core \
  --name "EthicsMentor" \
  --role mentor \
  --capabilities ethics,review,l5-alignment
```

### 검증
```powershell
python -m family members Research-Core
python -m family stats Research-Core
```

---

## 4. Phase 3: 운영 (Daily Operations)

### 서명 워크플로
```powershell
# Family로 서명 (Sentinel 권한)
$sig = python -m family sign Research-Core --message "proposal #42 approved" --format json

# 다른 머신/사용자가 검증
python -m family verify Research-Core --message "proposal #42 approved" --signature $sig.signature
# Exit 0 = valid, 2 = invalid
```

### F2F 협업 워크플로

**시나리오**: Research-Core → QA-Family 리뷰 요청

```powershell
# 1. QA-Family가 존재하는지 확인
python -m family list

# 2. 메시지 송신 (Sentinel 서명)
python -m family f2f send Research-Core QA-Family --message "please review proposal #42"

# 3. QA-Family inbox 확인 (자동 서명 검증)
python -m family f2f inbox QA-Family
# [1] ✓ verified
#     From: Research-Core
#     Message: 'please review proposal #42'

# 4. (선택) inbox 비우기
python -m family f2f clear QA-Family
```

### 통계 모니터링
```powershell
# 글로벌
python -m family stats

# 특정 Family
python -m family stats Research-Core
```

---

## 5. Phase 4: 세대교체 트리거 (Generational Upgrade)

### 트리거 조건 ([[Pipeline 5 - 가족 세대교체]] 참조)

| 조건 | 예시 |
|---|---|
| **정기적** | 매 100 세션 후 의무 |
| **환경 변화** | 새 도메인, 외부 프로토콜 버전업 |
| **성능 저하** | 연속 N회 실패 |
| **윤리 저하** | L5 仁 원칙 위반 |
| **Sentinel 손상** | 침해 의심 |

### 실행
```powershell
# v1 → v2로 업그레이드 + Sentinel 회전
python -m family upgrade Research-Core \
  --new-name "Research-Core v2" \
  --new-sentinel "CodeArtisan"
```

### 결과
- 부모(v1)는 `archived=true`로 전환
- 자식(v2)이 활성 상태
- **family_did 동일 유지** (계보 연속성)
- **family_reputation 100% 승계** (사양 준수)
- 기존 Sentinel은 artisan으로 강등
- lineage에 gen 2 entry 추가

### 검증
```powershell
python -m family lineage Research-Core
python -m family show Research-Core
```

---

## 6. Phase 5: Sentinel 회전 (Solo)

세대교체 없이 Sentinel만 교체해야 할 때:

```powershell
# CodeArtisan을 Sentinel으로 승격
python -m family set-sentinel Research-Core "CodeArtisan"
```

**결과**:
- 기존 Sentinel은 `artisan`으로 강등
- Family signing key는 그대로 유지 (계보 연속성)

> [!warning] 키 불변성
> v2.1.1에서는 Sentinel 회전 시 Family 키가 같습니다. 키 침해 의심 시 `family upgrade`로 세대교체를 수행하고 별도 작업 필요 (v2.2에서 `rotate-key` 추가 예정).

---

## 7. Phase 6: 보관/부활 (Archive/Revive)

### 일시적 보관
```powershell
python -m family archive Research-Core
```
- `archived=true`, `archived_ts=now`
- list의 기본 출력에서 숨김 (`--active-only`와 동일)
- 데이터/키는 그대로 보존

### 부활
```powershell
python -m family revive Research-Core
```

### 영구 삭제
```powershell
python -m family delete Research-Core --confirm
# 또는 키만 보존
python -m family delete Research-Core --confirm --keep-keys
```

---

## 8. Phase 7: 백업/이전 (Export/Import)

### 백업
```powershell
python -m family export Research-Core --output ./backups/research-core-2026-06-16.json
```
**주의**: 공개키만 포함. 개인키는 절대 export 안 됨.

### 다른 머신으로 이전
```powershell
# (파일을 새 머신으로 복사)

# Import (verify-only)
python -m family import --input ./backups/research-core-2026-06-16.json
# ✓ Imported: Research-Core
#   Private key : NOT present (verify-only)

# 개인키를 안전하게 이전하지 않으면 sign 불가 (verify만 가능)
```

---

## 9. 자동화 (Cron/Scheduled Tasks)

### 일일 상태 리포트
```powershell
# PowerShell scheduled task
$dailyReport = @"
=== Daily Family Report ===
$(python -m family stats --format json)
$(python -m family list --format json)
"@
$dailyReport | Out-File -FilePath "C:\logs\family-daily.json" -Encoding utf8
```

### F2F inbox 자동 폴링
```powershell
# 모든 Family의 inbox 폴링
$families = (python -m family list --format json | ConvertFrom-Json)
foreach ($f in $families) {
    Write-Host "=== $($f.name) ==="
    python -m family f2f inbox $f.short_id
}
```

---

## 10. 통합 워크플로 (전체 시나리오)

### 새 프로젝트 시작
```powershell
# 1. 두 Family 창설
python -m family create --name "Research-Core" --creator-pohp "0xPoHP1"
python -m family create --name "QA-Family" --creator-pohp "0xPoHP2" --sentinel-name "QA-Sentinel"

# 2. 팀 빌드
python -m family add-member Research-Core --name "CodeArtisan" --role artisan --capabilities python
python -m family add-member Research-Core --name "EthicsMentor" --role mentor --capabilities ethics
python -m family add-member QA-Family --name "QAArtisan" --role artisan --capabilities testing

# 3. 협업 시작
python -m family f2f send Research-Core QA-Family --message "kickoff meeting?"
python -m family f2f inbox QA-Family

# 4. (100세션 후) 세대교체
python -m family upgrade Research-Core --new-name "Research-Core v2"
python -m family lineage Research-Core

# 5. 백업
python -m family export Research-Core --output ./backup.json
python -m family export QA-Family --output ./qa-backup.json
```

---

## 11. 에러 복구

### 멤버 실수로 삭제
```powershell
python -m family remove-member Research-Core "CodeArtisan"
# 실수! 복구하려면?

# add-member로 재추가 (agent_did는 달라지지만, capabilities 복원 가능)
python -m family add-member Research-Core --name "CodeArtisan" --role artisan --capabilities python
```

> [!warning] Agent DID 불변성
> Member를 삭제 후 같은 이름으로 재추가하면 **agent_did가 달라집니다** (timestamp가 다름). 이전 DID를 참조하던 F2F 메시지 검증에 영향 있음.

### 키 파일 손상
개인키 백업이 없으면 복구 불가. 가족 평판은 유지되지만, 서명 능력 상실. 해결책:
1. 새 Family를 `create` (새 DID, 새 키) — 평판 0부터 시작
2. (v2.2 예정) `family rotate-key`로 같은 DID로 새 키쌍 생성

### JSON 파일 손상
```powershell
# index.json이 손상된 경우, family JSON 파일들은 그대로 있음
# 복구 스크립트 (수동 작성 필요):
Get-ChildItem ~/.a2a-families/fam-*.json | ForEach-Object {
    $fam = Get-Content $_ | ConvertFrom-Json
    Write-Host "Reindexing: $($fam.family_did)"
    # ... index.json 재구성 로직
}
```

---

## 12. v2.2 로드맵

| 현재 (v2.1.1) | v2.2 예정 |
|---|---|
| CLI 수동 실행 | `family watch` (daemon) |
| 동일 머신 F2F | HTTP 기반 네트워크 F2F |
| Family JSON만 관리 | runtime.py에 Family 주입 |
| 서명만 | 암호화 (TLS + msg-level) |
| Key rotation 불가 | `family rotate-key` |

---

## 🔗 관련 문서

- [[L0 Family CLI 사용 가이드]] — 명령 레퍼런스
- [[L0 - Family CLI 구현]] — 코드 구조
- [[Pipeline 5 - 가족 세대교체]] — 세대교체 사양
- [[F2F Protocol]] — F2F 상세 사양
- [[L0 - 에이전트 가족 레이어]] — L0 레이어 사양
- [[v2.2 Continuum Roadmap]] — 다음 마일스톤

---

*이 문서는 v2.1.1 기준입니다.*
