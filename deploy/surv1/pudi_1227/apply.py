"""生存一区：跑步铺地 /pudi（SG-Zhuangxiu 1.1.0）；系统商店「生物」和「功能与增益」换位置。
用法：python -X utf8 -I apply.py <dev 目录> [--write]，要用装了 PyYAML 的 Python。对不上就不改，写前备份。
写完控制台 sgshop reload，商店顺序马上生效；铺地和主菜单说明等重启一起生效，之前不要 zm reload。"""
import filecmp
import glob
import hashlib
import os
import re
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = sys.argv[1]
P = os.path.join(DEV, 'surv1', 'plugins')
JAR = os.path.join(HERE, 'bin', 'SG-Zhuangxiu-1.1.0.jar')
LOG = os.path.join(HERE, 'updates', '2026-12-27-pudi.yml')
OLD = '6e7b3f0858e9e973f3597af97eef10e81f83cb9d9faa40ca5865a6bbbc046aa7'
PAVE = '''# 跑步铺地 /pudi：疾跑时把手里的方块铺到脚下空的地方。open-price 开一次的价，block-price 每块的手续费，ahead 往前多铺几格
pave:
  enabled: true
  open-price: 100
  block-price: 0.5
  ahead: 2
'''
texts, copies = [], []


def edit(path, change, check):
    raw = open(path, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    text = raw.replace('\r\n', '\n')
    new = change(text)
    if new == text or not check(yaml.safe_load(text), yaml.safe_load(new)):
        sys.exit(path + ' 对不上，停下')
    texts.append((path, new.replace('\n', nl)))


def order(text):
    """两个分类在文件里紧挨着：功能在前、生物在后，整段对调。"""
    m = re.search(r'(?ms)^  tools:\n.*?(?=^  mobs:\n)', text)
    if not m:
        sys.exit('shop.yml 里两个分类不挨着，停下')
    rest = text[m.end():]
    n = re.search(r'(?m)^(?!   |  mobs:|\s*#|\s*$)', rest)
    end = n.start() if n else len(rest)
    mobs = rest[:end]
    return text[:m.start()] + mobs + ('' if mobs.endswith('\n') else '\n') + m.group() + rest[end:]


def same_shop(a, b):
    ka, kb = list(a['categories']), list(b['categories'])
    i, j = ka.index('tools'), ka.index('mobs')
    ka[i], ka[j] = ka[j], ka[i]
    return a == b and ka == kb and kb[-1] == 'tools'


def menu(a, b):
    i = next(k for k, v in a['items'].items() if v.get('slot') == 34)
    a['items'][i]['item']['lore'].insert(3, LINE)
    return a == b


LINE = '&d跑步铺地&f：&e/pudi &f开关，疾跑时自动铺脚下空的地方，100 金币一次，每块 0.5'
STAND = '        - "&b盔甲架&f：蹲下空手右键，摆姿势、装手臂、隐身、缩小、挪位置"\n'
jars = glob.glob(os.path.join(P, 'SG-Zhuangxiu*.jar'))
if len(jars) != 1 or hashlib.sha256(open(jars[0], 'rb').read()).hexdigest() != OLD:
    sys.exit('线上的 SG-Zhuangxiu 不是 1.0.3，停下')
for src, dst in ((JAR, os.path.join(P, 'update', os.path.basename(jars[0]))), (LOG, os.path.join(P, 'SG-Gengxin', 'updates', os.path.basename(LOG)))):
    if os.path.exists(dst):
        sys.exit(dst + ' 已经存在，停下')
    copies.append((src, dst))
edit(os.path.join(P, 'SG-Shop', 'shop.yml'), order, same_shop)
edit(os.path.join(P, 'SG-Zhuangxiu', 'config.yml'), lambda t: t.rstrip('\n') + '\n' + PAVE,
     lambda a, b: 'pave' not in a and b == dict(a, **yaml.safe_load(PAVE)))
edit(os.path.join(P, 'zMenu', 'inventories', 'caidan.yml'), lambda t: t.replace(STAND, STAND + '        - "' + LINE + '"\n', 1) if t.count(STAND) == 1 else t, menu)

print('检查通过，要改：', *[f for f, _ in texts], '要放：', *[d for _, d in copies], sep='\n  ')
if '--write' not in sys.argv:
    sys.exit()
bak = os.path.join(DEV, '_build', 'pudi_1227', 'bak')
for f in [f for f, _ in texts] + jars:
    to = os.path.join(bak, os.path.relpath(f, DEV))
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copy2(f, to)
for f, text in texts:
    with open(f + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
    os.replace(f + '.tmp', f)
for src, dst in copies:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    if not filecmp.cmp(src, dst, shallow=False):
        sys.exit(dst + ' 复制不完整')
print('已写入，备份在', bak)
