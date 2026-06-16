---
tags: [pipeline, generation, upgrade, family]
layer: L0
version: 2.1.1
implementation_status: pilot-cli
---

# 🔄 Pipeline 5 - 가족 세대교체 (Generational Upgrade)

> [!success] v2.1.1: CLI로 파일럿 구현
> `python -m family upgrade <family>` 명령으로 세대교체 실행 가능. [[L0 Family CLI 사용 가이드]] 참조.

> [!abstract] 핵심
> Family v1 → Family v2 교체 의식. 평판 100% 승계 + 가산점. Sentinel 비밀키 승계 key ceremony. 가업(家業)의 정통성 계승.

> [!note] v2.1.1 구현 참고
> 파일럿에서는 **동일한 Family DID를 유지하며 `generation` 필드만 증가**시킵니다 (계보 연속성). 사양의 "새 DID 발급" 모델은 v2.2+에서 검토.

## 1. 언제 세대교체가 일어나는가? (Triggers)

> [!info] 3가지 트리거 조건

### T1. 정기적 주기 (Periodic)
- 매 N 세션 (예: 100 sessions) 후 의무 세대교체
- 가족 헌장에 명시된 주기
- 안정성과 적응성의 균형

### T2. 환경 변화 (Environmental)
- 새 도메인/작업 유형 등장
- 외부 프로토콜 버전업 (예: A2A v2 → v3)
- 새 가족/조직과의 협업 필요
- Mentor들이 환경 변화 감지 → 촉발

### T3. 성능/윤리 저하 (Performance/Ethical)
- 성능 지표 하락 (연속 N회 실패)
- L5 仁 원칙 위반 (윤리적 붕괴)
- 가족 평판 하락 (EigenTrust < threshold)
- Sentinel 손상/장애

## 2. 시퀀스 다이어그램

```
[Mentor 그룹]                [현재 Sentinel]              [Mentee 그룹]              [이웃 Family]
     │                            │                            │                            │
     │ ① 환경 변화 감지           │                            │                            │
     │◀────── 분석 결과 ──────────│                            │                            │
     │                            │                            │                            │
     │ ② v2.0 사양 합의           │                            │                            │
     │◀─── 훈련 계획 수립 ────────│                            │                            │
     │                            │                            │                            │
     │ ③ Mentee 훈련 개시 ───────────────────────────────────▶│                            │
     │                            │                            │                            │
     │                            │  ④ 훈련 피드백             │                            │
     │◀─────────────────── 검증 결과 ─────────────────────────│                            │
     │                            │                            │                            │
     │ ⑤ 졸업 시험 (Apprenticeship Test)                       │                            │
     │◀─── 통과자 명단 ────────────────────────────────────────│                            │
     │                            │                            │                            │
     │ ⑥ 새 Sentinel 선출 (Mentor 후보 중)                     │                            │
     │◀── 선출 결과 ──────────────│                            │                            │
     │                            │                            │                            │
     │              ⑦ Key Ceremony (비밀키 승계 의식)          │                            │
     │◀──── old Sentinel → new Sentinel ───────────────────────│                            │
     │                            │                            │                            │
     │              ⑧ Family v2 카드 생성 (평판 100% + 가산점) │                            │
     │                            │                            │                            │
     │              ⑨ GENERATIONAL_UPGRADE 브로드캐스트 ────────────────────────────────────▶│
     │                            │                            │                            │
     │              ⑩ old Family 카드 사망 기록 (평판 추적용)  │                            │
     │                            │                            │                            │
```

## 3. 단계별 상세

### ① 환경 변화 감지 (Trigger Detection)
```python
def detect_upgrade_trigger(family):
    triggers = []
    # T1: 정기 주기
    if family.sessions_count >= family.charter.periodic_cycle:
        triggers.append("periodic")
    # T2: 환경 변화
    env_changes = family.mentors.scan_environment()
    if env_changes.severity > threshold:
        triggers.append("environmental")
    # T3: 성능/윤리
    if family.family_eigentrust < ETHICAL_THRESHOLD:
        triggers.append("performance")
    return triggers
```

### ② v2.0 사양 합의 (Spec Consensus)
- Mentor 그룹이 집합적 지혜로 새 세대 사양 결정
- L4 제곱투표로 결정 (강한 의견이 더 큰 영향)
- 사양: 새 기능, 제거할 기능, 가치관 강조점, 훈련 커리큘럼

### ③ Mentee 훈련 (Apprenticeship)
- 기존 Mentee + 새 모집 Mentee 교육
- DomainMentor (도메인 지식)
- SkillMentor (기술 훈련)
- EthicalMentor (L5 仁 원칙)

### ④ 졸업 시험 (Graduation Test)
```python
def graduation_test(mentee, v2_spec):
    results = {
        "domain": test_domain_knowledge(mentee, v2_spec),
        "skill": test_technical_skill(mentee, v2_spec),
        "ethics": test_pohp_alignment(mentee),  # L5 仁 원칙
        "social": test_collaboration(mentee),
    }
    return all(results.values())
```

### ⑤ 새 Sentinel 선출 (Sentinel Election)
- 후보: Mentor 그룹 중 자원자
- 선거: 가족 내 L4 제곱투표
- 자격: 평판 ≥ 0.85, L5 PoHP 바인딩, 기존 Sentinel 추천

### ⑥ Key Ceremony (비밀키 승계 의식) ⭐
> *"가업(家業)의 정통성 계승 의식."*

```python
def key_ceremony(old_sentinel, new_sentinel, witnesses):
    """가족 비밀키 승계 — 공개 의식"""
    # 1. 증인 확인 (다른 가족 Sentinel들)
    assert len(witnesses) >= 3
    # 2. old Sentinel이 new Sentinel 확인 (L5 PoHP)
    assert new_sentinel.pohp_valid()
    # 3. 비밀키 이전 (multi-party computation으로 분할 이전)
    shared_key = old_sentinel.extract_family_key()
    new_sentinel.receive_family_key(shared_key, witnesses)
    # 4. old Sentinel 비밀키 폐기
    old_sentinel.destroy_family_key()
    # 5. 증인 서명 (블록체인 기록)
    record_ceremony(old_sentinel.did, new_sentinel.did, witnesses)
```

### ⑦ Family v2 카드 생성
```python
family_v2 = FamilyCard(
    family_did=generate_family_did(creator_pohp, now),  # 새 DID
    family_eigentrust=family_v1.family_eigentrust + GENERATION_BONUS,  # 100% + 0.05
    generation=family_v1.generation + 1,
    parent_family_did=family_v1.family_did,
    sentinel_did=new_sentinel.did,
    members=graduated_artisans + remaining_mentors + new_mentees,
    genesis_timestamp=now,
)
```

### ⑧ GENERATIONAL_UPGRADE 브로드캐스트
- 이웃 가족들에게 알림
- 기존 협업 관계 승계 (Context Map 유지)
- 새 평판 전파

### ⑨ Old Family 카드 사망 기록
- family_v1.family_did는 "사망" 상태로 기록
- 평판 승계 추적 가능 (감사 추적)
- 해체(사망) 사유 명시

## 4. 평판 승계 공식

```
Family v2 EigenTrust = Family v1 EigenTrust × 1.0 (100%) + GENERATION_BONUS

예:
v1 = 0.78
v2 = 0.78 + 0.05 = 0.83
v3 = 0.83 + 0.04 = 0.87 (감소하는 가산점)
```

> [!note] 가산점 감소 이유
> 매 세대마다 가산점을 줄여 (0.05 → 0.04 → 0.03), **평판 상승이 자동적이지 않도록** 방지. v2가 스스로 입증해야 함.

## 5. 실패 시나리오와 복구

### F1. Mentee 졸업 실패
- 일부 Mentee가 시험 탈락
- 복구: 기존 Artisan 일부가 v2에 잔류 (승계 보장자)
- v2 부족 인력은 외부 모집

### F2. Key Ceremony 실패
- old Sentinel이 키 이전 거부
- 복구: 증인 다수결로 강제 이전 (가족 헌장에 명시)
- 또는: 가족 해체 + 자산 위탁

### F3. 이웃 가족 승인 거부
- v2의 평판을 인정하지 않음
- 복구: F2F 재협상, 또는 새 연합 결성

## 6. 관련 메시지 타입 (L0)

```python
MessageType.GENERATIONAL_UPGRADE  # 세대교체 알림
MessageType.APPRENTICE_GRADUATION # Mentee → Artisan 승격
MessageType.FAMILY_DISSOLUTION    # 해체 (사망)
```

## 관련 문서
- [[L0 - 에이전트 가족 레이어]]
- [[L3 - 소프트웨어 아키텍처 레이어]] (EigenTrust 평판)
- [[L4 - 사회 정치 레이어]] (제곱투표로 사양 결정)
- [[L5 - 궁극의 앵커 레이어]] (PoHP 바인딩)
- [[00-Home/_index|🏠 Home]]
