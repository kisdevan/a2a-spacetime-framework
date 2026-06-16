"""
commands/discovery.py — list, show, members, stats
"""

from __future__ import annotations

import json
import time
from typing import Optional

from ..store import FamilyStore


def _fmt_ts(ts: Optional[int]) -> str:
    if not ts:
        return "-"
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts))


def cmd_list(args, store: FamilyStore) -> int:
    entries = store.list_families(include_archived=args.include_archived)

    if args.format == "json":
        print(json.dumps(entries, indent=2, ensure_ascii=False))
        return 0

    if not entries:
        print("No families yet. Create one with:")
        print("  python -m family create --name <name> --creator-pohp <token>")
        return 0

    # Table
    cols = [
        ("SHORT_ID", 18),
        ("NAME", 24),
        ("GEN", 4),
        ("MEMBERS", 8),
        ("STATUS", 9),
        ("UPDATED", 18),
    ]
    header = " ".join(c[0].ljust(c[1]) for c in cols)
    print(header)
    print(" ".join("-" * c[1] for c in cols))
    for e in entries:
        status = "archived" if e.get("archived") else "active"
        row = [
            e.get("short_id", "").ljust(cols[0][1])[:cols[0][1]],
            e.get("name", "").ljust(cols[1][1])[:cols[1][1]],
            str(e.get("generation", 1)).ljust(cols[2][1]),
            str(e.get("member_count", 0)).ljust(cols[4][1]),
            status.ljust(cols[4][1]),
            _fmt_ts(e.get("updated_ts")).ljust(cols[5][1]),
        ]
        print(" ".join(row))
    return 0


def cmd_show(args, store: FamilyStore) -> int:
    fam = store.load_by_query(args.family)
    data = fam.to_dict()
    if args.format == "json":
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0

    print("═══ Family ═══════════════════════════════════════════════════")
    print(f"  DID         : {fam.family_did}")
    print(f"  Name        : {fam.family_name}")
    print(f"  Generation  : v{fam.generation}")
    print(f"  Reputation  : {fam.family_reputation:.3f}")
    print(f"  Description : {fam.description or '-'}")
    print(f"  Creator PoHP: {fam.creator_pohp[:24]}{'...' if len(fam.creator_pohp) > 24 else ''}")
    print(f"  Genesis     : {_fmt_ts(fam.genesis_timestamp)}")
    print(f"  Parent      : {fam.parent_family_did or '(root)'}")
    print(f"  Sentinel    : {fam.sentinel_did}")
    print(f"  Status      : {'ARCHIVED' if fam.archived else 'ACTIVE'}")
    if fam.archived_ts:
        print(f"  Archived at : {_fmt_ts(fam.archived_ts)}")

    counts = fam.member_count()
    print()
    print(f"  Members ({counts['total']}):")
    print(f"    Sentinel : {counts['sentinel']}")
    print(f"    Artisan  : {counts['artisan']}")
    print(f"    Mentor   : {counts['mentor']}")

    print()
    print("  Lineage:")
    for e in fam.lineage:
        end = _fmt_ts(e.end_ts) if e.end_ts else "(current)"
        print(f"    gen {e.generation}  sentinel={e.sentinel_did[:40]}...")
        print(f"            {_fmt_ts(e.start_ts)} → {end}")
    return 0


def cmd_members(args, store: FamilyStore) -> int:
    fam = store.load_by_query(args.family)

    if args.format == "json":
        print(json.dumps([m.to_dict() for m in fam.members], indent=2, ensure_ascii=False))
        return 0

    if not fam.members:
        print("(no members)")
        return 0

    cols = [
        ("NAME", 22),
        ("ROLE", 9),
        ("AGENT_DID", 50),
        ("CAPABILITIES", 30),
        ("JOINED", 18),
    ]
    print(" ".join(c[0].ljust(c[1]) for c in cols))
    print(" ".join("-" * c[1] for c in cols))
    for m in fam.members:
        caps = ",".join(m.capabilities)
        row = [
            m.name.ljust(cols[0][1])[:cols[0][1]],
            m.role.ljust(cols[1][1]),
            m.agent_did.ljust(cols[2][1])[:cols[2][1]],
            caps.ljust(cols[3][1])[:cols[3][1]],
            _fmt_ts(m.joined_ts).ljust(cols[4][1]),
        ]
        print(" ".join(row))
    return 0


def cmd_stats(args, store: FamilyStore) -> int:
    if args.family:
        # Per-family stats
        fam = store.load_by_query(args.family)
        if args.format == "json":
            data = {
                "family_did": fam.family_did,
                "name": fam.family_name,
                "generation": fam.generation,
                "reputation": fam.family_reputation,
                "members": fam.member_count(),
                "lineage_depth": len(fam.lineage),
            }
            print(json.dumps(data, indent=2, ensure_ascii=False))
            return 0
        print(f"Family: {fam.family_name} ({fam.short_id})")
        print(f"  Generation     : v{fam.generation}")
        print(f"  Reputation     : {fam.family_reputation:.3f}")
        print(f"  Members        : {fam.member_count()}")
        print(f"  Lineage depth  : {len(fam.lineage)} generations")
        return 0

    # Global stats
    s = store.stats()
    if args.format == "json":
        print(json.dumps(s, indent=2, ensure_ascii=False))
        return 0
    print("═══ Family Store Stats ═══════════════════════════════════════")
    print(f"  Base dir       : {s['base_dir']}")
    print(f"  Keys dir       : {s['keys_dir']}")
    print(f"  Total families : {s['total']}")
    print(f"  Active         : {s['active']}")
    print(f"  Archived       : {s['archived']}")
    print(f"  Total members  : {s['total_members']}")
    return 0
