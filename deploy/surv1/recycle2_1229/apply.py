"""回收价（用户 2026-12-29 13:28）：幽匿催发体 60→100、尖啸体 100→168（恢复原价），金锭 1→2（金块、金粒跟着变）。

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
LOG = '2026-12-29-huishou2.yml'
PRICES = {'sculk_catalyst': (60, 100), 'sculk_shrieker': (100, 168), 'gold': (1, 2)}
f = os.path.join(P, 'SG-Shop', 'recycle.yml')
t = open(f, encoding='utf-8', newline='').read()
want = yaml.safe_load(t)
for k, (a, b) in PRICES.items():
    t, n = re.subn(r'(?m)^(  %s:\r?\n(?:    [^\r\n]*\r?\n)*?    price: )%d(?=\r?\n)' % (k, a), r'\g<1>%d' % b, t)
    if n != 1:
        sys.exit('停下，什么都没改：%s 现价不是 %d' % (k, a))
    want['groups'][k]['price'] = b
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
