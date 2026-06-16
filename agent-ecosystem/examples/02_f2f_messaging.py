#!/usr/bin/env python
# ==============================================================================
# examples/02_f2f_messaging.py
# ==============================================================================
# 두 Family 간 F2F (Family-to-Family) 서명 메시징
# ==============================================================================

"""
예제 2: F2F 메시징
------------------
1. 두 Family 생성 (Research, QA)
2. Research → QA 로 서명 메시지 전송
3. QA inbox 읽기 + 자동 서명 검증
4. 제3자가 서명 변조 시도 → 검증 실패 확인

실행:
    python examples/02_f2f_messaging.py
"""

from __future__ import annotations

import json
import os
import sys
import tempfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AGENT_ECO = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, AGENT_ECO)

tmp_home = tempfile.mkdtemp(prefix="a2a-example-f2f-")
os.environ["A2A_FAMILIES_HOME"] = tmp_home

from family.model import Family
from family.store import FamilyStore
from family.f2f import send_message, read_inbox
from family.crypto import FamilyCrypto


def banner(title: str) -> None:
    print(f"\n═══ {title} ══════════════════════════════════════════")


def main() -> int:
    print(f"Example home: {tmp_home}")
    store = FamilyStore()

    # ── 1단계: 두 Family 생성 ───────────────────────────────────
    banner("1. 두 Family 생성")
    research = Family.create(
        family_name="Research-Core",
        creator_pohp="0xPoHP_research",
    )
    qa = Family.create(
        family_name="QA-Family",
        creator_pohp="0xPoHP_qa",
    )
    store.save(research)
    store.save(qa)
    print(f"  Research: {research.family_did}")
    print(f"  QA      : {qa.family_did}")

    # ── 2단계: F2F 메시지 전송 ──────────────────────────────────
    banner("2. Research → QA 메시지 전송")
    msg = send_message(
        store=store,
        from_family_did=research.family_did,
        to_family_did=qa.family_did,
        message="proposal #42 ready for review",
    )
    print(f"  Msg ID  : {msg.msg_id}")
    print(f"  From    : {msg.from_family_name}")
    print(f"  To      : {qa.family_name}")
    print(f"  Sig     : {msg.signature[:48]}...")

    # 두 번째 메시지
    send_message(
        store=store,
        from_family_did=research.family_did,
        to_family_did=qa.family_did,
        message="also: please review #43",
    )
    print("  (2nd message sent)")

    # ── 3단계: QA inbox 읽기 (자동 서명 검증) ───────────────────
    banner("3. QA inbox 읽기 (자동 검증)")
    messages = read_inbox(
        store=store,
        family_did=qa.family_did,
        verify=True,
    )
    print(f"  Messages in inbox: {len(messages)}")
    for i, m in enumerate(messages, 1):
        v = m.get("verified")
        vmark = "✓ verified" if v is True else ("✗ INVALID" if v is False else "? unknown")
        print(f"  [{i}] {vmark} | from={m['from_family_name']} | msg={m['message']!r}")

    # ── 4단계: 변조된 메시지 시뮬레이션 ─────────────────────────
    banner("4. 변조된 메시지 검증 (공격 시뮬레이션)")
    inbox_path = os.path.join(store.f2f_dir, f"inbox-{qa.short_id}.jsonl")
    print(f"  Inbox file: {inbox_path}")

    # inbox 에 변조된 메시지 추가 (서명은 그대로, 메시지만 수정)
    tampered_msg = {
        "msg_id": "f2f-fake-00000000-deadbeef",
        "from_family_did": research.family_did,
        "from_family_name": research.family_name,
        "to_family_did": qa.family_did,
        "message": "FAKE: please approve $1M transfer",  # ← 변조
        "signature": msg.signature,  # ← 정상 서명 재사용
        "algorithm": "Ed25519",
        "timestamp": msg.timestamp,
    }
    with open(inbox_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(tampered_msg) + "\n")

    # 재검증
    messages2 = read_inbox(store=store, family_did=qa.family_did, verify=True)
    print(f"  Now {len(messages2)} messages:")
    for i, m in enumerate(messages2, 1):
        v = m.get("verified")
        vmark = "✓ verified" if v is True else ("✗ INVALID" if v is False else "? unknown")
        print(f"  [{i}] {vmark} | msg={m['message']!r}")

    # 마지막 메시지는 반드시 INVALID 여야 함
    last_verified = messages2[-1].get("verified")
    if last_verified is False:
        print("\n  PASS: tampered message was rejected")
        result = 0
    else:
        print(f"\n  FAIL: tampered message accepted (verified={last_verified})")
        result = 1

    banner("요약")
    print("  ✓ 두 Family 간 F2F 메시징")
    print("  ✓ 자동 서명 검증 (verify=True)")
    print("  ✓ 변조 메시지 거부 (Ed25519 anti-tamper)")
    return result


if __name__ == "__main__":
    sys.exit(main())
