"""生存一区玩法平衡第三批：种地珍品、作物王、农书、珍馐。

python -X utf8 -I apply.py <plugins 目录> [--write 备份目录]     要 PyYAML
旧内容对不上就整个停下，什么都不写。重启后生效。要和 SG-Taoyuan 1.3.0 一起放。
线上 SG-Taoyuan config.yml 有补出力的 credit-fix，不能整份覆盖，这里只插入新段。
"""
import os
import re
import shutil
import sys

import yaml

P = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = '2026-12-29-zhongdi.yml'
ITEMS = ('MythicMobs', 'Items', 'shengguang_cai.yml')
TITLE = """  shennong:
    display: "&a&l[神农]"
    how: "生存一区农书集齐 18 种珍品和作物王（/nongshu）"
"""
MENU = """  nongshu:
    slot: 52
    item:
      material: WRITABLE_BOOK
      name: "&a&l种地 · 农书"
      lore:
        - "&f亲手收成熟的庄稼，偶尔会收到珍品"
        - "&f极少数时候会收到作物王，每周比谁的最重"
        - "&f珍品能卖钱，也能在桃源食肆做珍馐"
        - "&718 种集齐送称号「神农」"
        - ""
        - "&e点击打开 &f(/nongshu)"
    actions:
      - type: close
      - type: player-command
        commands:
          - "nongshu"
"""


def stop(why):
    sys.exit('停下，什么都没改：' + why)


def here(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return f.read()


def read(*rel):
    with open(os.path.join(P, *rel), encoding='utf-8', newline='') as f:
        raw = f.read()
    return raw.replace('\r\n', '\n'), '\r\n' if '\r\n' in raw else '\n'


def one(text, pattern, repl, what):
    new, n = re.subn(pattern, lambda m: repl(m) if callable(repl) else repl, text, flags=re.M)
    if n != 1:
        stop('%s 匹配到 %d 处' % (what, n))
    return new


def done(rel, text, nl, want):
    if yaml.safe_load(text) != want:
        stop('/'.join(rel) + ' 改完对不上')
    return rel, text.replace('\n', nl)


def taoyuan():
    rel = ('SG-Taoyuan', 'config.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    if 'crops' in want or 'wugu' in want['dishes'] or want['kitchen']['order-multiplier'] != 3:
        stop('SG-Taoyuan 已经改过，或订单倍数不是 3')
    crops, dishes = here('crops_add.yml'), here('dishes_add.yml')
    t = one(t, r'^  order-multiplier: 3\b', '  order-multiplier: 4.8', '订单倍数')
    t = one(t, r'^  week-goal: ', lambda m: '  fine-per-week: 2              # 每周几张珍馐订单，每人每张交一次\n'
            '  fine-multiplier: 15           # 珍馐订单给的钱 = value × 这个数\n' + m[0], 'week-goal')
    t = one(t, r'^# -+ 酒坊 -+$', lambda m: crops + '\n' + m[0], '酒坊标题')
    t = one(t, r'\n\n(# -+ 共建菜单 -+)$', lambda m: '\n' + dishes + '\n' + m[1], '共建菜单标题')
    want['kitchen'].update({'order-multiplier': 4.8, 'fine-per-week': 2, 'fine-multiplier': 15})
    want.update(yaml.safe_load(crops))
    want['dishes'].update(yaml.safe_load(dishes))
    return done(rel, t, nl, want)


def recycle():
    rel = ('SG-Shop', 'recycle.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    add = here('recycle_add.yml')
    new = yaml.safe_load(add)
    if list(want)[-1] != 'groups' or set(new) & set(want['groups']) or 'farm' not in want['categories']:
        stop('recycle.yml 和预想的不一样')
    want['groups'].update(new)
    return done(rel, t.rstrip('\n') + '\n' + add, nl, want)


def title():
    rel = ('SG-Title', 'config.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    if 'shennong' in want['titles']:
        stop('已经有称号 shennong')
    want['titles'].update(yaml.safe_load(TITLE))
    return done(rel, one(t, r'^  bowu:$', lambda m: TITLE + m[0], '称号'), nl, want)


def menu():
    rel = ('zMenu', 'inventories', 'caidan.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    items = want['items']
    back = items['background']['slots']
    if 'nongshu' in items or 52 not in back:
        stop('主菜单 52 号格不是背景')
    left = [s for s in back if s != 52]
    t = one(t, r'^(  background:\n    slots: )\[.*\]$', lambda m: m[1] + '[' + ','.join(map(str, left)) + ']', '背景格子')
    t = one(t, r'^  yutu:$', lambda m: MENU + m[0], '鱼类图鉴按钮')
    items['background']['slots'] = left
    items.update(yaml.safe_load(MENU))
    used = [s for i in items.values() for s in (i.get('slots') or [i['slot']])]
    if len(used) != len(set(used)):
        stop('主菜单有两个按钮占了同一格')
    return done(rel, t, nl, want)


if os.path.exists(os.path.join(P, *ITEMS)):
    stop('MythicMobs 里已经有 shengguang_cai.yml')
files = [taoyuan(), recycle(), title(), menu()]
print('检查通过，要改 %d 个文件：%s；新放 %s' % (len(files), '，'.join('/'.join(r) for r, _ in files), '/'.join(ITEMS)))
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
shutil.copyfile(os.path.join(HERE, 'plugins', *ITEMS), os.path.join(P, *ITEMS))
ups = os.path.join(P, 'SG-Gengxin', 'updates')
if os.path.isdir(ups):
    shutil.copyfile(os.path.join(HERE, 'updates', LOG), os.path.join(ups, LOG))
print('已写入，备份在', WRITE)
