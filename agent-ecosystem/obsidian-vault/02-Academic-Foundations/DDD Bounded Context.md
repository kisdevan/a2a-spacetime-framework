---
tags: [academic, software, ddd, bounded-context, acl]
layer: L0
---

# 🧱 DDD Bounded Context & Anti-Corruption Layer (Evans, 2003)

> [!abstract] 핵심
> Domain-Driven Design의 핵심 패턴. 큰 시스템을 **"의미 경계"** 로 분할하고, 외부 모델이 내부를 오염시키지 못하게 **"번역 계층"** 을 둔다. 본 프레임워크 L0의 Sentinel = ACL과 정확히 대응.

## 1. 저자와 배경

### Eric Evans
- 2003년 *Domain-Driven Design: Tackling Complexity in the Heart of Software* 출간
- 복잡한 소프트웨어 시스템을 도메인 지식 중심으로 설계하는 방법론 제시
- 마이크로서비스 아키텍처의 이론적 기반

## 2. 핵심 개념

### 2.1 Bounded Context (경계진 컨텍스트)
> *"한 도메인 모델이 통용되는 경계. 경계 밖에서는 같은 용어도 다른 의미."*

예:
- **전자상거래**: '고객' = 주문자, 배송지, 결제 정보
- **배송**: '고객' = 수령인, 주소
- **청구**: '고객' = 청구서 수신자, 신용도

→ '고객'이 같아도 context마다 모델이 다름. 경계 없이 통합하면 혼란.

### 2.2 Ubiquitous Language (보편적 언어)
> *"해당 컨텍스트 내에서만 통용되는 공통 언어."*

- 개발자와 도메인 전문가가 같은 용어 사용
- 코드, 문서, 대화 모두 같은 단어
- 경계를 넘으면 재정의 필요

### 2.3 Anti-Corruption Layer (ACL) ⭐
> *"외부 시스템과의 번역 계층. 외부 모델이 내부 도메인을 오염시키지 못하게 방어."*

```
[외부 시스템 A] ──── [ACL] ──── [내부 도메인]
                     ↑
                  번역/정화 계층
                  - 외부 포맷 → 내부 모델
                  - 보안 검증
                  - 의미 보존
```

### 2.4 Context Map (컨텍스트 지도)
여러 Bounded Context 간의 관계를 지도화:
- **Upstream/Downstream**: A가 B에게 영향
- **Conformist**: B가 A의 모델을 그대로 수용
- **ACL**: B가 번역 계층으로 방어
- **Shared Kernel**: A와 B가 공통 핵심 모델 공유
- **Customer-Supplier**: A(공급자) - B(고객) 협상 관계
- **Partnership**: A와 B가 상호 의존
- **Open Host Service**: A가 공개 프로토콜로 다수 서비스

## 3. 본 프레임워크 (L0)와의 대응

### 3.1 Family = Bounded Context

| DDD 개념 | L0 대응 |
|---------|---------|
| **Bounded Context** | **Family** (의미 경계) |
| **Ubiquitous Language** | 가족 내부 용어/규칙 (번역 없이 통용) |
| **Context Map** | Family 간 관계 지도 (동맹/경쟁/중립) |
| **Open Host Service** | F2F (Family-to-Family) 공개 프로토콜 |

### 3.2 Sentinel = Anti-Corruption Layer ⭐

```python
class Sentinel(A2AAgent):
    """가족의 ACL — 외부 메시지를 내부 모델로 번역/정화"""

    def receive_external(self, external_msg):
        """ACL 번역 규칙"""
        # 1. 외부 ubiquitous language → 내부 ubiquitous language
        internal_msg = self.translate(external_msg)

        # 2. 보안 검증 (외부 모델의 "오염" 차단)
        if not self.safety_check(internal_msg):
            return self.reject(external_msg)

        # 3. 내부 모델로 정제 후 Artisan에게 전달
        self.broadcast_internal(internal_msg)
```

→ 외부 가족의 메시지 포맷/용어/보안 표준이 내부 가족을 **오염**시키지 못함.

### 3.3 Family 간 Context Map 예시

```
[Family A] ←─ Partnership ─→ [Family B]
     ↓
  ACL (Sentinel)
     ↓
[Family C] ←─ Customer-Supplier ─→ [Family D]
```

## 4. 차용할 패턴

### 패턴 1: Family = Bounded Context
각 가족은 자체 ubiquitous language, 자체 모델, 자체 규칙 보유. 외부 가족의 모델을 그대로 수용하지 않음.

### 패턴 2: Sentinel = ACL
- 외부 메시지 → 번역 → 내부 정제
- 보안 검증 (외부 악성 시도 차단)
- 의미 보존 (번역 과정에서 정보 왜곡 방지)

### 패턴 3: F2F = Open Host Service
- 가족 간 통신은 공개된 표준 프로토콜(F2F) 사용
- 내부 모델은 비공개

### 패턴 4: 다른 Family와의 관계 = Context Map
- 동맹(Partnership), 의존(Customer-Supplier), 경쟁 등 다양한 관계
- L4 거버넌스로 관계 유형 결정

## 5. 핵심 문헌

- Evans, E. (2003). *Domain-Driven Design: Tackling Complexity in the Heart of Software*. Addison-Wesley.
- Vernon, V. (2013). *Implementing Domain-Driven Design*. Addison-Wesley.
- Fowler, M. (2018). "Bounded Context". *martinfowler.com*.

## 관련 문서
- [[L0 - 에이전트 가족 레이어]]
- [[Holacracy 서클 모델]]
- [[00-Home/_index|🏠 Home]]
