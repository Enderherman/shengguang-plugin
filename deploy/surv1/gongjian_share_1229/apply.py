"""共建改成自己交够 5% 才能用那座楼，盖好后可以补交（SG-Taoyuan 1.4.0）。只放生存一区。
用法：python -X utf8 -I apply.py <dev 目录> [--write]，要 PyYAML。对不上就不改，写前备份。
不用热重载，重启时换 jar 生效。不改 state.yml；plugins\\update 里别的 jar 不碰。"""
import glob
import hashlib
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(sys.argv[1], 'surv1', 'plugins')
F = os.path.join(P, 'SG-Taoyuan', 'config.yml')
S = os.path.join(P, 'SG-Taoyuan', 'state.yml')
OLD_JAR = '4859d3af'
NEW_JAR = '5ff9c07d0de308c8cdcf39593d09f388a1e7b7ffcafed6ae9939a4f1fd4ca120'
SRC = os.path.join(HERE, 'bin', 'SG-Taoyuan-1.4.0.jar')
OLD_T, NEW_T = "'&f全服 &a三天技能经验 +50%'", "'&f给整座楼交满 5% 的人：&a三天技能经验 +50%'"


def sha(f):
    with open(f, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


jar = glob.glob(os.path.join(P, 'SG-Taoyuan-*.jar'))
if len(jar) != 1 or not sha(jar[0]).startswith(OLD_JAR):
    sys.exit('线上 SG-Taoyuan 不是预期的 1.3.0，停下')
if sha(SRC) != NEW_JAR:
    sys.exit('包里的 1.4.0 不完整，停下')
dst = os.path.join(P, 'update', os.path.basename(jar[0]))
if os.path.exists(dst):
    sys.exit('update 里已经有 SG-Taoyuan，停下')
with open(F, encoding='utf-8', newline='') as fh:
    raw = fh.read()
nl = '\r\n' if '\r\n' in raw else '\n'
key = nl + 'reward:'
old = yaml.safe_load(raw)
if raw.count(key) != 1 or raw.count(OLD_T) != 1 or 'enjoy' in old:
    sys.exit('配置和预期不同，停下')
block = nl.join(['', '# 自己给整座楼交够这么多才能用它（0.05 = 5%，每个包分量一样）；盖好以后也能补交。酒坊跟着食肆算',
                 'enjoy:', '  min-share: 0.05', ''])
text = raw.replace(OLD_T, NEW_T).replace(key, block + key)
new = yaml.safe_load(text)
want = yaml.safe_load(raw)
want['enjoy'] = {'min-share': 0.05}
t = want['reward']['text']
t[t.index(OLD_T.strip("'"))] = NEW_T.strip("'")
if new != want:
    sys.exit('改完对不上，停下')

st = yaml.safe_load(open(S, encoding='utf-8'))['phase']['shisi']
need = {k: [n.split() for n in v['need']] for k, v in old['phases']['shisi']['packs'].items()}
total = {}
for k, items in need.items():
    pack = (st.get('packs') or {}).get(k, {})
    print(k, {i: '%s/%s' % (pack.get('have', {}).get(i, 0), n) for i, n in items})
    for u, c in pack.get('credit', {}).items():
        total[u] = total.get(u, 0) + c / len(need)
print('各人占整座楼：', {u[:8]: '%.2f%%' % (c * 100) for u, c in total.items()}, '已盖好' if st.get('finished') else '还没盖好')
print('检查通过')
if '--write' not in sys.argv:
    sys.exit()
bak = os.path.join(sys.argv[1], '_build', 'gongjian_share_1229', 'bak')
os.makedirs(bak, exist_ok=True)
for f in (F, jar[0], S):
    shutil.copy2(f, bak)
    if f != S and sha(f) != sha(os.path.join(bak, os.path.basename(f))):
        sys.exit('备份不一致，停下')
os.makedirs(os.path.join(P, 'update'), exist_ok=True)
shutil.copyfile(SRC, dst)
with open(F + '.tmp', 'w', encoding='utf-8', newline='') as fh:
    fh.write(text)
os.replace(F + '.tmp', F)
up = os.path.join(P, 'SG-Gengxin', 'updates', '2026-12-29-gongjian.yml')
shutil.copyfile(os.path.join(HERE, 'updates', '2026-12-29-gongjian.yml'), up)
if sha(dst) != NEW_JAR or yaml.safe_load(open(F, encoding='utf-8')) != want or not yaml.safe_load(open(up, encoding='utf-8')):
    sys.exit('写完核对不上，请人工看')
print('已写入并核对，备份在', bak, '（state.yml 只作留底，回退时别盖回去）')
