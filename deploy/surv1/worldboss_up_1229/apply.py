# -*- coding: utf-8 -*-
"""世界 BOSS 难度上调（12-29）。python -X utf8 apply.py <surv1 的 plugins 目录> [--write]
只换 SG-PvE/bosses.yml 里 SG_World_DuoLuo 一段；这段和 boss_old.yml 不一样就不写。
只改数值，SG-PvE 1.4.2 以后都能用；重启或 sgpve reload 生效（reload 前先确认场上没有任何首领）。"""
import os, sys
root, here = sys.argv[1], os.path.dirname(os.path.abspath(__file__))
raw = open(os.path.join(root, 'SG-PvE', 'bosses.yml'), encoding='utf-8', newline='').read()
crlf, t = '\r\n' in raw, raw.replace('\r\n', '\n')
rd = lambda n: open(os.path.join(here, n), encoding='utf-8').read().rstrip('\n') + '\n'
old, new = rd('boss_old.yml'), rd('boss.yml')
t = t.rstrip('\n') + '\n'
if t.count(old) != 1:
    sys.exit('世界首领一段和预期不一样，没写')
t = t.replace(old, new)
print('对，换掉世界首领一段', old.count('\n'), '行 →', new.count('\n'), '行')
if '--write' in sys.argv:
    with open(os.path.join(root, 'SG-PvE', 'bosses.yml'), 'w', encoding='utf-8', newline='') as h:
        h.write(t.replace('\n', '\r\n') if crlf else t)
    print('已写')
