"""
commands/io_cmd.py — export, import
"""

from __future__ import annotations

import json
import os

from ..model import Family
from ..store import FamilyStore


def cmd_export(args, store: FamilyStore) -> int:
    fam = store.load_by_query(args.family)

    # Optionally include the public key (private key never exported)
    bundle = {
        "schema": "a2a.family.v1",
        "family": fam.to_dict(),
    }
    if FamilyCrypto_has_pubkey(store, fam.short_id):
        from ..crypto import FamilyCrypto
        bundle["public_key_pem"] = FamilyCrypto.load_public_pem(store.keys_dir, fam.short_id)

    out_path = args.output
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(bundle, f, indent=2, ensure_ascii=False)

    print(f"✓ Exported: {fam.family_name}")
    print(f"  File    : {out_path}")
    print(f"  Schema  : {bundle['schema']}")
    print(f"  Members : {len(fam.members)}")
    if "public_key_pem" in bundle:
        print("  Pub key : included (verify-side only)")
    return 0


def FamilyCrypto_has_pubkey(store: FamilyStore, short_id: str) -> bool:
    """Return True if the PUBLIC key file exists for this Family."""
    from ..crypto import FamilyCrypto
    return FamilyCrypto.has_public_key(store.keys_dir, short_id)


def cmd_import(args, store: FamilyStore) -> int:
    in_path = args.input
    if not os.path.exists(in_path):
        print(f"✗ File not found: {in_path}")
        return 1

    with open(in_path, "r", encoding="utf-8") as f:
        bundle = json.load(f)

    if bundle.get("schema") != "a2a.family.v1":
        print(f"✗ Unsupported schema: {bundle.get('schema')}")
        return 1

    fam = Family.from_dict(bundle["family"])

    if store.has_family_file(fam.short_id):
        if not args.force:
            print(f"✗ Family already exists: {fam.short_id}")
            print("  Use --force to overwrite.")
            return 1

    # Don't auto-generate key on import — but if a public key is in the bundle,
    # write it. (Private key has to be re-created by the new owner.)
    pub_pem = bundle.get("public_key_pem")
    store.save(fam, generate_key_if_missing=False)
    if pub_pem and not FamilyCrypto_has_pubkey(store, fam.short_id):
        from ..crypto import FamilyCrypto
        priv_path, pub_path = FamilyCrypto.key_paths(store.keys_dir, fam.short_id)
        os.makedirs(os.path.dirname(pub_path), exist_ok=True)
        with open(pub_path, "w", encoding="utf-8") as f:
            f.write(pub_pem)

    print(f"✓ Imported: {fam.family_name}")
    print(f"  DID         : {fam.family_did}")
    print(f"  Generation  : v{fam.generation}")
    print(f"  Members     : {len(fam.members)}")
    has_priv = _has_private_key(store, fam.short_id)
    if has_priv:
        print("  Private key : present (can sign)")
    else:
        print("  Private key : NOT present (verify-only). Re-create with `family rotate-key` (future)")
    return 0


def _has_private_key(store: FamilyStore, short_id: str) -> bool:
    from ..crypto import FamilyCrypto
    priv, _ = FamilyCrypto.key_paths(store.keys_dir, short_id)
    return os.path.exists(priv)
