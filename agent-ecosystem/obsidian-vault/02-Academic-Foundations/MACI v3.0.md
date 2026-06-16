---
created: 2026-06-15
layer: L4
tags: [governance, maci, anti-collusion, hash-chain, bribery-defense]
version: 2.1.0
---

# MACI v3.0 Hash-Chain Tracking

> **P1-7 업그레이드 (v2.1.0)**: [[L4 - 사회 정치 레이어|L4]] 거버넌스의 투표 추적을 해시 체인으로 강화하여 코디네이터 부패를 탐지 가능하게 만듭니다.

## 배경

**MACI** (Minimal Anti-Collusion Infrastructure)는 투표 매수·협잡 방지 프레임워크. 투표자가 투표 내용을 증명할 수 없게 만들어 뇌물 수수자가 결과를 확인하지 못하게 함.

**v2.5 수준 (기존)**: 단순 nullifier set으로 중복 투표 방지. 그러나 코디네이터가 투표를 은밀히 삭제·변경해도 탐지 불가.

**MACI v3.0 (2025-11)**: SHA-256 해시 체인으로 모든 투표를 연결. 코디네이터가 임의 블록을 수정하면 체인이 끊어짐.

## 해시 체인 구조

```
block_0 = H(GENESIS || nullifier_0 || vote_0 || coordinator)
block_1 = H(block_0 || nullifier_1 || vote_1 || coordinator)
block_2 = H(block_1 || nullifier_2 || vote_2 || coordinator)
...
block_n = H(block_{n-1} || nullifier_n || vote_n || coordinator)
```

**속성**:
- **Tamper-evidence**: 어느 블록이든 수정하면 모든 후속 블록 해시가 변경
- **Order-evidence**: 순서 변경 시 체인 끊어짐
- **Receipt-based verification**: 투표자는 자신의 `chain_index`로 투표 포함 증명

## 구현 (`agents/governor.py`)

```python
class MACIv3Tracker:
    CHAIN_GENESIS = b"\x00" * 32  # 고정 시작점

    def submit_vote(self, voter_pubkey, proposal_id, direction, credits, nonce=0):
        nullifier = H(f"{voter_pubkey}:{proposal_id}:{nonce}")[:32]
        if nullifier in self.nullifier_set:
            raise ValueError("Double-vote detected")
        vote_payload = f"{proposal_id}|{direction}|{credits}".encode()
        prev = self.vote_chain[-1] if self.vote_chain else self.CHAIN_GENESIS
        current = SHA256(prev || nullifier || vote_payload || coordinator)
        self.vote_chain.append(current)
        return {"chain_index": ..., "block_hash": ..., ...}

    def verify_chain(self) -> dict:
        """모든 블록을 재계산하여 비교."""
        for i in range(len(self.vote_chain)):
            prev = self.vote_chain[i-1] if i > 0 else self.CHAIN_GENESIS
            expected = self._hash_block(prev, ...)
            if expected != self.vote_chain[i]:
                return {"valid": False, "tampered_index": i, ...}
        return {"valid": True, ...}

    def detect_drop_attack(self, voter_receipts) -> dict:
        """투표자 영수증과 비교하여 누락 탐지."""
        expected_len = max(r["chain_index"] for r in voter_receipts) + 1
        return {"dropped": len(self.vote_chain) < expected_len, ...}
```

## 시험 결과 (v2.1.0 E2E)

| 검증 항목 | 결과 |
|---|---|
| Chain valid (5 votes) | ✅ True |
| Double-vote rejected | ✅ True (nullifier collision) |
| Tamper detection | ✅ True (block 2 corruption caught at index 2) |
| Drop attack detection | ✅ True (2 dropped votes caught) |

## 참고 문헌

- ETH Research, "MACI v3 specification" (2025-11-12)
- [[CO-QF Plurality Framework]] — L4 거버넌스 매칭 알고리즘
- Buterin, "Quadratic Payments" (2018) — QV + collusion-resistance 기반 이론
