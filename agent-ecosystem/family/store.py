"""
family/store.py
===============

JSON-based persistence for Families.

Layout (global, ~/.a2a-families/):
    ~/.a2a-families/
    ├── index.json                       # { family_did -> {name, short_id, gen, archived} }
    ├── fam-{short_id}.json              # Family detail
    ├── keys/
    │   ├── fam-{short_id}.pem           # Ed25519 private key (chmod 600)
    │   └── fam-{short_id}.pub.pem       # Ed25519 public key
    └── f2f/
        └── inbox-{short_id}.jsonl       # F2F messages received (one per line)

You can override the base directory by:
  - Passing `base_dir=` to FamilyStore
  - Setting env var A2A_FAMILIES_HOME
"""

from __future__ import annotations

import json
import os
import time
from typing import Optional

from .crypto import FamilyCrypto
from .model import Family, family_did_short


DEFAULT_HOME_ENV = "A2A_FAMILIES_HOME"


def default_base_dir() -> str:
    """Resolve the default families directory."""
    env = os.environ.get(DEFAULT_HOME_ENV)
    if env:
        return os.path.expanduser(env)
    return os.path.join(os.path.expanduser("~"), ".a2a-families")


class FamilyStore:
    """
    Filesystem-backed Family store.

    All mutations go through save() to ensure the index stays consistent.
    Reads are direct from disk (no caching) — this is a pilot.
    """

    def __init__(self, base_dir: Optional[str] = None) -> None:
        self.base_dir = base_dir or default_base_dir()
        self.families_dir = self.base_dir                       # family JSON lives at root
        self.keys_dir = os.path.join(self.base_dir, "keys")
        self.f2f_dir = os.path.join(self.base_dir, "f2f")
        self.index_path = os.path.join(self.base_dir, "index.json")
        os.makedirs(self.families_dir, exist_ok=True)
        os.makedirs(self.keys_dir, exist_ok=True)
        os.makedirs(self.f2f_dir, exist_ok=True)

    # ── Path helpers ───────────────────────────────────────────────────

    def family_path(self, short_id: str) -> str:
        return os.path.join(self.families_dir, f"fam-{short_id}.json")

    def has_family_file(self, short_id: str) -> bool:
        return os.path.exists(self.family_path(short_id))

    # ── Index ──────────────────────────────────────────────────────────

    def _load_index(self) -> dict:
        if not os.path.exists(self.index_path):
            return {"families": {}}
        try:
            with open(self.index_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return {"families": {}}

    def _save_index(self, index: dict) -> None:
        tmp = self.index_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(index, f, indent=2, ensure_ascii=False)
        os.replace(tmp, self.index_path)

    def _index_entry(self, fam: Family) -> dict:
        return {
            "family_did": fam.family_did,
            "short_id": fam.short_id,
            "name": fam.family_name,
            "generation": fam.generation,
            "archived": fam.archived,
            "sentinel_did": fam.sentinel_did,
            "member_count": len(fam.members),
            "updated_ts": int(time.time()),
        }

    def _index_upsert(self, fam: Family) -> None:
        index = self._load_index()
        index["families"][fam.family_did] = self._index_entry(fam)
        self._save_index(index)

    def _index_remove(self, family_did: str) -> None:
        index = self._load_index()
        index["families"].pop(family_did, None)
        self._save_index(index)

    # ── CRUD ───────────────────────────────────────────────────────────

    def list_families(self, include_archived: bool = True) -> list[dict]:
        """Return a list of index entries, optionally hiding archived."""
        index = self._load_index()
        entries = list(index.get("families", {}).values())
        if not include_archived:
            entries = [e for e in entries if not e.get("archived")]
        entries.sort(key=lambda e: e.get("updated_ts", 0), reverse=True)
        return entries

    def resolve_short_id(self, query: str) -> Optional[str]:
        """
        Resolve a user-provided string to a short_id.

        Accepts:
          - Full DID: did:a2a:family:7f3a...
          - Short ID: 7f3a...
          - Name (exact match, case-sensitive): "Research-Core"
          - Name prefix (if unique): "Research"
        """
        # Full DID
        if query.startswith("did:a2a:family:"):
            short = family_did_short(query)
            if self.has_family_file(short):
                return short
            return None
        # Short ID exact
        if self.has_family_file(query):
            return query
        # Search by name
        index = self._load_index()
        matches = []
        q_lower = query.lower()
        for entry in index.get("families", {}).values():
            name = entry.get("name", "")
            if name == query:
                return entry["short_id"]
            if q_lower in name.lower():
                matches.append(entry["short_id"])
        if len(matches) == 1:
            return matches[0]
        return None

    def load(self, short_id: str) -> Family:
        path = self.family_path(short_id)
        if not os.path.exists(path):
            raise FileNotFoundError(
                f"Family not found: {short_id}\nPath checked: {path}"
            )
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return Family.from_dict(data)

    def load_by_query(self, query: str) -> Family:
        short = self.resolve_short_id(query)
        if short is None:
            raise FileNotFoundError(
                f"No family matches: {query!r}\n"
                f"Tip: run `family list` to see all families."
            )
        return self.load(short)

    def save(self, fam: Family, generate_key_if_missing: bool = True) -> None:
        """Persist a Family (atomically) and update the index."""
        path = self.family_path(fam.short_id)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(fam.to_json(indent=2))
        os.replace(tmp, path)

        if generate_key_if_missing and not FamilyCrypto.has_key(self.keys_dir, fam.short_id):
            priv_pem, pub_pem = FamilyCrypto.generate_keypair()
            FamilyCrypto.save_keypair(self.keys_dir, fam.short_id, priv_pem, pub_pem)

        self._index_upsert(fam)

    def delete(self, short_id: str, purge_keys: bool = True) -> None:
        """Remove a Family JSON, its index entry, and optionally its keys."""
        # Try to load first to get the DID for index cleanup
        fam: Optional[Family] = None
        try:
            fam = self.load(short_id)
        except FileNotFoundError:
            pass

        path = self.family_path(short_id)
        if os.path.exists(path):
            os.remove(path)

        if purge_keys:
            priv, pub = FamilyCrypto.key_paths(self.keys_dir, short_id)
            for p in (priv, pub):
                if os.path.exists(p):
                    os.remove(p)

        if fam is not None:
            self._index_remove(fam.family_did)
        else:
            # Best-effort index cleanup by short_id
            index = self._load_index()
            to_remove = [
                did for did, e in index.get("families", {}).items()
                if e.get("short_id") == short_id
            ]
            for did in to_remove:
                index["families"].pop(did, None)
            if to_remove:
                self._save_index(index)

    # ── Convenience ────────────────────────────────────────────────────

    def stats(self) -> dict:
        index = self._load_index()
        families = list(index.get("families", {}).values())
        active = [f for f in families if not f.get("archived")]
        return {
            "total": len(families),
            "active": len(active),
            "archived": len(families) - len(active),
            "total_members": sum(f.get("member_count", 0) for f in families),
            "keys_dir": self.keys_dir,
            "base_dir": self.base_dir,
        }
