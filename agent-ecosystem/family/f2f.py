"""
family/f2f.py
=============

Family-to-Family messaging.

Simple JSONL inbox per Family. Each message is a signed envelope from
the sender Family's Sentinel.

Layout:
    ~/.a2a-families/f2f/inbox-{short_id}.jsonl

Each line is a JSON object:
    {
      "msg_id": "f2f-{ts}-{rand}",
      "from_family_did": "...",
      "from_family_name": "...",
      "to_family_did": "...",
      "message": "...",
      "signature": "<ed25519 b64url>",
      "algorithm": "Ed25519",
      "timestamp": 1718467200
    }
"""

from __future__ import annotations

import json
import os
import secrets
import time
from dataclasses import dataclass, asdict

from .crypto import FamilyCrypto
from .store import FamilyStore


@dataclass
class F2FMessage:
    msg_id: str
    from_family_did: str
    from_family_name: str
    to_family_did: str
    message: str
    signature: str
    algorithm: str = "Ed25519"
    timestamp: int = 0

    def to_dict(self) -> dict:
        return asdict(self)


def _inbox_path(store: FamilyStore, short_id: str) -> str:
    return os.path.join(store.f2f_dir, f"inbox-{short_id}.jsonl")


def send_message(
    store: FamilyStore,
    from_family_did: str,
    to_family_did: str,
    message: str,
) -> F2FMessage:
    """
    Sign a message as the sender Family and append it to the recipient's inbox.

    Raises if either Family does not exist or if the sender has no key.
    """
    from_fam = store.load_by_query(from_family_did)
    to_fam = store.load_by_query(to_family_did)

    bundle = FamilyCrypto.sign_message(
        keys_dir=store.keys_dir,
        family_did=from_fam.family_did,
        short_id=from_fam.short_id,
        message=message,
    )

    msg = F2FMessage(
        msg_id=f"f2f-{int(time.time())}-{secrets.token_hex(4)}",
        from_family_did=from_fam.family_did,
        from_family_name=from_fam.family_name,
        to_family_did=to_fam.family_did,
        message=message,
        signature=bundle.signature_b64url,
        timestamp=bundle.timestamp,
    )

    inbox_path = _inbox_path(store, to_fam.short_id)
    os.makedirs(os.path.dirname(inbox_path), exist_ok=True)
    with open(inbox_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(msg.to_dict(), ensure_ascii=False) + "\n")

    return msg


def read_inbox(
    store: FamilyStore,
    family_did: str,
    verify: bool = True,
    clear: bool = False,
) -> list[dict]:
    """
    Read a Family's inbox.

    Args:
        verify: if True, verify each message's signature and annotate with
                `verified: true|false`.
        clear:  if True, truncate the inbox after reading.

    Returns:
        list of message dicts, oldest first.
    """
    fam = store.load_by_query(family_did)
    inbox_path = _inbox_path(store, fam.short_id)
    if not os.path.exists(inbox_path):
        return []

    with open(inbox_path, "r", encoding="utf-8") as f:
        lines = [ln.strip() for ln in f if ln.strip()]

    messages: list[dict] = []
    for ln in lines:
        try:
            msg = json.loads(ln)
        except json.JSONDecodeError:
            continue
        if verify:
            from_short = None
            # Resolve sender's public key
            from_did = msg.get("from_family_did", "")
            if from_did.startswith("did:a2a:family:"):
                from_short = from_did.split(":", 3)[3]
            if from_short and FamilyCrypto.has_key(store.keys_dir, from_short):
                try:
                    pub_pem = FamilyCrypto.load_public_pem(store.keys_dir, from_short)
                    ok = FamilyCrypto.verify_with_public_pem(
                        pub_pem, msg.get("message", ""), msg.get("signature", "")
                    )
                except Exception:
                    ok = False
                msg["verified"] = ok
            else:
                msg["verified"] = None  # cannot verify, sender key not present
        messages.append(msg)

    if clear and lines:
        with open(inbox_path, "w", encoding="utf-8") as f:
            f.write("")

    return messages


def clear_inbox(store: FamilyStore, family_did: str) -> int:
    """Delete all messages from the inbox. Returns the number removed."""
    fam = store.load_by_query(family_did)
    inbox_path = _inbox_path(store, fam.short_id)
    if not os.path.exists(inbox_path):
        return 0
    with open(inbox_path, "r", encoding="utf-8") as f:
        count = sum(1 for ln in f if ln.strip())
    with open(inbox_path, "w", encoding="utf-8") as f:
        f.write("")
    return count
