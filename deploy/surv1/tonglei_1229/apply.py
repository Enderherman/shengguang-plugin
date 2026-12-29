"""同类的材料都能交（SG-Taoyuan 1.5.0），SG-Quest 的委托和任务同类都算。只放生存一区。
用法：python -X utf8 -I apply.py <dev 目录> [--write]，要 PyYAML。对不上就不改，写前备份。
写完可以在控制台执行一次 sgquest reload；SG-Taoyuan 等重启换 jar，之前不要 sgtaoyuan reload。不改玩家数据和 state.yml。"""
import glob
import hashlib
import importlib.util
import os
import re
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('quest_patch', os.path.join(HERE, 'quest_patch.py'))
qp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qp)
P = os.path.join(sys.argv[1], 'surv1', 'plugins')
OLD_JAR = '5ff9c07d0de308c8cdcf39593d09f388a1e7b7ffcafed6ae9939a4f1fd4ca120'
NEW_JAR = 'f8f07a6902cbf61e74a9e1be7b0f3607ba1289d74d5f79e49a6f860c152cb186'
SRC = os.path.join(HERE, 'bin', 'SG-Taoyuan-1.5.0.jar')
UP = '2026-12-29-tonglei.yml'


def sha(f):
    with open(f, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def read(f):
    with open(f, encoding='utf-8', newline='') as fh:
        raw = fh.read()
    crlf = raw.count('\r\n')
    if crlf and crlf != raw.count('\n'):
        sys.exit(f + ' 换行混用，停下')
    return raw.replace('\r\n', '\n'), bool(crlf)


def taoyuan(raw):
    want = yaml.safe_load(raw)
    for k in ('accept', 'groups'):
        if k in want:
            sys.exit('config.yml 里已经有 ' + k + '，停下')
    block = open(os.path.join(HERE, 'taoyuan_accept.yml'), encoding='utf-8').read()
    mark = '\n# 不用交材料的加盖：'
    wood = "need: ['SPRUCE_LOG 8000', 'OAK_LOG 6000']"
    dbl = re.findall(r'\n  double-chance: .*\n', raw)
    kit = "  accept: {EGG: [BROWN_EGG, BLUE_EGG], BROWN_MUSHROOM: [RED_MUSHROOM]}   # 做菜时右边的能顶左边的\n"
    if raw.count(mark) != 1 or raw.count(wood) != 1 or len(dbl) != 1:
        sys.exit('config.yml 和预期不同，停下')
    raw = raw.replace(mark, '\n' + block + mark).replace(wood, "need: ['OAK_LOG 14000']").replace(dbl[0], dbl[0] + kit)
    want.update(yaml.safe_load(block))
    want['phases']['matou']['packs']['mucai']['need'] = ['OAK_LOG 14000']
    want['kitchen'].update(yaml.safe_load(kit.strip()))
    if yaml.safe_load(raw) != want:
        sys.exit('config.yml 改完对不上，停下')
    return raw


jar = glob.glob(os.path.join(P, 'SG-Taoyuan-*.jar'))
if len(jar) != 1 or sha(jar[0]) != OLD_JAR:
    sys.exit('线上 SG-Taoyuan 不是预期的 1.4.0，停下')
if sha(SRC) != NEW_JAR:
    sys.exit('包里的 1.5.0 不完整，停下')
dst = os.path.join(P, 'update', os.path.basename(jar[0]))
if os.path.exists(dst):
    sys.exit('update 里已经有 SG-Taoyuan，停下')
S = os.path.join(P, 'SG-Taoyuan', 'state.yml')
st = yaml.safe_load(open(S, encoding='utf-8'))
if (st.get('phase') or {}).get('matou', {}).get('laid'):
    sys.exit('码头已经开工，木料不能这样改，停下')
out = {}
for rel, fn in (('SG-Taoyuan/config.yml', taoyuan), ('SG-Quest/daily.yml', qp.daily), ('SG-Quest/quests.yml', qp.quests)):
    f = os.path.join(P, *rel.split('/'))
    raw, crlf = read(f)
    new = fn(raw)
    out[rel] = (f, new.replace('\n', '\r\n') if crlf else new)
print('检查通过，石料已交', st['phase']['shisi']['packs']['shiliao']['have'], '食肆盖好' if st['phase']['shisi'].get('finished') else '食肆还没盖好')
if '--write' not in sys.argv:
    sys.exit()
bak = os.path.join(sys.argv[1], '_build', 'tonglei_1229', 'bak')
if os.path.exists(bak):
    sys.exit('已经有备份目录，停下')
for f in [v[0] for v in out.values()] + [jar[0], S]:
    d = os.path.join(bak, os.path.relpath(f, P))
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copy2(f, d)
for rel, (f, new) in out.items():
    if sha(f) != sha(os.path.join(bak, os.path.relpath(f, P))):
        sys.exit('备份不一致，停下')
for f, new in out.values():
    with open(f + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(new)
    os.replace(f + '.tmp', f)
os.makedirs(os.path.join(P, 'update'), exist_ok=True)
shutil.copyfile(SRC, dst)
shutil.copyfile(os.path.join(HERE, 'updates', UP), os.path.join(P, 'SG-Gengxin', 'updates', UP))
if sha(dst) != NEW_JAR or any(open(f, encoding='utf-8', newline='').read() != new for f, new in out.values()):
    sys.exit('写完核对不上，请人工看')
print('已写入并核对，备份在', bak, '（state.yml 只作留底，回退时别盖回去）')
