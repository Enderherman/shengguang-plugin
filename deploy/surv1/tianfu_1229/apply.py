"""生存一区玩法平衡第四批：战斗天赋 /tianfu。要先放过第三批（zhongdi_1229）。

python -X utf8 -I apply.py <plugins 目录> [--write 备份目录]     要 PyYAML
主菜单 46 号格加按钮，新放 SG-RPG\\talents.yml 和更新日志。对不上就停下，什么都不写。重启后生效。
"""
import os
import re
import shutil
import sys

import yaml

P = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = '2026-12-29-tianfu.yml'
REL = ('zMenu', 'inventories', 'caidan.yml')
MENU = """  tianfu:
    slot: 46
    item:
      material: NETHER_STAR
      name: "&6&l战斗天赋"
      lore:
        - "&f战斗技能每 5 级得 1 点，最多 20 点"
        - "&f剑、重兵、盾、弓弩四个分支，挑着点"
        - "&7只对怪物有用，花 10,000 金币能洗点"
        - ""
        - "&e点击打开 &f(/tianfu)"
    actions:
      - type: close
      - type: player-command
        commands:
          - "tianfu"
"""


def stop(why):
    sys.exit('停下，什么都没改：' + why)


src = os.path.join(P, *REL)
raw = open(src, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in raw else '\n'
t = raw.replace('\r\n', '\n')
want = yaml.safe_load(t)
items = want['items']
back = items['background']['slots']
talents = os.path.join(P, 'SG-RPG', 'talents.yml')
if 'nongshu' not in items:
    stop('第三批还没放')
if 'tianfu' in items or 46 not in back or os.path.exists(talents):
    stop('46 号格不是背景，或已经放过')
left = [s for s in back if s != 46]
t, a = re.subn(r'(?m)^(  background:\n    slots: )\[.*\]$', lambda m: m[1] + '[' + ','.join(map(str, left)) + ']', t)
t, b = re.subn(r'(?m)^  nongshu:$', lambda m: MENU + m[0], t)
items['background']['slots'] = left
items.update(yaml.safe_load(MENU))
used = [s for i in items.values() for s in (i.get('slots') or [i['slot']])]
if (a, b) != (1, 1) or yaml.safe_load(t) != want or len(used) != len(set(used)):
    stop('主菜单改完对不上')
print('检查通过：主菜单 46 号格加战斗天赋，新放 SG-RPG/talents.yml')
if WRITE is None:
    sys.exit()
dst = os.path.join(WRITE, *REL)
if os.path.exists(dst):
    stop('备份已经存在，像是写过一次了')
os.makedirs(os.path.dirname(dst), exist_ok=True)
shutil.copy2(src, dst)
with open(src + '.tmp', 'w', encoding='utf-8', newline='') as f:
    f.write(t.replace('\n', nl))
os.replace(src + '.tmp', src)
shutil.copyfile(os.path.join(HERE, 'talents.yml'), talents)
ups = os.path.join(P, 'SG-Gengxin', 'updates')
if os.path.isdir(ups):
    shutil.copyfile(os.path.join(HERE, 'updates', LOG), os.path.join(ups, LOG))
print('已写入，备份在', WRITE)
