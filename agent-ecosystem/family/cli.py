"""
family/cli.py
=============

argparse-based CLI dispatcher.

Usage:
    python -m family <command> [subcommand] [flags]
"""

from __future__ import annotations

import argparse
import sys
from typing import Callable

from .store import FamilyStore, default_base_dir
from . import __version__
from .auth import VALID_ROLES

# Command handlers
from .commands import (
    discovery,
    lifecycle,
    membership,
    crypto_cmd,
    lineage,
    f2f_cmd,
    io_cmd,
    user,
)


Handler = Callable[[argparse.Namespace, FamilyStore], int]


def _add_family_arg(p: argparse.ArgumentParser, help_text: str = "Family (DID, short ID, or name)") -> None:
    p.add_argument("family", help=help_text)


def _add_format_arg(p: argparse.ArgumentParser) -> None:
    p.add_argument("--format", choices=["table", "json"], default="table",
                   help="Output format (default: table)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="family",
        description=(
            "L0 Agent Family management CLI.\n"
            "Create, inspect, and orchestrate agent Families."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"family {__version__}")
    parser.add_argument("--home", default=None,
                        help=f"Override families directory (default: {default_base_dir()})")
    parser.add_argument("--token", default=None,
                        help="Auth session token (or use current session from `user login`)")

    sub = parser.add_subparsers(dest="command", required=True, metavar="<command>")

    # ── Discovery ──────────────────────────────────────────────────
    p_list = sub.add_parser("list", help="List all families")
    p_list.add_argument("--include-archived", action="store_true", default=True,
                        help="Include archived families (default: True)")
    p_list.add_argument("--active-only", dest="include_archived", action="store_false",
                        help="Show only active families")
    _add_format_arg(p_list)
    p_list.set_defaults(_handler=discovery.cmd_list)

    p_show = sub.add_parser("show", help="Show family details")
    _add_family_arg(p_show)
    _add_format_arg(p_show)
    p_show.set_defaults(_handler=discovery.cmd_show)

    p_members = sub.add_parser("members", help="List family members")
    _add_family_arg(p_members)
    _add_format_arg(p_members)
    p_members.set_defaults(_handler=discovery.cmd_members)

    p_stats = sub.add_parser("stats", help="Global or per-family stats")
    p_stats.add_argument("family", nargs="?", default=None,
                         help="Optional family (omit for global stats)")
    _add_format_arg(p_stats)
    p_stats.set_defaults(_handler=discovery.cmd_stats)

    # ── Lifecycle ──────────────────────────────────────────────────
    p_create = sub.add_parser("create", help="Create a new family")
    p_create.add_argument("--name", required=True, help="Family name")
    p_create.add_argument("--creator-pohp", required=True,
                          help="Creator's PoHP token (hex string)")
    p_create.add_argument("--sentinel-name", default="Sentinel-Alpha",
                          help="Name of the initial Sentinel (default: Sentinel-Alpha)")
    p_create.add_argument("--description", default=None, help="Optional description")
    p_create.set_defaults(_handler=lifecycle.cmd_create)

    p_archive = sub.add_parser("archive", help="Archive a family")
    _add_family_arg(p_archive)
    p_archive.set_defaults(_handler=lifecycle.cmd_archive)

    p_revive = sub.add_parser("revive", help="Revive an archived family")
    _add_family_arg(p_revive)
    p_revive.set_defaults(_handler=lifecycle.cmd_revive)

    p_delete = sub.add_parser("delete", help="Permanently delete a family")
    _add_family_arg(p_delete)
    p_delete.add_argument("--confirm", action="store_true",
                          help="Confirm deletion (required)")
    p_delete.add_argument("--keep-keys", action="store_true",
                          help="Preserve the cryptographic keys")
    p_delete.set_defaults(_handler=lifecycle.cmd_delete)

    # ── Membership ─────────────────────────────────────────────────
    p_addm = sub.add_parser("add-member", help="Add a member to a family")
    _add_family_arg(p_addm)
    p_addm.add_argument("--name", required=True, help="Member name")
    p_addm.add_argument("--role", required=True,
                        choices=["sentinel", "artisan", "mentor"],
                        help="Trinity role")
    p_addm.add_argument("--capabilities", default="",
                        help="Comma-separated capabilities (e.g. 'python,review')")
    p_addm.set_defaults(_handler=membership.cmd_add_member)

    p_rm = sub.add_parser("remove-member", help="Remove a member")
    _add_family_arg(p_rm)
    p_rm.add_argument("member", help="Member DID or name")
    p_rm.set_defaults(_handler=membership.cmd_remove_member)

    p_sets = sub.add_parser("set-sentinel", help="Rotate Sentinel to an existing member")
    _add_family_arg(p_sets)
    p_sets.add_argument("member", help="Member DID or name to promote")
    p_sets.set_defaults(_handler=membership.cmd_set_sentinel)

    # ── Cryptography ───────────────────────────────────────────────
    p_sign = sub.add_parser("sign", help="Sign a message as the Family")
    _add_family_arg(p_sign)
    p_sign.add_argument("--message", required=True, help="Message to sign")
    _add_format_arg(p_sign)
    p_sign.set_defaults(_handler=crypto_cmd.cmd_sign)

    p_verify = sub.add_parser("verify", help="Verify a Family signature")
    _add_family_arg(p_verify)
    p_verify.add_argument("--message", required=True, help="Original message")
    p_verify.add_argument("--signature", required=True, help="base64url signature")
    p_verify.set_defaults(_handler=crypto_cmd.cmd_verify)

    p_pubkey = sub.add_parser("pubkey", help="Print a Family's public key")
    _add_family_arg(p_pubkey)
    _add_format_arg(p_pubkey)
    p_pubkey.set_defaults(_handler=crypto_cmd.cmd_pubkey)

    # ── Lineage ────────────────────────────────────────────────────
    p_upg = sub.add_parser("upgrade", help="Perform a generational upgrade (v_n → v_{n+1})")
    _add_family_arg(p_upg)
    p_upg.add_argument("--new-name", default=None,
                       help="New family name (default: '<name> (gen N)')")
    p_upg.add_argument("--new-sentinel", default=None,
                       help="DID or name of member to promote to Sentinel")
    p_upg.add_argument("--force", action="store_true",
                       help="Allow upgrade of an already-archived family")
    p_upg.set_defaults(_handler=lineage.cmd_upgrade)

    p_lin = sub.add_parser("lineage", help="Print a family's lineage")
    _add_family_arg(p_lin)
    p_lin.set_defaults(_handler=lineage.cmd_lineage)

    # ── F2F ────────────────────────────────────────────────────────
    p_f2f = sub.add_parser("f2f", help="Family-to-Family messaging")
    f2f_sub = p_f2f.add_subparsers(dest="f2f_command", required=True, metavar="<sub>")

    p_f2f_send = f2f_sub.add_parser("send", help="Send a signed message to another family")
    p_f2f_send.add_argument("from_family", help="Sender family")
    p_f2f_send.add_argument("to_family", help="Recipient family")
    p_f2f_send.add_argument("--message", required=True, help="Message body")
    p_f2f_send.set_defaults(_handler=f2f_cmd.cmd_f2f_send)

    p_f2f_in = f2f_sub.add_parser("inbox", help="Read inbox")
    p_f2f_in.add_argument("family", help="Recipient family")
    p_f2f_in.add_argument("--no-verify", action="store_true",
                          help="Skip signature verification")
    p_f2f_in.add_argument("--clear", action="store_true",
                          help="Clear inbox after reading")
    _add_format_arg(p_f2f_in)
    p_f2f_in.set_defaults(_handler=f2f_cmd.cmd_f2f_inbox)

    p_f2f_clr = f2f_sub.add_parser("clear", help="Clear inbox")
    p_f2f_clr.add_argument("family", help="Family whose inbox to clear")
    p_f2f_clr.set_defaults(_handler=f2f_cmd.cmd_f2f_clear)

    # ── Import/Export ──────────────────────────────────────────────
    p_exp = sub.add_parser("export", help="Export a family to JSON")
    _add_family_arg(p_exp)
    p_exp.add_argument("--output", required=True, help="Output path")
    p_exp.set_defaults(_handler=io_cmd.cmd_export)

    p_imp = sub.add_parser("import", help="Import a family from JSON")
    p_imp.add_argument("--input", required=True, help="Input path")
    p_imp.add_argument("--force", action="store_true",
                       help="Overwrite if family already exists")
    p_imp.set_defaults(_handler=io_cmd.cmd_import)

    # ── User / Auth ────────────────────────────────────────────────
    p_user = sub.add_parser("user", help="User account & session management")
    user_sub = p_user.add_subparsers(dest="user_command", required=True, metavar="<sub>")

    p_u_reg = user_sub.add_parser("register", help="Register a new user")
    p_u_reg.add_argument("--username", required=True, help="Username (3-32 chars, alphanumeric/-/_)")
    p_u_reg.add_argument("--password", default=None,
                         help="Password (omit for interactive prompt, min 8 chars)")
    p_u_reg.set_defaults(_handler=user.cmd_register)

    p_u_login = user_sub.add_parser("login", help="Login and create a session")
    p_u_login.add_argument("--username", required=True)
    p_u_login.add_argument("--password", default=None,
                           help="Password (omit for interactive prompt)")
    p_u_login.set_defaults(_handler=user.cmd_login)

    p_u_logout = user_sub.add_parser("logout", help="Revoke current session")
    p_u_logout.set_defaults(_handler=user.cmd_logout)

    p_u_whoami = user_sub.add_parser("whoami", help="Show current user & roles")
    p_u_whoami.set_defaults(_handler=user.cmd_whoami)

    p_u_sessions = user_sub.add_parser("sessions", help="List active sessions on this machine")
    p_u_sessions.set_defaults(_handler=user.cmd_sessions)

    p_u_users = user_sub.add_parser("users", help="List all registered users")
    p_u_users.set_defaults(_handler=user.cmd_users)

    p_u_grant = user_sub.add_parser("grant", help="Grant a role (admin only)")
    _add_family_arg(p_u_grant, help_text="Family to grant role on")
    p_u_grant.add_argument("--username", required=True, help="Target user to receive role")
    p_u_grant.add_argument("--role", required=True, choices=list(VALID_ROLES),
                           help="Role to grant")
    p_u_grant.set_defaults(_handler=user.cmd_grant)

    p_u_audit = user_sub.add_parser("audit", help="Show audit log")
    p_u_audit.add_argument("--limit", type=int, default=50, help="Max entries to show (default: 50)")
    p_u_audit.set_defaults(_handler=user.cmd_audit)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    store = FamilyStore(base_dir=args.home)

    handler: Handler | None = getattr(args, "_handler", None)
    if handler is None:
        parser.print_help()
        return 1

    try:
        return handler(args, store)
    except FileNotFoundError as e:
        print(f"✗ {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"✗ {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n(interrupted)", file=sys.stderr)
        return 130
