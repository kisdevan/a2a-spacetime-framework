"""
Verify wiki link integrity: find all [[link]] references and check if targets exist.
"""
import re
import sys
from pathlib import Path
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

VAULT = Path(r"C:\Users\Admin\Documents\autoresearch\agent-ecosystem\obsidian-vault")

# Collect all markdown files and their names (without extension)
all_files = {}
for md in VAULT.rglob('*.md'):
    name = md.stem  # filename without .md
    all_files[name.lower()] = md
    all_files[md.name.lower()] = md  # also allow full filename match

# Extract [[links]] from each file
link_pattern = re.compile(r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]')

references = defaultdict(list)  # target -> [(source_file, line_num)]
broken = []

for md in VAULT.rglob('*.md'):
    try:
        content = md.read_text(encoding='utf-8')
    except Exception as e:
        continue
    for i, line in enumerate(content.split('\n'), 1):
        for m in link_pattern.finditer(line):
            target = m.group(1).strip()
            # Try to resolve
            target_key = target.lower().replace('.md', '')
            if target_key in all_files:
                references[target].append((md.name, i))
            else:
                # Check partial matches (path suffix)
                found = False
                for fname, fpath in all_files.items():
                    if fname.endswith(target_key) or target_key.endswith(fname.replace('.md','')):
                        found = True
                        break
                if not found:
                    broken.append((md.name, i, target))

print("=" * 70)
print("WIKI LINK INTEGRITY REPORT")
print("=" * 70)
print(f"Total markdown files: {len(list(VAULT.rglob('*.md')))}")
print(f"Total unique link targets: {len(references)}")
print(f"Broken links: {len(broken)}")
print()

if broken:
    print("--- BROKEN LINKS (target file does not exist) ---")
    for src, line, target in broken[:30]:
        print(f"  {src}:{line}  [[{target}]]")
    if len(broken) > 30:
        print(f"  ... and {len(broken) - 30} more")
else:
    print("[OK] All [[wiki links]] resolve to existing files")
print()

# Show most-referenced targets
print("--- TOP 10 MOST-REFERENCED PAGES ---")
sorted_refs = sorted(references.items(), key=lambda x: -len(x[1]))
for target, refs in sorted_refs[:10]:
    print(f"  {len(refs):3d} refs: [[{target}]]")
