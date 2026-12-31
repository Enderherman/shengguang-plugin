"""第一章「伐木工」128 个原木改 64 个。python -X utf8 -I apply.py <plugins 目录> [--write 备份目录]，写完 sgquest reload。要 PyYAML"""
import os
import re
import shutil
import sys

import yaml

P = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
LOG = '2026-12-31-famu.yml'
F = os.path.join(P, 'SG-Quest', 'quests.yml')
OUT = os.path.join(P, 'SG-Gengxin', 'updates', LOG)


def stop(why):
    sys.exit('停下，什么都没改：' + why)


with open(F, encoding='utf-8', newline='') as f:
    raw = f.read()
nl = '\r\n' if '\r\n' in raw else '\n'
t = raw.replace('\r\n', '\n')
want = yaml.safe_load(t)
q = want['chapters']['anjia']['quests']['mutou']
if q['conditions'][0]['min'] != 128 or '&f砍 128 个原木' not in q['desc']:
    stop('伐木工和预想的不一样')
q['conditions'][0]['min'] = 64
q['desc'][q['desc'].index('&f砍 128 个原木')] = '&f砍 64 个原木'
m = re.search(r'(?ms)^      mutou:\n.*?(?=^      \w+:\n)', t)
b = m[0]
for a, c in (('砍 128 个原木', '砍 64 个原木'), ('min: 128\n', 'min: 64\n')):
    if b.count(a) != 1:
        stop(a)
    b = b.replace(a, c)
t = t[:m.start()] + b + t[m.end():]
if yaml.safe_load(t) != want:      # 锚点展开后也要一样
    stop('改完对不上')
if os.path.exists(OUT):
    stop('更新日志已经放过')
print('核对通过')
if WRITE:
    if os.path.exists(WRITE):
        stop('备份目录已经存在')
    os.makedirs(os.path.join(WRITE, 'SG-Quest'))
    shutil.copy2(F, os.path.join(WRITE, 'SG-Quest', 'quests.yml'))
    with open(F + '.tmp', 'w', encoding='utf-8', newline='') as f:
        f.write(t.replace('\n', nl))
    os.replace(F + '.tmp', F)
    shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'updates', LOG), OUT)
    print('已写入，备份在 ' + WRITE)
