---
created: 2026-06-15
layer: L1
tags: [privacy, semaphore, zk-snark, anonymous-credentials, nullifier]
version: 2.1.0
---

# Semaphore v4 LIMT

> **P1-6 업그레이드 (v2.1.0)**: [[L1 - 존재론 레이어|L1]] / [[L3 - 소프트웨어 아키텍처 레이어|L3]] 익명 멤버십 증명. zk-SNARK 기반으로 신원을 드러내지 않고 신뢰 그룹 소속을 증명합니다.

## 핵심 개념

**문제**: 에이전트가 "나는 신뢰 그룹 X의 멤버다"를 증명해야 하지만, 평판 질의 시 신원 노출은 MEV 공격, 가격 차별, 프라이버시 침해로 이어짐.

**해결**: Semaphore v4 (PSE, 2025)의 zk-SNARK 회원 증명.

**속성**:
1. **Identity privacy**: 증명은 identity privkey를 포함하지 않음
2. **Nullifier uniqueness**: `(identity, signal)` 쌍별 결정적 nullifier → 재생 공격 차단
3. **Unforgeability**: identity secret을 아는 자만 증명 생성 가능

## 프로토콜

```
1. Setup: Coordinator creates group with Merkle root R
2. Register: Member i joins → commitment C_i = H(privkey_i, group) added to tree
3. Prove: Member proves membership for signal S
   - Nullifier: N = H(H(privkey || "nullifier-seed") || S)
   - Proof: zk-SNARK proving "I know privkey s.t. C_i in tree(R),
            and N correctly derived from privkey and S"
4. Verify: Coordinator checks nullifier fresh + zk-SNARK valid
```

## 시뮬레이션 모드 구현 (v2.1.0)

Windows 환경의 snarkjs WASM 제약으로 인해 먼저 시뮬레이션 구현을 제공. Production zk-SNARK은 v2.2+로 예정.

```python
# a2a/protocol.py
class SemaphoreLIMT:
    def register_member(self, identity_privkey, group_id=None):
        commitment = H(f"{privkey}:{group_id}")
        nullifier_seed = H(f"{privkey}:nullifier-seed")
        # Add commitment to group Merkle tree
        self.group_roots[gid] = self._merkle_root(members)

    def prove_membership(self, identity_privkey, signal):
        nullifier = H(f"{nullifier_seed}:{signal}")[:32]
        if nullifier in self.used_nullifiers:
            raise ValueError("Replay blocked")
        # Simulation proof (production: zk-SNARK)
        return {
            "nullifier": nullifier,
            "signal": signal,
            "merkle_root": ...,
            "proof": H(f"proof:{commitment}:{signal}:{root}"),
            "mode": "simulation",
        }

    def verify_membership(self, bundle):
        # Required fields, nullifier fresh, merkle_root valid
        self.used_nullifiers.add(bundle["nullifier"])
        return True
```

## 시험 결과 (v2.1.0 E2E)

**시나리오**: 3명 등록 → 1명이 signal "vote-prop-1"로 증명

| 검증 | 결과 |
|---|---|
| Proof verified | ✅ True |
| Anonymous (no identity leak) | ✅ True |
| Replay attack blocked (same identity+signal) | ✅ True |
| Different signal → different nullifier | ✅ True |
| Nullifier one-time use (double-verify rejected) | ✅ True |
| Non-member rejected | ✅ True |

## Production 전환 가이드 (v2.2+)

1. `cryptography` 외에 `py-arkworks-bls12381` 또는 `snarkjs` (WASM) 의존성 추가
2. Baby_jubjub 곡선 기반 identity keypair 생성
3. Poseidon 해시로 commitment/nullifier 계산
4. `prove_membership`/`verify_membership`을 snarkjs 호출로 교체
5. 회로(circuit): `GroupMembership.circom` 컴파일 → zkey

## 활용 시나리오

- **익명 투표**: [[MACI v3.0]]와 결합하여 완전한 privacy-preserving 거버넌스
- **평판 질의**: [[TrustFlow]] 벡터를 드러내지 않고 그룹 소속 증명
- **접근 제어**: 신원 메타데이터 없이 권한 등급 증명

## 참고 문헌

- Privacy & Scaling Explorations, "Semaphore v4 Specification" (2025)
- [[W3C DID]] - 분산 신원 기반 계층
- [[YC3 EigenTrust]] - 평판 계산 (L3)
