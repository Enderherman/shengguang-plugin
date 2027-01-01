# -*- coding: utf-8 -*-
"""主菜单「杀戮尖塔」加一句难度介绍。python -X utf8 apply.py <plugins 目录> [--write]，写完 zm reload。"""
import os, sys
p = os.path.join(sys.argv[1], 'zMenu', 'inventories', 'caidan.yml')
t = open(p, encoding='utf-8', newline='').read()
a = '        - "&f10 层，越往上怪越强、掉落越值钱"\n'
b = '        - "&f每层&a北、西房简单，最多 4 只怪&f；&c南、东房困难，最多 8 只"\n'
if t.count(a) != 1 or b in t: sys.exit('和预期不一样，没写')
t = t.replace(a, a + b)
if '--write' in sys.argv:
    open(p, 'w', encoding='utf-8', newline='').write(t); print('已写')
else: print('可以写')
