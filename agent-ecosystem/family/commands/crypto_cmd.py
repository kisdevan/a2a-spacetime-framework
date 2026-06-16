"""
commands/crypto.py — sign, verify, pubkey
"""

from __future__ import annotations

import json

from ..crypto import FamilyCrypto
from ..store import FamilyStore


def cmd_sign(args, store: FamilyStore) -> int:
    fam = store.load_by_query(args.family)

    if not FamilyCrypto.has_crypto():
        print("✗ cryptography library not available")
        return 1

    bundle = FamilyCrypto.sign_message(
        keys_dir=store.keys_dir,
        family_did=fam.family_did,
        short_id=fam.short_id,
        message=args.message,
    )

    out = bundle.to_dict()
    if args.format == "json":
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0

    print(f"✓ Signed as {fam.family_name} (Sentinel)")
    print(f"  Family DID : {fam.family_did}")
    print(f"  Algorithm  : {bundle.algorithm}")
    print(f"  Timestamp  : {bundle.timestamp}")
    print(f"  Message    : {args.message!r}")
    print(f"  Signature  : {bundle.signature_b64url}")
    return 0


def cmd_verify(args, store: FamilyStore) -> int:
    fam = store.load_by_query(args.family)

    if not FamilyCrypto.has_crypto():
        print("✗ cryptography library not available")
        return 1

    ok = FamilyCrypto.verify_message(
        keys_dir=store.keys_dir,
        family_did=fam.family_did,
        short_id=fam.short_id,
        message=args.message,
        signature_b64url=args.signature,
    )

    if ok:
        print(f"✓ VALID signature for {fam.family_name}")
        print(f"  Family DID : {fam.family_did}")
        return 0
    else:
        print(f"✗ INVALID signature for {fam.family_name}")
        return 2


def cmd_pubkey(args, store: FamilyStore) -> int:
    fam = store.load_by_query(args.family)

    if not FamilyCrypto.has_public_key(store.keys_dir, fam.short_id):
        print(f"✗ No public key found for {fam.short_id}")
        return 1

    pub_pem = FamilyCrypto.load_public_pem(store.keys_dir, fam.short_id)
    if args.format == "json":
        print(json.dumps({
            "family_did": fam.family_did,
            "public_key_pem": pub_pem,
        }, indent=2, ensure_ascii=False))
        return 0

    print(f"Public key for {fam.family_name}:")
    print(pub_pem, end="")
    return 0
