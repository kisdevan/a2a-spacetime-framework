"""
Extract wiki pages — bulletproof version with verification.
Uses explicit UTF-8 everywhere and verifies each write.
"""
import re
import sys
import os
from pathlib import Path

# Force UTF-8 mode
sys.stdout.reconfigure(encoding='utf-8')

PLAN = Path(r"C:\Users\Admin\Documents\autoresearch\.sisyphus\plans\agent-family-wiki.md")
VAULT = Path(r"C:\Users\Admin\Documents\autoresearch\agent-ecosystem\obsidian-vault")

text = PLAN.read_text(encoding='utf-8')

pattern = re.compile(
    r'^## === PAGE (\d+): (.+?) ===\s*\n(.*?)^## === END PAGE \1 ===',
    re.MULTILINE | re.DOTALL
)

results = []
for m in pattern.finditer(text):
    num = m.group(1)
    rel_path = m.group(2).strip()
    # Strip parenthetical annotations
    rel_clean = re.split(r'\s*\(', rel_path)[0].strip()
    # Normalize forward slashes to OS separator
    rel_clean = rel_clean.replace('/', os.sep).replace('\\', os.sep)
    block = m.group(3)

    # Strip leading ```markdown\n
    start = block.find('```markdown\n')
    if start == -1:
        results.append((num, rel_clean, "NO_OPENING_FENCE", 0, 0))
        continue
    content_start = start + len('```markdown\n')

    rest = block[content_start:].rstrip()
    if not rest.endswith('```'):
        results.append((num, rel_clean, "NO_CLOSING_FENCE", 0, 0))
        continue
    content = rest[:-3].rstrip() + '\n'

    # Build absolute path
    target = VAULT / rel_clean
    target.parent.mkdir(parents=True, exist_ok=True)

    # Write with explicit UTF-8 BOM-less
    try:
        with open(target, 'w', encoding='utf-8', newline='\n') as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
    except Exception as e:
        results.append((num, rel_clean, f"WRITE_ERROR: {e}", 0, 0))
        continue

    # Verify by re-reading
    if not target.exists():
        results.append((num, rel_clean, "FILE_NOT_FOUND_AFTER_WRITE", 0, 0))
        continue
    verify = target.read_text(encoding='utf-8')
    if len(verify) < len(content) * 0.9:
        results.append((num, rel_clean, "VERIFY_SHORT", verify.count('\n')+1, len(verify)/1024))
        continue

    line_count = content.count('\n') + 1
    size_kb = target.stat().st_size / 1024
    results.append((num, rel_clean, "OK", line_count, size_kb))

print("=" * 80)
print(f"  Extracted {len(results)} wiki pages")
print("=" * 80)
for num, path, status, lines, kb in results:
    marker = "[OK]" if status == "OK" else "[FAIL]"
    short_path = path if len(path) < 56 else path[:53] + "..."
    print(f"  {marker} P{num:>2}: {short_path:<56} {status:<20} ({lines:>4}L, {kb:>5.1f}KB)")
print("=" * 80)
ok = sum(1 for r in results if r[2] == "OK")
print(f"  Success: {ok}/{len(results)}")

# Final verification: list all files in vault
print("\n=== Final vault listing ===")
for sub in ['01-Layers', '02-Academic-Foundations', '04-Pipelines', '00-Home']:
    d = VAULT / sub
    if d.exists():
        files = sorted([f.name for f in d.iterdir() if f.is_file()])
        print(f"  {sub}/: {len(files)} files")
        for f in files:
            print(f"    - {f}")
print(f"  root: Home.md exists = {(VAULT / 'Home.md').exists()}")
