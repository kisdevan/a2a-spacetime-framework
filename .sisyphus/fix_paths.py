"""
Move files from nested obsidian-vault/obsidian-vault/ to obsidian-vault/
and clean up. Also handle PAGE 8 (Home.md), PAGE 9 (rename 5계층→6계층), PAGE 10 (diagram).
"""
import sys
import shutil
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')

VAULT = Path(r"C:\Users\Admin\Documents\autoresearch\agent-ecosystem\obsidian-vault")
NESTED = VAULT / "obsidian-vault"

if not NESTED.exists():
    print("No nested directory found - nothing to move")
    sys.exit(0)

print(f"Moving files from {NESTED} → {VAULT}")
print("=" * 70)

moved = []
for src in NESTED.rglob('*'):
    if src.is_file():
        rel = src.relative_to(NESTED)
        dst = VAULT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        # If destination exists (Home.md, diagram), this is an UPDATE — overwrite
        if dst.exists():
            print(f"  [OVERWRITE] {rel}")
        else:
            print(f"  [NEW]       {rel}")
        shutil.move(str(src), str(dst))
        moved.append(rel)

# Remove the now-empty nested directory
shutil.rmtree(NESTED)
print("=" * 70)
print(f"Moved {len(moved)} files, removed nested directory")
print()

# Now handle the 5계층 스택 요약.md → 6계층 스택 요약.md rename
# (PAGE 9 already wrote 6계층 스택 요약.md, but old 5계층 스택 요약.md still exists)
old_summary = VAULT / "00-Home" / "5계층 스택 요약.md"
new_summary = VAULT / "00-Home" / "6계층 스택 요약.md"
if old_summary.exists() and new_summary.exists():
    print(f"Removing old {old_summary.name} (replaced by {new_summary.name})")
    old_summary.unlink()
elif old_summary.exists():
    print(f"Renaming {old_summary.name} → {new_summary.name}")
    old_summary.rename(new_summary)

# Final vault listing
print()
print("=== Final vault state ===")
for sub in ['01-Layers', '02-Academic-Foundations', '04-Pipelines', '00-Home']:
    d = VAULT / sub
    if d.exists():
        files = sorted([f.name for f in d.iterdir() if f.is_file()])
        print(f"  {sub}/ ({len(files)} files):")
        for f in files:
            print(f"    - {f}")
print(f"  root: Home.md = {(VAULT / 'Home.md').exists()}")
