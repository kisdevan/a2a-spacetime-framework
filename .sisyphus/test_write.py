from pathlib import Path
test = Path(r'C:\Users\Admin\Documents\autoresearch\agent-ecosystem\obsidian-vault\test-write.txt')
test.write_text('hello from python', encoding='utf-8')
print(f'Write returned, exists: {test.exists()}')
print(f'Read back: {test.read_text(encoding="utf-8")!r}')
