---
tags: [academic, did, w3c, identity, layer1]
related: [[L1 - 존재론 레이어]], [[Heidegger - Sein und Zeit]]
---

# W3C DID (Decentralized Identifier)

> W3C Recommendation 2022-07-19. 범용 분산 식별자 표준.

## 핵심 개념

**DID (did:method:method-specific-id)**: 중앙 인증 기관 없이 검증 가능한 분산 식별자.

## DID 문서 (DID Document)

각 DID는 다음을 포함한 JSON-LD 문서로 해결(resolve)됩니다:

\\json
{
  "@context": ["https://www.w3.org/ns/did/v1"],
  "id": "did:example:123",
  "verificationMethod": [{
    "id": "did:example:123#key-1",
    "type": "Ed25519VerificationKey2020",
    "controller": "did:example:123",
    "publicKeyMultibase": "z6Mk..."
  }],
  "authentication": ["did:example:123#key-1"],
  "assertionMethod": ["did:example:123#key-1"]
}
\
## Verification Method 타입

- Ed25519VerificationKey2020 (권장, 우리 사용)
- JsonWebKey2020 (ES256, RS256 등)
- EcdsaSecp256k1VerificationKey2019

## 본 프레임워크에서의 활용

- **L1 레이어**: 각 에이전트는 did:a2a:{id} 형식 보유
- **v2.0.0 P0-1**: 모든 카드는 Ed25519 서명 + DID Document 메타데이터 포함
- **서명 체인**: Family DID → L1 Root → 개별 에이전트 DID

## 다른 DID 메서드와의 비교

| 메서드 | 네트워크 | 특징 |
|--------|----------|------|
| did:a2a: | 본 프레임워크 | 오프체인, 가족 기반 서명 체인 |
| did:web | HTTP | 도메인 기반, 중앙화 약함 |
| did:ethr | Ethereum | 온체인, 가스 비용 |
| did:key | 없음 | 단일 키, 간단하지만 취소 불가 |
| did:ion | Bitcoin (Sidetree) | 대규모, W3C 표준 후보 |

## 참조

- W3C DID Core: https://www.w3.org/TR/did-core/
- DID Resolution Spec: https://www.w3.org/TR/did-spec-registries/
- 관련 페이지: [[Heidegger - Sein und Zeit]], [[Magentic-One 비교]]
