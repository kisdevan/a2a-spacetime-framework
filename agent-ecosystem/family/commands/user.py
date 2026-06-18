"""
commands/user.py — register, login, logout, whoami, grant, sessions, audit

사용자 계정 관리 + 세션 + 권한 부여 CLI.
"""

from __future__ import annotations

import getpass
import json
import os
import sys
import time
from typing import Optional

from ..auth import (
    AuditLog, UserStore, AuthError, InvalidCredentials, SessionExpired,
    InvalidUsername, WeakPassword, UserExists, InsufficientRole,
    VALID_ROLES, get_current_token, set_current_token, clear_current_token,
)
from ..store import FamilyStore


# ── helpers ────────────────────────────────────────────────────────────

def _user_store(store: FamilyStore) -> UserStore:
    return UserStore(store.base_dir)


def _audit(store: FamilyStore) -> AuditLog:
    return AuditLog(store.base_dir)


def _prompt_password(confirm: bool = True) -> str:
    pw = getpass.getpass("Password: ")
    if confirm:
        pw2 = getpass.getpass("Confirm:   ")
        if pw != pw2:
            print("✗ Passwords do not match", file=sys.stderr)
            sys.exit(1)
    return pw


def _resolve_token(args, store: FamilyStore) -> Optional[str]:
    """명시적 --token 또는 현재 세션에서 토큰 조회."""
    explicit = getattr(args, "token", None)
    if explicit:
        return explicit
    return get_current_token(store.base_dir)


def _require_session(args, store: FamilyStore):
    """세션 필수. 없으면 로그인 안내 후 종료."""
    user_store = _user_store(store)
    token = _resolve_token(args, store)
    if token is None:
        print("✗ Not logged in. Run: python -m family user login --username <name>")
        sys.exit(1)
    try:
        session = user_store.require_session(token)
    except SessionExpired as e:
        print(f"✗ {e}")
        sys.exit(1)
    return session, user_store


# ── commands ───────────────────────────────────────────────────────────

def cmd_register(args, store: FamilyStore) -> int:
    user_store = _user_store(store)
    password = args.password or _prompt_password(confirm=True)
    try:
        account = user_store.register(args.username, password)
    except InvalidUsername as e:
        print(f"✗ {e}")
        return 1
    except WeakPassword as e:
        print(f"✗ {e}")
        return 1
    except UserExists as e:
        print(f"✗ {e}")
        return 1

    print("✓ User registered")
    print(f"  Username   : {account.username}")
    print(f"  Created at : {time.strftime('%Y-%m-%d %H:%M', time.localtime(account.created_ts))}")
    print(f"\n  Next: login with `family user login --username {account.username}`")
    return 0


def cmd_login(args, store: FamilyStore) -> int:
    user_store = _user_store(store)
    password = args.password or getpass.getpass("Password: ")
    try:
        session = user_store.login(args.username, password)
    except InvalidCredentials:
        print("✗ Invalid username or password")
        return 1

    set_current_token(store.base_dir, session.token)

    print("✓ Login successful")
    print(f"  User    : {session.username}")
    print(f"  Token   : {session.token[:24]}...({len(session.token)} hex chars)")
    print(f"  Expires : {time.strftime('%Y-%m-%d %H:%M', time.localtime(session.expires_ts))}")
    print(f"  Families: {len(session.family_dids)} accessible")
    print(f"\n  Session token saved. Use --token {session.token[:16]}... on privileged commands.")
    return 0


def cmd_logout(args, store: FamilyStore) -> int:
    user_store = _user_store(store)
    token = _resolve_token(args, store)
    if token is None:
        print("(no active session)")
        clear_current_token(store.base_dir)
        return 0
    ok = user_store.logout(token)
    clear_current_token(store.base_dir)
    if ok:
        print("✓ Logged out (session revoked)")
    else:
        print("(session was not active)")
    return 0


def cmd_whoami(args, store: FamilyStore) -> int:
    user_store = _user_store(store)
    token = _resolve_token(args, store)
    if token is None:
        print("(not logged in)")
        return 1
    session = user_store.get_session(token)
    if session is None:
        print("(session expired or invalid)")
        clear_current_token(store.base_dir)
        return 1

    account = user_store.get_user(session.username)
    print(f"User    : {session.username}")
    print(f"Expires : {time.strftime('%Y-%m-%d %H:%M', time.localtime(session.expires_ts))}")
    remaining = session.expires_ts - time.time()
    print(f"         ({int(remaining)}s remaining)")
    if account:
        print(f"Family roles ({len(account.family_roles)}):")
        if not account.family_roles:
            print("  (no family affiliations)")
        for did, role in account.family_roles.items():
            print(f"  [{role:8s}] {did}")
    return 0


def cmd_sessions(args, store: FamilyStore) -> int:
    """List active sessions on this machine."""
    user_store = _user_store(store)
    sessions_dir = os.path.join(store.base_dir, "users", "sessions")
    if not os.path.exists(sessions_dir):
        print("(no sessions)")
        return 0

    current = get_current_token(store.base_dir)
    files = [f for f in os.listdir(sessions_dir) if f.endswith(".json")]
    if not files:
        print("(no sessions)")
        return 0

    print(f"Active sessions ({len(files)}):")
    now = time.time()
    for fname in sorted(files):
        path = os.path.join(sessions_dir, fname)
        try:
            with open(path, "r", encoding="utf-8") as f:
                d = json.load(f)
            token = d["token"]
            is_current = " ← current" if token == current else ""
            expires = d["expires_ts"]
            mark = "EXPIRED" if expires < now else f"{int(expires - now)}s left"
            print(f"  {d['username']:16s} {token[:16]}... {mark}{is_current}")
        except (json.JSONDecodeError, KeyError, OSError):
            print(f"  (corrupt: {fname})")

    # Also offer cleanup
    removed = user_store.cleanup_expired_sessions()
    if removed:
        print(f"\n(Cleaned up {removed} expired session file(s))")
    return 0


def cmd_grant(args, store: FamilyStore) -> int:
    """Grant a role to another user (requires admin)."""
    session, user_store = _require_session(args, store)

    # Resolve family
    fam = store.load_by_query(args.family)

    # Role validation
    role = args.role
    if role not in VALID_ROLES:
        print(f"✗ Invalid role: {role}. Must be one of {VALID_ROLES}")
        return 1

    try:
        target = user_store.grant_role(
            admin_username=session.username,
            target_username=args.username,
            family_did=fam.family_did,
            role=role,
        )
    except InsufficientRole as e:
        print(f"✗ {e}")
        return 1
    except AuthError as e:
        print(f"✗ {e}")
        return 1

    audit = _audit(store)
    audit.log(session, "grant_role", fam.family_did, {
        "target_user": args.username,
        "role": role,
    })

    print("✓ Role granted")
    print(f"  Family  : {fam.family_name} ({fam.short_id})")
    print(f"  User    : {target.username}")
    print(f"  Role    : {role}")
    return 0


def cmd_audit(args, store: FamilyStore) -> int:
    """Show audit log."""
    audit = _audit(store)
    limit = args.limit or 50
    entries = audit.entries(limit=limit)

    if not entries:
        print("(audit log empty)")
        return 0

    print(f"Audit log (last {len(entries)} entries):")
    print("-" * 78)
    for e in entries:
        ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(e["ts"]))
        user = e.get("username", "?")
        action = e.get("action", "?")
        did = e.get("family_did", "")
        did_short = did.split(":")[-1][:12] if did else "-"
        details = e.get("details", {})
        detail_str = ""
        if details:
            keys = list(details.keys())[:3]
            detail_str = " " + " ".join(f"{k}={details[k]}" for k in keys)
        print(f"  {ts}  {user:12s}  {action:18s}  {did_short}{detail_str}")
    return 0


def cmd_users(args, store: FamilyStore) -> int:
    """List all registered users (admin-only operation, but listed for transparency)."""
    user_store = _user_store(store)
    users = user_store.list_users()
    if not users:
        print("(no users registered)")
        return 0

    print(f"Registered users ({len(users)}):")
    print(f"  {'USERNAME':20s} {'CREATED':18s} {'FAMILIES':10s}")
    print(f"  {'-'*20} {'-'*18} {'-'*10}")
    for u in users:
        created = time.strftime("%Y-%m-%d %H:%M", time.localtime(u.created_ts))
        print(f"  {u.username:20s} {created:18s} {len(u.family_roles):10d}")
    return 0
