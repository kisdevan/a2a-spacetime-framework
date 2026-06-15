# P0-3 Test Enhancement

```python
import re

PATH = r'C:\Users\Admin\Documents\autoresearch\agent-ecosystem\test_e2e.py'

with open(PATH, 'r', encoding='utf-8') as f:
    content = f.read()

if 'CO-QF matching breakdown' in content:
    print('ALREADY_PATCHED')
    raise SystemExit(0)

# Extend the governance section to show CO-QF
old_gov = '''tally = gov.tally_proposal(prop_id)
print(f"  Tally: for={tally['total_for']:.1f} against={tally['total_against']:.1f} passed={tally['passed']}")
print(f"  Unique voters: {tally['unique_voters']}")
print(f"  Credits spent: {tally['total_credits_spent']}")'''

new_gov = '''tally = gov.tally_proposal(prop_id)
print(f"  QV tally:    for={tally['total_for']:.1f} against={tally['total_against']:.1f} passed={tally['passed']}")
print(f"  Unique voters: {tally['unique_voters']}")
print(f"  Credits spent: {tally['total_credits_spent']}")

# v2.0.0 P0-3: CO-QF matching breakdown
_coqf_match_for = tally.get("coqf_matching_for", 0.0)
_coqf_match_against = tally.get("coqf_matching_against", 0.0)
_coqf_net = tally.get("coqf_net", 0.0)
_coqf_passed = tally.get("coqf_passed", tally["passed"])
_pairs_for = len(tally.get("coqf_contributor_pairs_for", []))
print(f"  CO-QF matching: for={_coqf_match_for:.3f} against={_coqf_match_against:.3f}")
print(f"  CO-QF net:      {_coqf_net:.3f} (passed={_coqf_passed})")
print(f"  Pairs sampled:  {_pairs_for} (Gitcoin-style pairwise weighting)")

# Compare: legacy QV
_legacy = gov.tally_legacy_qv(prop_id)
print(f"  Legacy QV net:  {_legacy['total_for'] - _legacy['total_against']:.3f}")
print(f"  CO-QF vs QV:    {_coqf_net - (_legacy['total_for'] - _legacy['total_against']):+.3f} (CO-QF adds community-bond bonus)")'''

assert old_gov in content
content = content.replace(old_gov, new_gov, 1)

# Update L4 banner to show CO-QF
content = content.replace(
    'print("  [L4] Governance:     Quadratic Voting (cost=V^2) + MACI nullifiers -> OK")',
    'print("  [L4] Governance:     CO-QF (Gitcoin-style) + MACI nullifiers -> OK")'
)

# Update final banner
content = content.replace(
    '=== MVP COMPLETE (v2.0.0 with Signed Cards + YC3 EigenTrust) ===',
    '=== MVP COMPLETE (v2.0.0 Plurality P0: Signed Cards + YC3 + CO-QF) ==='
)

# Add CO-QF assertion
old_assert = '''# YC3 assertions
assert _sybil_amp <= 1.6, f"Sybil amplification {_sybil_amp:.2f}x exceeds 1.6x limit"
assert _clip_min_ok, "Weight clipping min violated"
assert _clip_max_ok, "Weight clipping max violated"'''

new_assert = '''# YC3 assertions
assert _sybil_amp <= 1.6, f"Sybil amplification {_sybil_amp:.2f}x exceeds 1.6x limit"
assert _clip_min_ok, "Weight clipping min violated"
assert _clip_max_ok, "Weight clipping max violated"
# CO-QF assertions
assert _coqf_match_for > 0, f"CO-QF matching pool empty: {_coqf_match_for}"
assert _coqf_passed == tally["passed"], "CO-QF and QV disagree on result"
assert _pairs_for > 0, "CO-QF produced no contributor pairs"'''

assert old_assert in content
content = content.replace(old_assert, new_assert, 1)

with open(PATH, 'w', encoding='utf-8') as f:
    f.write(content)

print(f'OK: test_e2e.py updated with CO-QF breakdown')
print(f'  Length: {len(content)} chars')
print(f'  has CO-QF breakdown: {"CO-QF matching breakdown" in content}')
print(f'  has pairs check: {"coqf_contributor_pairs_for" in content}')
```
