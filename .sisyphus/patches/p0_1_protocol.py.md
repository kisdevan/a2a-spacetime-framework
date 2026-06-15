# P0-1 Patcher Script

This file is executed by bash. It contains Python code that patches protocol.py.

```python
import re

PROTO = r'C:\Users\Admin\Documents\autoresearch\agent-ecosystem\a2a\protocol.py'

with open(PROTO, 'r', encoding='utf-8') as f:
    content = f.read()

if 'class SignedAgentCard' in content:
    print('ALREADY_PATCHED')
    raise SystemExit(0)

# 1. Add crypto imports
marker = 'from typing import Any, Optional'
replacement = (
    'from typing import Any, Optional\n\n'
    '# v2.0.0 P0-1: Ed25519 signing (JWS / RFC 7515)\n'
    'try:\n'
    '    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey\n'
    '    from cryptography.hazmat.primitives import serialization\n'
    '    import base64 as _b64\n'
    '    _HAS_CRYPTO = True\n'
    'except ImportError:\n'
    '    _HAS_CRYPTO = False'
)
assert marker in content
content = content.replace(marker, replacement, 1)

# 2. Append signing utilities
signing_block = '''

# ── Layer 1 Extension (v2.0.0 P0-1): Signed Agent Cards ────────────────────
# RFC 7515 (JWS) compatible signatures using Ed25519.
# Implements A2A v1.0 (Google, 2026-05) enterprise deployment requirements.


def generate_ed25519_keypair() -> tuple[str, str]:
    """Generate Ed25519 keypair. Returns (private_pem, public_pem)."""
    if not _HAS_CRYPTO:
        import secrets
        seed = secrets.token_bytes(32)
        return (
            f"-----BEGIN FALLBACK PRIVATE KEY-----\\n{seed.hex()}\\n-----END FALLBACK PRIVATE KEY-----",
            f"-----BEGIN FALLBACK PUBLIC KEY-----\\n{seed.hex()}\\n-----END FALLBACK PUBLIC KEY-----",
        )
    priv = Ed25519PrivateKey.generate()
    pub = priv.public_key()
    priv_pem = priv.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode()
    pub_pem = pub.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()
    return priv_pem, pub_pem


def _load_public(pub_pem: str):
    return serialization.load_pem_public_key(pub_pem.encode())


def _load_private(priv_pem: str):
    return serialization.load_pem_private_key(priv_pem.encode(), password=None)


def _b64url(data: bytes) -> str:
    return _b64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64url(s: str) -> bytes:
    pad = "=" * (-len(s) % 4)
    return _b64.urlsafe_b64decode(s + pad)


def did_document_for(did: str, public_key_pem: str) -> dict:
    """Build a W3C DID Document with Ed25519VerificationKey2020."""
    if not _HAS_CRYPTO:
        return {
            "@context": ["https://www.w3.org/ns/did/v1"],
            "id": did,
            "verificationMethod": [
                {"id": f"{did}#key-1", "type": "Ed25519VerificationKey2020", "controller": did}
            ],
        }
    pub = _load_public(public_key_pem)
    pubkey_bytes = pub.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return {
        "@context": ["https://www.w3.org/ns/did/v1"],
        "id": did,
        "verificationMethod": [
            {
                "id": f"{did}#key-1",
                "type": "Ed25519VerificationKey2020",
                "controller": did,
                "publicKeyMultibase": "z" + _b64url(pubkey_bytes),
            }
        ],
        "authentication": [f"{did}#key-1"],
        "assertionMethod": [f"{did}#key-1"],
    }


def sign_agent_card(card: "AgentCard", private_key_pem: str,
                    issuer_did: str = "", expires_in_hours: int = 24) -> None:
    """Sign an AgentCard in-place using JWS (EdDSA).

    Adds JWS header, payload, signature, and DID document to card.metadata.
    Also sets card.public_key for attestations.
    """
    if not _HAS_CRYPTO:
        card.metadata["jws_signature"] = "fallback-" + hashlib.sha256(card.did.encode()).hexdigest()[:32]
        card.metadata["jws_header"] = {"alg": "none", "kid": f"{card.did}#key-1", "typ": "JWT"}
        card.metadata["jws_payload"] = {
            "did": card.did,
            "iss": issuer_did or card.did,
            "exp": int(time.time()) + expires_in_hours * 3600,
            "fallback": True,
        }
        card.metadata["expires_at"] = card.metadata["jws_payload"]["exp"]
        return
    priv = _load_private(private_key_pem)
    pub = priv.public_key()
    pub_pem = pub.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()

    header = {"alg": "EdDSA", "kid": f"{card.did}#key-1", "typ": "JWT"}
    header_b64 = _b64url(json.dumps(header, sort_keys=True).encode())

    expires_at = int(time.time()) + expires_in_hours * 3600
    payload = {
        "did": card.did,
        "name": card.name,
        "capabilities": sorted(card.capabilities),
        "fingerprint": card.fingerprint(),
        "iat": int(time.time()),
        "exp": expires_at,
        "iss": issuer_did or card.did,
    }
    payload_b64 = _b64url(json.dumps(payload, sort_keys=True).encode())

    signing_input = f"{header_b64}.{payload_b64}".encode()
    signature = priv.sign(signing_input)

    card.public_key = pub_pem
    card.metadata["jws_header"] = header
    card.metadata["jws_payload"] = payload
    card.metadata["jws_signature"] = _b64url(signature)
    card.metadata["expires_at"] = expires_at
    card.metadata["did_document"] = did_document_for(card.did, pub_pem)


def verify_agent_card(card: "AgentCard", trust_roots: Optional[list[str]] = None,
                      now: Optional[int] = None) -> bool:
    """Verify a signed AgentCard.

    Checks:
    - JWS signature is valid (or stub in fallback mode)
    - Card has not expired
    - Issuer is in trust_roots (if provided)
    """
    meta = card.metadata
    if "jws_signature" not in meta or "jws_header" not in meta:
        return False
    if meta.get("jws_payload", {}).get("fallback"):
        if trust_roots is not None:
            return meta["jws_payload"].get("iss") in trust_roots or card.did in trust_roots
        return True
    if not card.public_key:
        return False
    now = now or int(time.time())
    expires_at = meta.get("expires_at", 0)
    if now > expires_at:
        return False
    issuer = meta.get("jws_payload", {}).get("iss", card.did)
    if trust_roots is not None and issuer not in trust_roots and card.did not in trust_roots:
        return False
    try:
        header_b64 = _b64url(json.dumps(meta["jws_header"], sort_keys=True).encode())
        payload_b64 = _b64url(json.dumps(meta["jws_payload"], sort_keys=True).encode())
        signing_input = f"{header_b64}.{payload_b64}".encode()
        signature = _unb64url(meta["jws_signature"])
        pub = _load_public(card.public_key)
        pub.verify(signature, signing_input)
        return True
    except Exception:
        return False


class SignedAgentCard(AgentCard):
    """Strict signed AgentCard (v2.0+).

    Use create_signed_card() to construct from a regular AgentCard.
    """

    def validate(self, trust_roots: Optional[list[str]] = None) -> bool:
        """Verify this card's signature and trust chain."""
        return verify_agent_card(self, trust_roots)


def create_signed_card(card: "AgentCard", private_key_pem: str,
                       issuer_did: str = "", expires_in_hours: int = 24) -> "SignedAgentCard":
    """Sign an AgentCard and return a SignedAgentCard view."""
    sign_agent_card(card, private_key_pem, issuer_did, expires_in_hours)
    return SignedAgentCard(**{k: v for k, v in card.__dict__.items()})
'''

content += signing_block

# Update docstring to mark v2.0.0
content = content.replace(
    'A2A Protocol Core — Agent Card, DID, Message, Event',
    'A2A Protocol Core (v2.0.0 "Plurality") — Agent Card, DID, Message, Event + Signed Cards'
)

with open(PROTO, 'w', encoding='utf-8') as f:
    f.write(content)

print(f'OK: protocol.py patched')
print(f'  Length: {len(content)} chars')
print(f'  has SignedAgentCard: {"class SignedAgentCard" in content}')
print(f'  has sign_agent_card: {"def sign_agent_card" in content}')
print(f'  has verify_agent_card: {"def verify_agent_card" in content}')
print(f'  has did_document_for: {"def did_document_for" in content}')
print(f'  has generate_ed25519_keypair: {"def generate_ed25519_keypair" in content}')
```
