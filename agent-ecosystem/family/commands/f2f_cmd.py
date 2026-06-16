"""
commands/f2f_cmd.py — f2f send, f2f inbox, f2f clear
"""

from __future__ import annotations

import json

from ..f2f import send_message, read_inbox, clear_inbox
from ..store import FamilyStore


def cmd_f2f_send(args, store: FamilyStore) -> int:
    try:
        msg = send_message(
            store=store,
            from_family_did=args.from_family,
            to_family_did=args.to_family,
            message=args.message,
        )
    except FileNotFoundError as e:
        print(f"✗ {e}")
        return 1

    print("✓ Signed and sent")
    print(f"  From    : {msg.from_family_name} ({msg.from_family_did})")
    # recipient name lookup
    try:
        to_fam = store.load_by_query(args.to_family)
        to_name = to_fam.family_name
    except FileNotFoundError:
        to_name = "?"
    print(f"  To      : {to_name} ({msg.to_family_did})")
    print(f"  Msg ID  : {msg.msg_id}")
    print(f"  Message : {msg.message!r}")
    print(f"  Sig     : {msg.signature[:48]}...")
    return 0


def cmd_f2f_inbox(args, store: FamilyStore) -> int:
    try:
        messages = read_inbox(
            store=store,
            family_did=args.family,
            verify=not args.no_verify,
            clear=args.clear,
        )
    except FileNotFoundError as e:
        print(f"✗ {e}")
        return 1

    if args.format == "json":
        print(json.dumps(messages, indent=2, ensure_ascii=False))
        return 0

    if not messages:
        print("(inbox empty)")
        return 0

    print(f"Inbox for {args.family} ({len(messages)} message{'s' if len(messages) != 1 else ''}):")
    print()
    for i, m in enumerate(messages, 1):
        verified = m.get("verified")
        if verified is True:
            v_marker = "✓ verified"
        elif verified is False:
            v_marker = "✗ INVALID"
        else:
            v_marker = "? unknown sender"
        print(f"[{i}] {v_marker}")
        print(f"    From    : {m.get('from_family_name', '?')} ({m.get('from_family_did', '?')})")
        print(f"    Msg ID  : {m.get('msg_id', '?')}")
        print(f"    Message : {m.get('message', '')!r}")
        print(f"    Sig     : {m.get('signature', '')[:48]}...")
        print()
    if args.clear:
        print("(inbox cleared)")
    return 0


def cmd_f2f_clear(args, store: FamilyStore) -> int:
    try:
        n = clear_inbox(store=store, family_did=args.family)
    except FileNotFoundError as e:
        print(f"✗ {e}")
        return 1
    print(f"✓ Cleared {n} message(s) from inbox.")
    return 0
