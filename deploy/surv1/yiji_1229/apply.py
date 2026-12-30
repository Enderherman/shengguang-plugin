"""野外建筑补宝箱、大建筑多给战利品（用户 2026-12-29 14:00 选「都按建议改」）。要 SG-Yewai 1.3.3。

python -X utf8 -I apply.py <plugins 目录> [--write 备份目录]     要 PyYAML
只在 SG-Yewai\\config.yml 的 ruins 下加两项，对不上就停下。重启生效。
"""
import os
import re
import shutil
import sys

import yaml

P = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = '2026-12-29-yiji.yml'
ADD = """  # 一个箱子都没有的建筑，贴完后在里面补一个宝箱
  add-chest: true
  # 建筑里至少几个箱子，战利品（kinds 里的）乘几倍；filler 不变
  size-mult: { 2: 1.5, 3: 3 }"""
f = os.path.join(P, 'SG-Yewai', 'config.yml')
t = open(f, encoding='utf-8', newline='').read()
want = yaml.safe_load(t)
if 'add-chest' in want['ruins'] or 'size-mult' in want['ruins'] or 'relics' not in want['ruins']:
    sys.exit('停下，什么都没改：ruins 和预期不同')
nl = '\r\n' if '\r\n' in t else '\n'
t, n = re.subn(r'(?m)^ruins:[ \t]*\r?\n', lambda m: m.group(0) + ADD.replace('\n', nl) + nl, t)
want['ruins'].update(yaml.safe_load(ADD))
if n != 1 or yaml.safe_load(t) != want:
    sys.exit('停下，什么都没改：改完对不上')
print('检查通过')
if WRITE is None:
    sys.exit()
dst = os.path.join(WRITE, 'SG-Yewai', 'config.yml')
if os.path.exists(dst):
    sys.exit('停下：备份已经存在')
os.makedirs(os.path.dirname(dst), exist_ok=True)
shutil.copy2(f, dst)
with open(f + '.tmp', 'w', encoding='utf-8', newline='') as fh:
    fh.write(t)
os.replace(f + '.tmp', f)
shutil.copyfile(os.path.join(HERE, 'updates', LOG), os.path.join(P, 'SG-Gengxin', 'updates', LOG))
print('已写入，备份在', WRITE)
