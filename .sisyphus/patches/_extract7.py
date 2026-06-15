import re, sys
md = open(r"C:\Users\Admin\Documents\autoresearch\.sisyphus\patches\p0_3_test.py.md", encoding="utf-8").read()
bt = chr(96); fence = bt * 3
m = re.search(fence + "python\n(.+?)\n" + fence, md, re.DOTALL)
code = m.group(1)
exec(compile(code, "p0_3_test", "exec"))
