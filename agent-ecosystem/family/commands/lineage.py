"""
commands/lineage.py — upgrade, lineage
"""

from __future__ import annotations

import time

from ..store import FamilyStore


def cmd_upgrade(args, store: FamilyStore) -> int:
    parent = store.load_by_query(args.family)

    if parent.archived and not args.force:
        print("✗ Family is already archived (probably already upgraded).")
        print("  Use --force to upgrade an archived family.")
        return 1

    # Resolve new sentinel if specified
    new_sentinel_did = None
    if args.new_sentinel:
        target = None
        for m in parent.members:
            if args.new_sentinel in (m.agent_did, m.name):
                target = m
                break
        if target is None:
            for m in parent.members:
                if m.name.lower() == args.new_sentinel.lower():
                    target = m
                    break
        if target is None:
            print(f"✗ No member matching: {args.new_sentinel}")
            return 1
        new_sentinel_did = target.agent_did

    child = parent.upgrade_generation(
        new_name=args.new_name,
        new_sentinel_did=new_sentinel_did,
    )

    # Parent and child share the same family_did (계보 연속성 by design).
    # Saving child supersedes parent in fam-{short}.json; the parent's
    # archived state is captured in child.lineage[-1].end_ts.
    store.save(child, generate_key_if_missing=False)

    print("✓ Generational upgrade complete")
    print("  Parent (archived):")
    print(f"    Name       : {parent.family_name}")
    print(f"    Generation : v{parent.generation}")
    print()
    print("  Child (active):")
    print(f"    Name       : {child.family_name}")
    print(f"    Generation : v{child.generation}")
    print(f"    DID        : {child.family_did} (same as parent — generation is the version)")
    print(f"    Reputation : {child.family_reputation:.3f} (100% inherited)")
    print(f"    Sentinel   : {child.sentinel_did}")
    return 0


def cmd_lineage(args, store: FamilyStore) -> int:
    fam = store.load_by_query(args.family)

    print(f"Lineage of {fam.family_name} ({fam.short_id})")
    print(f"  Current generation: v{fam.generation}")
    print(f"  Parent family DID : {fam.parent_family_did or '(root — no parent)'}")
    print()
    print("Generations:")
    for e in fam.lineage:
        end = time.strftime("%Y-%m-%d %H:%M", time.localtime(e.end_ts)) if e.end_ts else "(current)"
        start = time.strftime("%Y-%m-%d %H:%M", time.localtime(e.start_ts))
        marker = " →" if e.generation == fam.generation else "  "
        print(f"{marker} gen {e.generation}  {start}  →  {end}")
        print(f"            sentinel: {e.sentinel_did}")
    return 0
