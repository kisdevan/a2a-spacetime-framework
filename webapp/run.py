"""
webapp/run.py
=============
Entry point for the A2A Spacetime Framework web demo.

Usage:
    python webapp/run.py                       # default port 8765
    python webapp/run.py --port 9000           # custom port
    python webapp/run.py --no-seed             # skip demo data seeding
    python webapp/run.py --reload              # dev mode (auto-reload)

Features:
- Auto-seeds demo data (alice + bob + 2 families + F2F) if state is empty
- Prints ready URLs
- Clean Ctrl-C handling
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

# Make agent-ecosystem importable
_ROOT = Path(__file__).resolve().parent.parent
_AGENT_ECO = _ROOT / "agent-ecosystem"
sys.path.insert(0, str(_AGENT_ECO))
sys.path.insert(0, str(_ROOT))


def seed_demo_data(home: str) -> dict:
    """Seed alice + bob + 2 families + cross-grants + F2F message."""
    from family.runtime_bridge import FamilyRuntimeBridge
    from family.auth import UserStore

    os.makedirs(home, exist_ok=True)
    bridge = FamilyRuntimeBridge(base_dir=home)

    # Check if already seeded
    users = bridge.user_store.list_users()
    if len(users) >= 2:
        return {"skipped": True, "reason": f"Already {len(users)} users"}

    # 1. Register users
    bridge.register("alice", "password123")
    bridge.register("bob", "password456")

    # 2. Login alice, create Research-Core
    alice_sess = bridge.login("alice", "password123")
    research = bridge.create_family(
        alice_sess, "Research-Core", "0xPoHP_alice_001",
        sentinel_name="Sentinel-Alpha",
        description="핵심 연구 패밀리 — 코딩/검증/윤리",
    )
    # Trinity: 1 Sentinel (auto), add 2 artisans + 1 mentor
    bridge.spawn_member(alice_sess, research.short_id, "Coder-Aria", "artisan", ["python", "review"])
    bridge.spawn_member(alice_sess, research.short_id, "Coder-Bjorn", "artisan", ["python", "test"])
    bridge.spawn_member(alice_sess, research.short_id, "Mentor-Claire", "mentor", ["ethics", "education"])

    # 3. Login bob, create QA-Family
    bob_sess = bridge.login("bob", "password456")
    qa = bridge.create_family(
        bob_sess, "QA-Family", "0xPoHP_bob_002",
        sentinel_name="Sentinel-QA",
        description="QA 및 검증 패밀리",
    )
    bridge.spawn_member(bob_sess, qa.short_id, "Tester-Dan", "artisan", ["test", "ci"])
    bridge.spawn_member(bob_sess, qa.short_id, "Mentor-Eve", "mentor", ["education"])

    # 4. Alice grants bob signer on Research-Core (so bob can send to QA)
    bridge.user_store.grant_role(
        admin_username="alice",
        target_username="bob",
        family_did=research.family_did,
        role="signer",
    )

    # 5. Bob sends F2F from Research-Core → QA-Family
    bob_sess2 = bridge.login("bob", "password456")
    bridge.send_f2f(
        bob_sess2, research.short_id, qa.short_id,
        "Research-Core v1 안정성 리포트 첨부. QA 검토 요청.",
    )

    return {
        "users": ["alice", "bob"],
        "families": [research.family_name, qa.family_name],
        "cross_grants": [{"from": "alice", "to": "bob", "role": "signer", "family": "Research-Core"}],
        "messages": 1,
    }


def main():
    parser = argparse.ArgumentParser(description="A2A Spacetime Web Demo")
    parser.add_argument("--port", type=int, default=8765, help="HTTP port (default 8765)")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default 127.0.0.1)")
    parser.add_argument("--reload", action="store_true", help="Dev auto-reload")
    parser.add_argument("--no-seed", action="store_true", help="Skip demo data seeding")
    parser.add_argument("--reset", action="store_true", help="Reset state dir before start")
    args = parser.parse_args()

    # Set state dir
    home = str(Path(__file__).resolve().parent / ".a2a-families")
    if args.reset and Path(home).exists():
        import shutil
        shutil.rmtree(home)
        print(f"[reset] cleared {home}")
    os.environ["A2A_FAMILIES_HOME"] = home

    # Seed
    if not args.no_seed:
        print("[seed] Checking demo data…")
        try:
            result = seed_demo_data(home)
            if result.get("skipped"):
                print(f"[seed] {result['reason']} — skipping")
            else:
                print(f"[seed] ✓ users: {result['users']}")
                print(f"[seed] ✓ families: {result['families']}")
                print(f"[seed] ✓ cross-grants: {len(result['cross_grants'])}")
                print(f"[seed] ✓ F2F messages: {result['messages']}")
        except Exception as e:
            print(f"[seed] ⚠ failed: {e}")

    # Import after env is set
    import uvicorn
    # Import app object directly (avoids subprocess re-import issues)
    from webapp.server import app as app_obj
    print(f"\n[boot] A2A Spacetime Framework Web Demo")
    print(f"[boot] state dir: {home}")
    print(f"[boot] host       : {args.host}")
    print(f"[boot] port       : {args.port}")
    print(f"\n  ▶ http://{args.host}:{args.port}\n")
    print("  데모 계정:")
    print("    alice / password123  (Research-Core admin)")
    print("    bob   / password456  (QA-Family admin, Research-Core signer)")
    print()

    uvicorn.run(
        app_obj,
        host=args.host,
        port=args.port,
        reload=False,  # reload requires string import; we use object directly
        log_level="info",
    )


if __name__ == "__main__":
    main()
