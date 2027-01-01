"""铁傀儡声音 0.05 倍（SG-Yinliang 1.0.0），精英和 BOSS 出场声音 0.3 倍（MythicMobs 配置、SG-Yewai 1.3.1、SG-Abyss 1.0.12）。三个区。
用法：python -X utf8 -I apply.py <dev 目录> [--write]，要用装了 PyYAML 的 Python。对不上就不改，写前备份。重启各区后生效。"""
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
ABYSS = ('SG-Abyss', '1.0.12', '8c501c6d64d7069cc7a1f830a883ab8726e23777a1a822e8d2b932f38ed7aec5')
YEWAI = ('SG-Yewai', '1.3.1', 'a90db196001b4423be7ac88c3946547a727ed4b96c0136b1baa67afc686a8789')
ZONES = {'surv1': [YEWAI, ABYSS], 'sky1': [ABYSS], 'acid1': []}
MOBS = ['shengguang_ta.yml', 'shengguang_ta910.yml', 'shengguang.yml', 'shengguang_jinjie.yml']
RULES = [(re.compile(r'(?m)^( *- sound\{s=entity\.evoker\.prepare_summon;v=)1(;[^\n]*~onSpawn *\r?)$'), '0.3', 48),
         (re.compile(r'(?m)^( *- sound\{s=entity\.wither\.spawn;v=)0\.6(;[^\n]*~onSpawn *\r?)$'), '0.18', 11)]
texts, copies, saves = [], [], []

for zone, jars in ZONES.items():
    p = os.path.join(DEV, zone, 'plugins')
    for name, ver, sha in jars:
        old = glob.glob(os.path.join(p, name + '-*.jar'))
        if len(old) != 1 or hashlib.sha256(open(old[0], 'rb').read()).hexdigest() != sha:
            sys.exit('%s 的 %s 不是预期的那个，停下' % (zone, name))
        copies.append((os.path.join(HERE, 'bin', '%s-%s.jar' % (name, ver)), os.path.join(p, 'update', os.path.basename(old[0]))))
        saves.append(old[0])
    if glob.glob(os.path.join(p, 'SG-Yinliang*')):
        sys.exit(zone + ' 已经有 SG-Yinliang，停下')
    copies.append((os.path.join(HERE, 'bin', 'SG-Yinliang-1.0.0.jar'), os.path.join(p, 'SG-Yinliang-1.0.0.jar')))
    copies.append((os.path.join(HERE, 'updates', '2026-12-27-yinliang.yml'), os.path.join(p, 'SG-Gengxin', 'updates', '2026-12-27-yinliang.yml')))
    total = [0, 0]
    for m in MOBS:
        f = os.path.join(p, 'MythicMobs', 'Mobs', m)
        raw = text = open(f, encoding='utf-8', newline='').read()
        for i, (rx, v, _) in enumerate(RULES):
            text, n = rx.subn(lambda x: x.group(1) + v + x.group(2), text)
            total[i] += n
        if text != raw:
            if list(yaml.safe_load(text)) != list(yaml.safe_load(raw)):
                sys.exit(f + ' 改完读不对，停下')
            texts.append((f, text))
    if total != [r[2] for r in RULES]:
        sys.exit('%s 出场音效行数不对：精英 %d、BOSS %d，应为 48、11，停下' % (zone, *total))
for _, dst in copies:
    if os.path.exists(dst):
        sys.exit(dst + ' 已经存在，停下')

print('检查通过，要改：', *[f for f, _ in texts], '要放：', *[d for _, d in copies], sep='\n  ')
if '--write' not in sys.argv:
    sys.exit()
bak = os.path.join(DEV, '_build', 'yinliang_1227', 'bak')
for f in saves + [f for f, _ in texts]:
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
