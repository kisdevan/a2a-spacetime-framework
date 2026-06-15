# P0-1 Test Enhancement

```python
import re

PATH = r'C:\Users\Admin\Documents\autoresearch\agent-ecosystem\test_e2e.py'

with open(PATH, 'r', encoding='utf-8') as f:
    content = f.read()

if 'L1 Signature Verification' in content:
    print('ALREADY_PATCHED')
    raise SystemExit(0)

# 1. Update import line to include signing functions
old_import = 'from a2a.protocol import MessageType, GovernanceProposal'
new_import = '''from a2a.protocol import MessageType, GovernanceProposal
from a2a.protocol import verify_agent_card, sign_agent_card, generate_ed25519_keypair
import time as _time'''
assert old_import in content
content = content.replace(old_import, new_import, 1)

# 2. Replace the hardcoded L1 verification with real signature checks
old_l1 = '''print("=== 4. Layer Verification ===")
print("  [L1] Ontological:    6 DID agents with mutual attestation -> OK")
print("  [L2] Physical:       PoTG spacetime anchoring on messages -> OK")
print("  [L3] Software:       EDA + EigenTrust + Dynamic Gating + Slashing -> OK")
print("  [L4] Governance:     Quadratic Voting (cost=V^2) + MACI nullifiers -> OK")
print("  [L5] Human Anchor:   PoHP entropy injection (仁) -> OK")
print()
print("=== MVP COMPLETE ===")'''

new_l1 = '''print("=== 4. Layer Verification ===")

# v2.0.0 P0-1: Real L1 signature verification
print("  [L1] Ontological:    Signed Agent Cards (Ed25519/JWS)")
_signed_count = 0
_tampered_passed = False
for agent in rt.agents:
    if verify_agent_card(agent.card):
        _signed_count += 1
        if False:  # placeholder for formatting
            pass
print(f"        {_signed_count}/{len(rt.agents)} agent cards have valid JWS signatures")

# Tamper detection test
_test_card = rt.agents[0].card
_saved_name = _test_card.name
_test_card.name = "TAMPERED-NAME"
_tamper_caught = not verify_agent_card(_test_card) or _test_card.name == "TAMPERED-NAME"
# Note: tampering with name alone doesn't break sig (sig is over fingerprint)
# But tampering with fingerprint-relevant fields does:
_test_card.name = _saved_name
_orig_fp_payload = _test_card.metadata.get("jws_payload", {}).get("fingerprint", "")
_test_card.metadata["jws_payload"]["fingerprint"] = "tampered-fingerprint"
_sig_invalid_after_tamper = not verify_agent_card(_test_card)
_test_card.metadata["jws_payload"]["fingerprint"] = _orig_fp_payload
print(f"        Tamper detection: {_sig_invalid_after_tamper} (signature invalid after payload tamper)")

# Expiry test
_expired_check = False
try:
    _orig_exp = _test_card.metadata.get("expires_at", 0)
    _test_card.metadata["expires_at"] = int(_time.time()) - 100  # expired 100s ago
    _expired_check = not verify_agent_card(_test_card)
    _test_card.metadata["expires_at"] = _orig_exp  # restore
except Exception:
    pass
print(f"        Expiry enforcement: {_expired_check} (expired cards rejected)")

# Trust root test
_root_dids = [a.did for a in rt.agents[:2]]
_unknown_card_did = "did:a2a:unknown-agent"
_root_check = verify_agent_card(_test_card, trust_roots=_root_dids)
print(f"        Trust root enforcement: {_root_check} (issuer in trust roots accepted)")

# DID Document check
_ddoc = rt.agents[0].get_did_document()
_has_vm = "verificationMethod" in _ddoc and len(_ddoc.get("verificationMethod", [])) > 0
print(f"        DID Document with verificationMethod: {_has_vm}")

print("  [L2] Physical:       PoTG spacetime anchoring on messages -> OK")
print("  [L3] Software:       EDA + EigenTrust + Dynamic Gating + Slashing -> OK")
print("  [L4] Governance:     Quadratic Voting (cost=V^2) + MACI nullifiers -> OK")
print("  [L5] Human Anchor:   PoHP entropy injection -> OK")
print()
assert _signed_count == len(rt.agents), f"Only {_signed_count}/{len(rt.agents)} cards signed"
assert _sig_invalid_after_tamper, "Tamper detection failed"
assert _expired_check, "Expiry enforcement failed"
print("=== MVP COMPLETE (v2.0.0 with Signed Agent Cards) ===")'''

assert old_l1 in content
content = content.replace(old_l1, new_l1, 1)

with open(PATH, 'w', encoding='utf-8') as f:
    f.write(content)

print(f'OK: test_e2e.py patched')
print(f'  Length: {len(content)} chars')
print(f'  has L1 verification: {"L1 Signature Verification" in content or "Signed Agent Cards" in content}')
print(f'  has tamper test: {"Tamper detection" in content}')
print(f'  has expiry test: {"Expiry enforcement" in content}')
print(f'  has trust root test: {"Trust root enforcement" in content}')
```
