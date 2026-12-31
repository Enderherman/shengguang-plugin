# -*- coding: utf-8 -*-
"""杀戮尖塔分简单房、困难房（12-30）。python -X utf8 apply.py <surv1 的 plugins 目录> [--write]
北房、西房简单（每点 1 只，一间 4 只），南房、东房困难（每点 2 只，一间 8 只）。这里只改门口悬浮字，写完执行 decentholograms reload；
有一处和预期不一样就一个文件都不写。只数用 cmds.txt 的 mm s set 改（直接改 Spawners 文件没用，mm reload 会用内存盖回去）。"""
import os, re, sys
root, out, bad = sys.argv[1], {}, []
MAX = {'n': 1, 'w': 1, 's': 2, 'e': 2}
SIGN = {'n': '▲', 's': '▼', 'e': '▶', 'w': '◀'}
NAME = {'n': '北', 's': '南', 'e': '东', 'w': '西'}
def rd(p): return open(os.path.join(root, p), encoding='utf-8', newline='').read()
for n in range(1, 11):
    for r in 'nsew':
        p = f'DecentHolograms/holograms/shuaguai_ta{n}_{r}.yml'
        t = rd(p); easy = MAX[r] == 1
        tag = '&a&l简单房 &7同时最多 &f4 &7只怪' if easy else '&c&l困难房 &7同时最多 &f8 &7只怪'
        m = re.findall(rf"(?m)^  - content: '&\w&l{SIGN[r]} {NAME[r]}房 {SIGN[r]}'\r?\n", t)
        if len(m) != 1 or '简单房' in t or '困难房' in t: bad.append(p); continue
        nl = '\r\n' if '\r\n' in m[0] else '\n'
        out[p] = t.replace(m[0], m[0] + f"  - content: '{tag}'{nl}")
if bad: sys.exit('和预期不一样，没写：' + '、'.join(bad))
ch = [p for p in out if out[p] != rd(p)]
print('要改', len(ch), '个悬浮字文件')
if '--write' in sys.argv:
    for p in ch:
        with open(os.path.join(root, p), 'w', encoding='utf-8', newline='') as h: h.write(out[p])
    print('已写')
