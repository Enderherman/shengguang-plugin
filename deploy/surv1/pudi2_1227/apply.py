"""生存一区：跑步铺地只在打开时收 100 金币（SG-Zhuangxiu 1.1.1），修好有钱也说没钱。
用法：python -X utf8 -I apply.py <dev 目录> [--write]。对不上就不改，写前备份。
写完控制台 zm reload、sggengxin reload；jar 等重启生效。"""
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
JAR = os.path.join(HERE, 'bin', 'SG-Zhuangxiu-1.1.1.jar')
LOG = os.path.join(HERE, 'updates', '2026-12-27-pudi.yml')
OLD = '3bab6021c0dae6d0a905bd3ce518d5465fdeecf273c9e1000f45e85896753653'
texts = []


def edit(path, pattern, new):
    raw = open(path, encoding='utf-8', newline='').read()
    text, n = re.subn(pattern, new, raw)
    if n != 1:
        sys.exit(path + ' 对不上，停下')
    yaml.safe_load(text)
    texts.append((path, text))


jars = glob.glob(os.path.join(P, 'SG-Zhuangxiu*.jar'))
if len(jars) != 1 or hashlib.sha256(open(jars[0], 'rb').read()).hexdigest() != OLD:
    sys.exit('线上的 SG-Zhuangxiu 不是 1.1.0，停下')
new = os.path.join(P, 'update', os.path.basename(jars[0]))
if os.path.exists(new):
    sys.exit(new + ' 已经存在，停下')
log = os.path.join(P, 'SG-Gengxin', 'updates', os.path.basename(LOG))
if '每块 0.1 金币' not in open(log, encoding='utf-8').read():
    sys.exit(log + ' 对不上，停下')
edit(os.path.join(P, 'zMenu', 'inventories', 'caidan.yml'), '100 金币一次，每块 0\\.1', '100 金币开一次')
# 旧插件重启前还要读 block-price: 0，新插件不看它，所以留着不删，只改说明
edit(os.path.join(P, 'SG-Zhuangxiu', 'config.yml'), 'block-price 每块的手续费', 'block-price 已不用（1.1.1 起只收开的钱）')
print('检查通过')
if '--write' not in sys.argv:
    sys.exit()
bak = os.path.join(DEV, '_build', 'pudi2_1227', 'bak', 'deploy')
for f in [f for f, _ in texts] + jars + [log]:
    to = os.path.join(bak, os.path.relpath(f, DEV))
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copy2(f, to)
for f, text in texts:
    with open(f + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
    os.replace(f + '.tmp', f)
for src, dst in ((JAR, new), (LOG, log)):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    if not filecmp.cmp(src, dst, shallow=False):
        sys.exit(dst + ' 复制不完整')
print('已写入，备份在', bak)
