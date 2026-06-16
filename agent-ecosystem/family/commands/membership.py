"""
commands/membership.py — add-member, remove-member, set-sentinel
"""

from __future__ import annotations

from ..store import FamilyStore


def _parse_capabilities(s: str) -> list[str]:
    if not s:
        return []
    return [c.strip() for c in s.split(",") if c.strip()]


def cmd_add_member(args, store: FamilyStore) -> int:
    fam = store.load_by_query(args.family)
    try:
        member = fam.add_member(
            name=args.name,
            role=args.role,
            capabilities=_parse_capabilities(args.capabilities),
        )
    except ValueError as e:
        print(f"✗ {e}")
        return 1

    store.save(fam, generate_key_if_missing=False)
    print("✓ Member added")
    print(f"  Family     : {fam.family_name} ({fam.short_id})")
    print(f"  Name       : {member.name}")
    print(f"  Role       : {member.role}")
    print(f"  Agent DID  : {member.agent_did}")
    print(f"  Capabilities: {', '.join(member.capabilities) or '(none)'}")
    return 0


def cmd_remove_member(args, store: FamilyStore) -> int:
    fam = store.load_by_query(args.family)
    # Allow member query by name or DID
    member = None
    for m in fam.members:
        if args.member in (m.agent_did, m.name):
            member = m
            break
    if member is None:
        # Try case-insensitive name match
        for m in fam.members:
            if m.name.lower() == args.member.lower():
                member = m
                break
    if member is None:
        print(f"✗ No member matching: {args.member}")
        return 1

    try:
        ok = fam.remove_member(member.agent_did)
    except ValueError as e:
        print(f"✗ {e}")
        return 1

    if not ok:
        print(f"✗ Could not remove member: {args.member}")
        return 1

    store.save(fam, generate_key_if_missing=False)
    print(f"✓ Removed: {member.name} ({member.role}) from {fam.family_name}")
    return 0


def cmd_set_sentinel(args, store: FamilyStore) -> int:
    fam = store.load_by_query(args.family)
    # Resolve member by DID or name
    target = None
    for m in fam.members:
        if args.member in (m.agent_did, m.name):
            target = m
            break
    if target is None:
        for m in fam.members:
            if m.name.lower() == args.member.lower():
                target = m
                break
    if target is None:
        print(f"✗ No member matching: {args.member}")
        return 1

    try:
        new_sentinel = fam.set_sentinel(target.agent_did)
    except ValueError as e:
        print(f"✗ {e}")
        return 1

    store.save(fam, generate_key_if_missing=False)
    print("✓ Sentinel rotated")
    print(f"  New sentinel : {new_sentinel.name} ({new_sentinel.agent_did})")
    print("  Old sentinel demoted to artisan.")
    print()
    print("Note: Family signing key is unchanged. The Sentinel role now points to a")
    print("different member, but they will use the same Family key.")
    return 0
