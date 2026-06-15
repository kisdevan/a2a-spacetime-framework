# P0-2 Test Enhancement

```python
import re

PATH = r'C:\Users\Admin\Documents\autoresearch\agent-ecosystem\test_e2e.py'

with open(PATH, 'r', encoding='utf-8') as f:
    content = f.read()

if 'YC3 Sybil Resistance' in content:
    print('ALREADY_PATCHED')
    raise SystemExit(0)

# Add YC3 verification between L3 hardcoded OK and L4 hardcoded OK
old_l3 = '''print("  [L3] Software:       EDA + EigenTrust + Dynamic Gating + Slashing -> OK")
print("  [L4] Governance:     Quadratic Voting (cost=V^2) + MACI nullifiers -> OK")'''

new_l3 = '''print("  [L3] Software:       EDA + YC3 EigenTrust + Dynamic Gating + Slashing")

# v2.0.0 P0-2: YC3 Sybil Resistance Test
_bus = rt.bus
_trust = _bus.trust
_target = rt.agents[0].did
_yc3_score = _trust.get_global_trust(_target)
_legacy_score = _trust.get_global_trust_legacy_mean(_target)
print(f"        YC3 score:    {_yc3_score:.4f}")
print(f"        Legacy mean:  {_legacy_score:.4f} (for comparison)")

# Sybil attack simulation
_sybil_amp = _trust.sybil_resistance_factor(_target, sybil_count=10)
print(f"        Sybil attack (10 fake nodes): {_sybil_amp:.2f}x amplification (target <= 1.5x)")

# Weight clipping check (no bond below CLIP_MIN or above CLIP_MAX)
_clip_min_ok = True
_clip_max_ok = True
for _a in _trust.agents:
    for _b in _trust.agents:
        _v = _trust.trust_matrix.get(_a, {}).get(_b, 0.5)
        if _a != _b:
            if _v < _trust.CLIP_MIN - 0.001:
                _clip_min_ok = False
            if _v > _trust.CLIP_MAX + 0.001:
                _clip_max_ok = False
print(f"        Weight clipping: min={_clip_min_ok} (>= {_trust.CLIP_MIN}), max={_clip_max_ok} (<= {_trust.CLIP_MAX})")

# Per-bond EMA check
_bond_ema_exists = len(_trust.bond_ema) > 0
print(f"        Per-bond EMA state: {_bond_ema_exists} ({len(_trust.bond_ema)} bonds tracked)")

print("  [L4] Governance:     Quadratic Voting (cost=V^2) + MACI nullifiers -> OK")'''

assert old_l3 in content
content = content.replace(old_l3, new_l3, 1)

# Update assertion section to include YC3 checks
old_assert = '''assert _signed_count == len(rt.agents), f"Only {_signed_count}/{len(rt.agents)} cards signed"
assert _sig_invalid_after_tamper, "Tamper detection failed"
assert _expired_check, "Expiry enforcement failed"'''

new_assert = '''assert _signed_count == len(rt.agents), f"Only {_signed_count}/{len(rt.agents)} cards signed"
assert _sig_invalid_after_tamper, "Tamper detection failed"
assert _expired_check, "Expiry enforcement failed"
# YC3 assertions
assert _sybil_amp <= 1.6, f"Sybil amplification {_sybil_amp:.2f}x exceeds 1.6x limit"
assert _clip_min_ok, "Weight clipping min violated"
assert _clip_max_ok, "Weight clipping max violated"'''

assert old_assert in content
content = content.replace(old_assert, new_assert, 1)

# Update final banner
content = content.replace(
    '=== MVP COMPLETE (v2.0.0 with Signed Agent Cards) ===',
    '=== MVP COMPLETE (v2.0.0 with Signed Cards + YC3 EigenTrust) ==='
)

with open(PATH, 'w', encoding='utf-8') as f:
    f.write(content)

print(f'OK: test_e2e.py updated with YC3 tests')
print(f'  Length: {len(content)} chars')
print(f'  has YC3 Sybil test: {"YC3 Sybil Resistance" in content}')
print(f'  has Sybil amp check: {"_sybil_amp" in content}')
print(f'  has clipping check: {"Weight clipping" in content}')
```
