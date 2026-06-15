import re, os, sys, runpy

md_path = r'C:\Users\Admin\Documents\autoresearch\.sisyphus\patches\p0_1_protocol.py.md'
py_path = r'C:\Users\Admin\Documents\autoresearch\.sisyphus\patches\_p0_1_protocol.py'

with open(md_path, 'r', encoding='utf-8') as f:
    md = f.read()

bt = chr(96)
fence = bt * 3
pattern = fence + 'python\n(.+?)\n' + fence
m = re.search(pattern, md, re.DOTALL)
if not m:
    print('ERROR: No python block found')
    sys.exit(1)

code = m.group(1)
with open(py_path, 'w', encoding='utf-8') as f:
    f.write(code)
print(f'Extracted {len(code)} chars to {py_path}')
exec(compile(code, py_path, 'exec'))
