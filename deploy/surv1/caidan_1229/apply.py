"""主菜单收拾（用户 2026-12-29 12:58 同意）：农书搬进 /renwu 活动行 42 号格，战斗天赋并进「我的技能」右键，主菜单 46、52 恢复灰玻璃。

python -X utf8 -I apply.py <plugins 目录> [--write 备份目录]     要 PyYAML
对不上就停下，什么都不写。写完控制台 zm reload、sgquest reload；更新日志等下次重启，不要 sggengxin reload。
"""
import os
import re
import shutil
import sys

import yaml

P = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = '2026-12-29-caidan.yml'
HINT = '&e左键看技能，右键点战斗天赋'
CLICK = """    click-requirement:
      left:
        clicks:
          - LEFT
          - SHIFT_LEFT
        requirements: []
        success:
          - type: close
          - type: player-command
            commands:
              - "skills"
      right:
        clicks:
          - RIGHT
          - SHIFT_RIGHT
        requirements: []
        success:
          - type: close
          - type: player-command
            commands:
              - "tianfu"
"""
LINK = """    nongshu:
      slot: 42
      icon: WHEAT
      name: "&a&l农书"
      lore:
      - "&f亲手收成熟的庄稼，偶尔会收到珍品"
      - "&f极少数时候会收到作物王，每周比谁的最重"
      - "&f珍品能卖钱，也能在桃源食肆做珍馐"
      - "&718 种集齐送称号「神农」"
      - ""
      - "&e点击打开 &f(/nongshu)"
      command: "nongshu"
"""


def stop(why):
    sys.exit('停下，什么都没改：' + why)


def read(*rel):
    with open(os.path.join(P, *rel), encoding='utf-8', newline='') as f:
        raw = f.read()
    return raw.replace('\r\n', '\n'), '\r\n' if '\r\n' in raw else '\n'


def block(t, key):
    m = re.search(r'(?m)^  %s:\n(?:(?:    .*)?\n)+' % key, t)
    if not m:
        stop('找不到按钮 ' + key)
    return m


def menu():
    rel = ('zMenu', 'inventories', 'caidan.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    items = want['items']
    sk = items['skills']
    if items.get('tianfu', {}).get('slot') != 46 or items.get('nongshu', {}).get('slot') != 52 or set(sk) != {'slot', 'item', 'actions'} \
            or [a.get('commands') for a in sk['actions']] != [None, ['skills']]:
        stop('主菜单和预想的不一样')
    for k in ('tianfu', 'nongshu'):
        m = block(t, k)
        t = t[:m.start()] + t[m.end():]
        del items[k]
    m = block(t, 'skills')
    s, n = re.subn(r'(?ms)^    actions:\n.*\Z', lambda _: CLICK, m[0])
    lore = list(sk['item'].get('lore') or [])
    last = re.findall(r'(?m)^( +)- .*\n', s[:s.index('    click-requirement:')])
    if n != 1 or not lore or not last:
        stop('「我的技能」的写法和预想的不一样')
    head, tail = s.split('    click-requirement:', 1)
    lines = head.rstrip('\n').split('\n')
    at = max(i for i, x in enumerate(lines) if re.match(r' +- ', x))
    new = '%s- "%s"' % (last[-1], HINT)
    if '点击' in lore[-1]:
        lines[at] = new
        lore[-1] = HINT
    else:
        lines.insert(at + 1, new)
        lore.append(HINT)
    t = t[:m.start()] + '\n'.join(lines) + '\n    click-requirement:' + tail + t[m.end():]
    back = sorted(items['background']['slots'] + [46, 52])
    t, n = re.subn(r'(?m)^(  background:\n    slots: )\[.*\]$', lambda x: x[1] + '[' + ','.join(map(str, back)) + ']', t)
    if n != 1:
        stop('背景格子')
    items['background']['slots'] = back
    sk['item']['lore'] = lore
    del sk['actions']
    sk.update(yaml.safe_load(CLICK))
    used = [s for i in items.values() for s in (i.get('slots') or [i['slot']])]
    if yaml.safe_load(t) != want or len(used) != len(set(used)):
        stop('主菜单改完对不上')
    return rel, t.replace('\n', nl)


def quest():
    rel = ('SG-Quest', 'config.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    links = want['gui']['links']
    if 'nongshu' in links or any(v['slot'] == 42 for v in links.values()):
        stop('任务界面 42 号格已经有东西')
    t, n = re.subn(r'(?m)^  links:$', lambda m: m[0] + '\n' + LINK.rstrip('\n'), t)
    links.update(yaml.safe_load(LINK))
    if n != 1 or yaml.safe_load(t) != want:
        stop('SG-Quest config.yml 改完对不上')
    return rel, t.replace('\n', nl)


files = [menu(), quest()]
print('检查通过，要改：' + '，'.join('/'.join(r) for r, _ in files))
if WRITE is None:
    sys.exit()
for rel, _ in files:
    if os.path.exists(os.path.join(WRITE, *rel)):
        stop('备份已经存在，像是写过一次了')
for rel, _ in files:
    dst = os.path.join(WRITE, *rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(os.path.join(P, *rel), dst)
for rel, text in files:
    f = os.path.join(P, *rel)
    with open(f + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
    os.replace(f + '.tmp', f)
shutil.copyfile(os.path.join(HERE, 'updates', LOG), os.path.join(P, 'SG-Gengxin', 'updates', LOG))
print('已写入，备份在', WRITE)
