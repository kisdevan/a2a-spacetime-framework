"""
Example 05 — Family Runtime Bridge with Login Auth (v2.1.3)
============================================================

FamilyRuntimeBridge를 사용한 end-to-end 시나리오:
1. 사용자 등록 + 로그인 (scrypt 해시, 1시간 세션)
2. Family 생성 (생성자 자동 admin)
3. 멤버 spawn (signer+ 권한 필요)
4. Family 서명 (signer+ 권한 필요)
5. F2F 메시징 (signer+ 권한 필요)
6. 세대교체 (admin 전용)
7. 미인가 접근 차단 검증
8. 감사 로그 출력

Run:
    cd agent-ecosystem
    python examples/05_runtime_bridge.py
"""

from __future__ import annotations

import os
import sys
import tempfile
import time

# Allow running from agent-ecosystem/ directory
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from family.runtime_bridge import FamilyRuntimeBridge
from family.auth import InsufficientRole


def banner(title: str) -> None:
    print()
    print("=" * 70)
    print(f"  {title}")
    print("=" * 70)


def main() -> int:
    # Use a temp dir so this example is side-effect-free
    tmp_dir = tempfile.mkdtemp(prefix="a2a-bridge-demo-")
    os.environ['A2A_FAMILIES_HOME'] = tmp_dir

    bridge = FamilyRuntimeBridge(base_dir=tmp_dir)

    # ── 1. Register + Login ───────────────────────────────────────
    banner("1. REGISTER + LOGIN")
    bridge.register('alice', 'password123')
    sess = bridge.login('alice', 'password123')
    print("  User      : alice")
    print(f"  Session   : {sess.token[:24]}...")
    print(f"  Expires   : {time.strftime('%H:%M:%S', time.localtime(sess.expires_ts))}")
    print(f"  TTL       : {sess.expires_ts - sess.created_ts}s (1 hour)")

    # ── 2. Create Family (auto-admin) ────────────────────────────
    banner("2. CREATE FAMILY (alice becomes admin)")
    fam = bridge.create_family(
        session=sess,
        name="Research-Core",
        creator_pohp="0xPoHPaliceSignature",
        sentinel_name="Sentinel-Prime",
        description="Primary research family",
    )
    print(f"  Family    : {fam.family_name}")
    print(f"  DID       : {fam.family_did}")
    print(f"  Short ID  : {fam.short_id}")
    print(f"  Sentinel  : {fam.sentinel_did}")
    acct = bridge.user_store.get_user('alice')
    print(f"  Alice role: {acct.family_roles[fam.family_did]}")

    # ── 3. Spawn member (Trinity structure) ──────────────────────
    banner("3. SPAWN ARTISAL + MENTOR (Trinity)")
    coder = bridge.spawn_member(
        session=sess,
        family=fam.short_id,
        name="Coder-1",
        role="artisan",
        capabilities=["python", "review", "test"],
    )
    print(f"  Spawned   : {coder}")
    print(f"  DID       : {coder.did}")

    mentor = bridge.spawn_member(
        session=sess,
        family=fam.short_id,
        name="Ethics-Mentor",
        role="mentor",
        capabilities=["ethics", "policy"],
    )
    print(f"  Spawned   : {mentor}")
    print(f"  DID       : {mentor.did}")

    # Show all agents
    print()
    print(f"  Bridge agents ({len(bridge.list_agents())}):")
    for a in bridge.list_agents():
        print(f"    {a.name:18s} ({a.role:8s}) caps={a.capabilities}")

    # ── 4. Sign as Family ─────────────────────────────────────────
    banner("4. SIGN AS FAMILY")
    msg = "Proposal #42: Adopt v2 protocol upgrade"
    bundle = bridge.sign_as_family(sess, fam.short_id, msg)
    print(f"  Message   : {msg}")
    print(f"  Signature : {bundle['signature'][:40]}...")
    print(f"  Timestamp : {bundle['timestamp']}")

    # Verify
    ok = bridge.verify_signature(fam.short_id, msg, bundle['signature'])
    print(f"  Verify    : {ok}")
    bad = bridge.verify_signature(fam.short_id, "tampered", bundle['signature'])
    print(f"  Tamper chk: {bad} (expected False)")

    # ── 5. F2F messaging ──────────────────────────────────────────
    banner("5. F2F MESSAGING")
    fam2 = bridge.create_family(sess, "QA-Family", "0xPoHPalice2")
    print(f"  Created 2nd family: {fam2.family_name} ({fam2.short_id})")

    env = bridge.send_f2f(sess, fam.short_id, fam2.short_id, "Please review proposal #42")
    print(f"  Sent      : {env.msg_id}")
    print(f"  From      : {env.from_family_name}")
    print(f"  To        : {fam2.family_name}")

    inbox = bridge.f2f_inbox(fam2.short_id)
    print(f"  Inbox     : {len(inbox)} message(s)")
    for m in inbox:
        print(f"    [{m.get('verified')}] {m.get('from_family_name')}: {m.get('message')}")

    # ── 6. Generational Upgrade ──────────────────────────────────
    banner("6. GENERATIONAL UPGRADE (admin only)")
    print(f"  Before    : gen={fam.generation}, name={fam.family_name}")
    child = bridge.upgrade_family(sess, fam.short_id, new_name="Research-Core v2")
    print(f"  After     : gen={child.generation}, name={child.family_name}")
    print(f"  Parent DID: {child.parent_family_did}")
    print(f"  Reputation: {child.family_reputation} (100% inherited)")

    # ── 7. Unauthorized access ────────────────────────────────────
    banner("7. UNAUTHORIZED ACCESS BLOCKED")
    bridge.register('eve', 'password999')
    eve_sess = bridge.login('eve', 'password999')
    print("  Eve logged in, has no roles")

    try:
        bridge.sign_as_family(eve_sess, fam.short_id, "malicious")
        print("  FAIL: eve was allowed to sign")
        return 1
    except InsufficientRole as e:
        print(f"  BLOCKED: {e}")

    try:
        bridge.spawn_member(eve_sess, fam.short_id, "Intruder", "artisan")
        print("  FAIL: eve was allowed to spawn")
        return 1
    except InsufficientRole as e:
        print(f"  BLOCKED: {e}")

    # ── 8. Audit log ──────────────────────────────────────────────
    banner("8. AUDIT LOG")
    entries = bridge.audit_entries(limit=50)
    print(f"  Total entries: {len(entries)}")
    print()
    print(f"  {'TIMESTAMP':22s} {'USER':12s} {'ACTION':22s} {'FAMILY':12s}")
    print(f"  {'-'*22} {'-'*12} {'-'*22} {'-'*12}")
    for e in entries:
        ts = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(e['ts']))
        user = (e.get('username') or '-')[:12]
        action = (e.get('action') or '-')[:22]
        fam_did = e.get('family_did')
        if isinstance(fam_did, str) and fam_did.startswith('did:a2a:family:'):
            fam_short = fam_did.split(':')[-1][:12]
        else:
            fam_short = '-'
        print(f"  {ts:22s} {user:12s} {action:22s} {fam_short:12s}")

    # ── Done ──────────────────────────────────────────────────────
    banner("DEMO COMPLETE")
    print(f"  State dir : {tmp_dir}")
    print("  (inspect files there to see users/, sessions/, audit.jsonl)")
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
