"""菜单排布（用户 2026-12-31 21:09）：主菜单和任务总览中间四行左对齐；称号页面返回主菜单、按钮对调。只给生存一区。

python -X utf8 -I apply.py <surv1\\plugins> [--write 备份目录]     要 PyYAML
对不上就停下，什么都不写。jar 放 update，重启生效；重启前不要重载 zMenu、SG-Quest、SG-Title、SG-Gengxin。
"""
import glob
import os
import re
import shutil
import sys

import yaml

P = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = '2026-12-31-paibu.yml'


def stop(why):
    sys.exit('停下，什么都没改：' + why)


def read(*rel):
    with open(os.path.join(P, *rel), encoding='utf-8', newline='') as f:
        t = f.read()
    return t, '\r\n' if '\r\n' in t else '\n'


def menu():
    rel = ('zMenu', 'inventories', 'caidan.yml')
    t, _ = read(*rel)
    want = yaml.safe_load(t)
    items = want['items']
    for r in range(1, 5):
        row = sorted((v['slot'], k) for k, v in items.items() if r * 9 < v.get('slot', -1) < r * 9 + 8)
        if not row or len({s for s, _ in row}) != len(row):
            stop('主菜单第 %d 行和预想的不一样' % (r + 1))
        print('第 %d 行：' % (r + 1), end='')
        for i, (old, k) in enumerate(row):
            new = r * 9 + 1 + i
            print('%s %d→%d ' % (k, old, new), end='')
            t, n = re.subn(r'(?m)(^  %s:[ \t]*\r?\n(?:(?:    .*|[ \t]*)\r?\n)*?    slot: )%d(?=[ \t]*\r?$)' % (re.escape(k), old),
                           lambda m: m[1] + str(new), t)
            if n != 1:
                stop('改不了按钮 ' + k)
            items[k]['slot'] = new
        print()
    used = [s for v in items.values() for s in (v.get('slots') or [v['slot']])]
    if yaml.safe_load(t) != want or len(used) != len(set(used)):
        stop('主菜单改完对不上')
    return rel, t


def quest():
    rel = ('SG-Quest', 'config.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    if 'align-left' in want['gui']:
        stop('SG-Quest 已经改过')
    t, n = re.subn(r'(?m)^gui:[ \t]*\r?\n', lambda m: m[0] + '  # 中间四行的图标从左边第一格起挨着放' + nl + '  align-left: true' + nl, t)
    want['gui']['align-left'] = True
    if n != 1 or yaml.safe_load(t) != want:
        stop('SG-Quest config.yml 改完对不上')
    return rel, t


def title():
    rel = ('SG-Title', 'config.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    if 'menu-command' in want:
        stop('SG-Title 已经改过')
    t = t.rstrip('\r\n') + nl * 2 + '# 「我的称号」左下角「返回主菜单」执行的指令，留空就没有这个按钮' + nl + 'menu-command: caidan' + nl
    want['menu-command'] = 'caidan'
    if yaml.safe_load(t) != want:
        stop('SG-Title config.yml 改完对不上')
    return rel, t


files = [menu(), quest(), title()]
jars = {}
for name, new in (('SG-Quest', 'SG-Quest-1.8.2.jar'), ('SG-Title', 'SG-Title-1.2.1.jar')):
    now = [os.path.basename(j) for j in glob.glob(os.path.join(P, name + '-*.jar'))]
    if len(now) != 1:
        stop('%s 的 jar 不是正好一个：%s' % (name, now))
    if os.path.exists(os.path.join(P, 'update', now[0])):
        stop('update 里已经有 ' + now[0])
    jars[now[0]] = new
print('检查通过，要改：' + '，'.join('/'.join(r) for r, _ in files) + '；update 放 ' + '，'.join(jars))
if WRITE is None:
    sys.exit()
if os.path.exists(WRITE):
    stop('备份目录已经存在，像是写过一次了')
for rel in [r for r, _ in files] + [(j,) for j in jars]:
    dst = os.path.join(WRITE, *rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(os.path.join(P, *rel), dst)
for rel, text in files:
    f = os.path.join(P, *rel)
    with open(f + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
    os.replace(f + '.tmp', f)
os.makedirs(os.path.join(P, 'update'), exist_ok=True)
for old, new in jars.items():
    shutil.copyfile(os.path.join(HERE, 'bin', new), os.path.join(P, 'update', old))
shutil.copyfile(os.path.join(HERE, 'updates', LOG), os.path.join(P, 'SG-Gengxin', 'updates', LOG))
print('已写入，备份在', WRITE)
