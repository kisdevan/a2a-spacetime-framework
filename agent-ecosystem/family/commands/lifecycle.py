"""
commands/lifecycle.py — create, archive, revive, delete
"""

from __future__ import annotations

from ..model import Family
from ..store import FamilyStore


def cmd_create(args, store: FamilyStore) -> int:
    fam = Family.create(
        family_name=args.name,
        creator_pohp=args.creator_pohp,
        sentinel_name=args.sentinel_name,
        description=args.description or "",
    )
    store.save(fam, generate_key_if_missing=True)

    # Auto-grant admin to current session user (if any)
    auto_admin_user = None
    try:
        from ..auth import UserStore, AuditLog, get_current_token
        token = get_current_token(store.base_dir)
        if token is not None:
            user_store = UserStore(store.base_dir)
            session = user_store.get_session(token)
            if session is not None:
                user_store.assign_role_internal(
                    session.username, fam.family_did, "admin"
                )
                auto_admin_user = session.username
                # Audit
                audit = AuditLog(store.base_dir)
                audit.log(session, "family_create_admin", fam.family_did, {
                    "family_name": fam.family_name,
                })
    except Exception:
        # Auth is optional — family creation without login still works
        pass

    print("✓ Family created")
    print(f"  DID         : {fam.family_did}")
    print(f"  Short ID    : {fam.short_id}")
    print(f"  Name        : {fam.family_name}")
    print(f"  Generation  : v{fam.generation}")
    print(f"  Sentinel    : {fam.sentinel_did}")
    if args.description:
        print(f"  Description : {fam.description}")
    if auto_admin_user:
        print(f"  Admin       : {auto_admin_user} (auto-granted)")
    print()
    print("Next steps:")
    print(f"  python -m family add-member {fam.short_id} --name <name> --role artisan|mentor --capabilities <csv>")
    print(f"  python -m family sign {fam.short_id} --message <text>")
    return 0


def cmd_archive(args, store: FamilyStore) -> int:
    fam = store.load_by_query(args.family)
    if fam.archived:
        print(f"Family {fam.short_id} is already archived.")
        return 1
    fam.archive()
    store.save(fam, generate_key_if_missing=False)
    print(f"✓ Archived: {fam.family_name} ({fam.short_id})")
    print("  Use `family revive` to restore.")
    return 0


def cmd_revive(args, store: FamilyStore) -> int:
    fam = store.load_by_query(args.family)
    if not fam.archived:
        print(f"Family {fam.short_id} is already active.")
        return 1
    fam.revive()
    store.save(fam, generate_key_if_missing=False)
    print(f"✓ Revived: {fam.family_name} ({fam.short_id})")
    return 0


def cmd_delete(args, store: FamilyStore) -> int:
    short = store.resolve_short_id(args.family)
    if short is None:
        print(f"✗ No family matches: {args.family}")
        return 1

    if not args.confirm:
        # Try to show name for confirmation
        try:
            fam = store.load(short)
            name = fam.family_name
        except FileNotFoundError:
            name = "(unknown)"
        print(f"This will permanently delete family '{name}' ({short}) and its keys.")
        print("Re-run with --confirm to proceed.")
        return 1

    store.delete(short, purge_keys=not args.keep_keys)
    print(f"✓ Deleted: {short}")
    if args.keep_keys:
        print("  (keys preserved)")
    return 0
