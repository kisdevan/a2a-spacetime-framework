"""
family/crypto.py
================

Ed25519 cryptography for Family signing.

Reuses a2a.protocol's JWS-compatible primitives (v2.0.0 P0-1) so that
Family signatures are interoperable with Agent Card signatures.

Key storage:
    ~/.a2a-families/keys/fam-{short}.pem     # private key (PKCS8 PEM)
    ~/.a2a-families/keys/fam-{short}.pub.pem # public key (SPKI PEM)
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

# Reuse v2.0 JWS-compatible primitives
import sys
_A2A_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)))
if _A2A_PATH not in sys.path:
    sys.path.insert(0, _A2A_PATH)

try:
    from a2a.protocol import (
        generate_ed25519_keypair as _gen_keypair,
        _load_public,
        _load_private,
        _b64url,
        _unb64url,
    )
    _HAS_CRYPTO = True
except ImportError:
    _HAS_CRYPTO = False
    _gen_keypair = None  # type: ignore


@dataclass
class SignatureBundle:
    """A detached Ed25519 signature over arbitrary message bytes."""

    family_did: str
    message: str
    signature_b64url: str        # Ed25519 signature, base64url (no padding)
    algorithm: str = "Ed25519"
    timestamp: int = 0

    def to_dict(self) -> dict:
        return {
            "family_did": self.family_did,
            "message": self.message,
            "signature": self.signature_b64url,
            "algorithm": self.algorithm,
            "timestamp": self.timestamp,
        }


class FamilyCrypto:
    """
    Stateless helpers for Family key generation, signing, and verification.
    """

    @staticmethod
    def has_crypto() -> bool:
        return _HAS_CRYPTO

    @staticmethod
    def generate_keypair() -> tuple[str, str]:
        """Generate (private_pem, public_pem)."""
        if not _HAS_CRYPTO:
            raise RuntimeError(
                "cryptography library unavailable. Install with: pip install cryptography"
            )
        return _gen_keypair()

    @staticmethod
    def key_paths(keys_dir: str, short_id: str) -> tuple[str, str]:
        priv = os.path.join(keys_dir, f"fam-{short_id}.pem")
        pub = os.path.join(keys_dir, f"fam-{short_id}.pub.pem")
        return priv, pub

    @staticmethod
    def save_keypair(
        keys_dir: str,
        short_id: str,
        private_pem: str,
        public_pem: str,
    ) -> tuple[str, str]:
        """Persist a keypair for a Family. Returns (priv_path, pub_path)."""
        os.makedirs(keys_dir, exist_ok=True)
        priv, pub = FamilyCrypto.key_paths(keys_dir, short_id)
        # Write private key with restrictive permissions where possible
        with open(priv, "w", encoding="utf-8") as f:
            f.write(private_pem)
        try:
            os.chmod(priv, 0o600)
        except OSError:
            # Windows chmod is best-effort
            pass
        with open(pub, "w", encoding="utf-8") as f:
            f.write(public_pem)
        return priv, pub

    @staticmethod
    def load_private_pem(keys_dir: str, short_id: str) -> str:
        priv, _ = FamilyCrypto.key_paths(keys_dir, short_id)
        if not os.path.exists(priv):
            raise FileNotFoundError(
                f"Private key not found for family {short_id}: {priv}\n"
                f"Did you create this family on a different machine?"
            )
        with open(priv, "r", encoding="utf-8") as f:
            return f.read()

    @staticmethod
    def load_public_pem(keys_dir: str, short_id: str) -> str:
        _, pub = FamilyCrypto.key_paths(keys_dir, short_id)
        if not os.path.exists(pub):
            raise FileNotFoundError(f"Public key not found: {pub}")
        with open(pub, "r", encoding="utf-8") as f:
            return f.read()

    @staticmethod
    def has_key(keys_dir: str, short_id: str) -> bool:
        """Check if the PRIVATE key file exists for this Family."""
        priv, _ = FamilyCrypto.key_paths(keys_dir, short_id)
        return os.path.exists(priv)

    @staticmethod
    def has_public_key(keys_dir: str, short_id: str) -> bool:
        """Check if the PUBLIC key file exists for this Family."""
        _, pub = FamilyCrypto.key_paths(keys_dir, short_id)
        return os.path.exists(pub)

    @staticmethod
    def sign_message(
        keys_dir: str,
        family_did: str,
        short_id: str,
        message: str,
        timestamp: Optional[int] = None,
    ) -> SignatureBundle:
        """
        Sign a message with the Family's private key.

        Uses Ed25519 (deterministic, 64-byte signature). The signed payload
        is the UTF-8 bytes of `message` — no canonicalization step in the
        pilot. Production should use JWS with protected header.
        """
        import time as _time
        if not _HAS_CRYPTO:
            raise RuntimeError("cryptography library unavailable")

        priv_pem = FamilyCrypto.load_private_pem(keys_dir, short_id)
        priv = _load_private(priv_pem)

        if timestamp is None:
            timestamp = int(_time.time())

        # Sign raw bytes
        sig_bytes = priv.sign(message.encode("utf-8"))
        sig_b64url = _b64url(sig_bytes)

        return SignatureBundle(
            family_did=family_did,
            message=message,
            signature_b64url=sig_b64url,
            timestamp=timestamp,
        )

    @staticmethod
    def verify_message(
        keys_dir: str,
        family_did: str,
        short_id: str,
        message: str,
        signature_b64url: str,
    ) -> bool:
        """Verify a signature. Returns True if valid, False otherwise."""
        if not _HAS_CRYPTO:
            raise RuntimeError("cryptography library unavailable")

        try:
            pub_pem = FamilyCrypto.load_public_pem(keys_dir, short_id)
            pub = _load_public(pub_pem)
            sig_bytes = _unb64url(signature_b64url)
            pub.verify(sig_bytes, message.encode("utf-8"))
            return True
        except Exception:
            return False

    @staticmethod
    def verify_with_public_pem(
        public_pem: str,
        message: str,
        signature_b64url: str,
    ) -> bool:
        """Verify using an explicit public key (no key store lookup)."""
        if not _HAS_CRYPTO:
            raise RuntimeError("cryptography library unavailable")
        try:
            pub = _load_public(public_pem)
            sig_bytes = _unb64url(signature_b64url)
            pub.verify(sig_bytes, message.encode("utf-8"))
            return True
        except Exception:
            return False
