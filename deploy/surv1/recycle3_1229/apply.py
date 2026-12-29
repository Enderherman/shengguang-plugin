"""回收价（用户 2026-12-29 14:00 点卡片「都按建议改」）：幽匿催发体 100→60、尖啸体 168→100、沉重核心 400→800、旋风棒 8→15、陶片 50→80，唱片 Bounce 从稀有唱片拆出来单独 30。

python -X utf8 -I apply.py <plugins 目录> [--write 备份目录]     要 PyYAML
对不上就停下。写完控制台 sgshop reload。
"""
import os
import re
import shutil
import sys

import yaml

P = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = '2026-12-29-huishou3.yml'
PRICES = {'sculk_catalyst': (100, 60), 'sculk_shrieker': (168, 100), 'heavy_core': (400, 800), 'breeze_rod': (8, 15), 'pottery_sherds': (50, 80)}
BOUNCE = {'name': '唱片 Bounce', 'category': 'mob', 'unit': 1, 'price': 30, 'quota': 640, 'decay': False, 'icon': 'MUSIC_DISC_BOUNCE', 'materials': {'MUSIC_DISC_BOUNCE': 1}}
f = os.path.join(P, 'SG-Shop', 'recycle.yml')
t = open(f, encoding='utf-8', newline='').read()
want = yaml.safe_load(t)
for k, (a, b) in PRICES.items():
    t, n = re.subn(r'(?m)^(  %s:\r?\n(?:    [^\r\n]*\r?\n)*?    price: )%d(?=\r?\n)' % (k, a), r'\g<1>%d' % b, t)
    if n != 1:
        sys.exit('停下，什么都没改：%s 现价不是 %d' % (k, a))
    want['groups'][k]['price'] = b
if 'disc_bounce' in want['groups'] or 'MUSIC_DISC_BOUNCE' not in want['groups']['rare_discs']['materials']:
    sys.exit('停下，什么都没改：唱片 Bounce 不在稀有唱片里')
nl = '\r\n' if '\r\n' in t else '\n'
t, n = re.subn(r'(?m)^      MUSIC_DISC_BOUNCE: 1\r?\n', '', t)
if n != 1:
    sys.exit('停下，什么都没改：唱片 Bounce 匹配到 %d 处' % n)
new = ['  disc_bounce:'] + ['    %s: %s' % (k, str(v).lower() if v is False else v) for k, v in BOUNCE.items() if k != 'materials'] + ['    materials:', '      MUSIC_DISC_BOUNCE: 1']
t, n = re.subn(r'(?m)^(?=  rare_discs:\r?$)', lambda _: nl.join(new) + nl, t)
if n != 1:
    sys.exit('停下，什么都没改：找不到稀有唱片')
del want['groups']['rare_discs']['materials']['MUSIC_DISC_BOUNCE']
want['groups']['disc_bounce'] = BOUNCE
if yaml.safe_load(t) != want:
    sys.exit('停下，什么都没改：改完对不上')
print('检查通过')
if WRITE is None:
    sys.exit()
dst = os.path.join(WRITE, 'SG-Shop', 'recycle.yml')
if os.path.exists(dst):
    sys.exit('停下：备份已经存在')
os.makedirs(os.path.dirname(dst), exist_ok=True)
shutil.copy2(f, dst)
with open(f + '.tmp', 'w', encoding='utf-8', newline='') as fh:
    fh.write(t)
os.replace(f + '.tmp', f)
shutil.copyfile(os.path.join(HERE, 'updates', LOG), os.path.join(P, 'SG-Gengxin', 'updates', LOG))
print('已写入，备份在', WRITE)
