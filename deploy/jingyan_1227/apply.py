"""挖掘（excavation）和药草学（farming）的经验调高，只改 AuraSkills\\sources 里的 xp。三个区。
用法：python -X utf8 -I apply.py <dev 目录> [--write]，要用装了 PyYAML 的 Python。
原值对不上就不改，写前备份。写完各区控制台执行 skills reload 生效。"""
import os
import re
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = sys.argv[1]
SET = {'dirt': (0.3, 2.0), 'sand': (0.4, 2.0), 'red_sand': (0.7, 2.0), 'mud': (0.5, 2.0), 'grass_block': (0.7, 2.5), 'gravel': (1.5, 4.0)}
DIG = {'coarse_dirt': 2.3, 'podzol': 2.5, 'rooted_dirt': 5.6, 'mycelium': 3.7, 'clay': 2.4, 'soul_sand': 2.7, 'soul_soil': 3.0,
       'muddy_mangrove_roots': 2.5, 'snow_block': 0.7}
FARM = {'wheat': 3.0, 'potato': 3.5, 'carrot': 3.5, 'beetroot': 3.7, 'nether_wart': 3.7, 'pumpkin': 4.0, 'melon': 4.0, 'sugar_cane': 2.0,
        'bamboo': 0.25, 'cocoa': 4.0, 'cactus': 6.0, 'brown_mushroom': 7.0, 'red_mushroom': 7.0, 'shelf_mushroom': 5.0, 'kelp': 0.3,
        'sea_pickle': 4.0, 'sweet_berry_bush': 2.5, 'glow_berries': 4.5, 'torchflower': 9.0, 'pitcher_plant': 1.0}
WANT = {'excavation': {**SET, **{k: (v, round(v * 2, 2)) for k, v in DIG.items()}},
        'farming': {k: (v, round(v * 2, 2)) for k, v in FARM.items()}}
LOG = '2026-12-27-jingyan.yml'
texts = []

for zone in ('surv1', 'sky1', 'acid1'):
    p = os.path.join(DEV, zone, 'plugins')
    if os.path.exists(os.path.join(p, 'SG-Gengxin', 'updates', LOG)):
        sys.exit(zone + ' 已经改过，停下')
    for skill, want in WANT.items():
        f = os.path.join(p, 'AuraSkills', 'sources', skill + '.yml')
        raw = open(f, encoding='utf-8', newline='').read()
        old = yaml.safe_load(raw)
        have = {k: v['xp'] for k, v in old['sources'].items()}
        odd = [k for k in have if k not in want or have[k] != want[k][0]]
        miss = [k for k in want if k not in have]
        if odd or set(miss) - {'snow_block'}:
            sys.exit('%s 的 %s 和预期不同：%s，缺 %s，停下' % (zone, skill, {k: have[k] for k in odd}, miss))
        if miss:
            print(zone, skill, '没有', miss, '，跳过这几种')
        out, key = [], None
        for line in raw.splitlines(keepends=True):
            m = re.match(r'  (\w+): *\r?\n?$', line)
            key = m.group(1) if m else (None if re.match(r'\S', line) else key)
            m = re.match(r'(    xp: *)[\d.]+(\s*)$', line)
            out.append(m.group(1) + str(want[key][1]) + m.group(2) if m and key in have else line)
        text = ''.join(out)
        for k in have:
            old['sources'][k]['xp'] = want[k][1]
        if yaml.safe_load(text) != old:
            sys.exit(f + ' 改完对不上，停下')
        texts.append((f, text))
        print(zone, skill, '改', len(have), '种')
if '--write' not in sys.argv:
    print('检查通过，没有写入')
    sys.exit()
bak = os.path.join(DEV, '_build', 'jingyan_1227', 'bak')
for f, text in texts:
    to = os.path.join(bak, os.path.relpath(f, DEV))
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copy2(f, to)
for f, text in texts:
    with open(f + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
    os.replace(f + '.tmp', f)
for zone in ('surv1', 'sky1', 'acid1'):
    shutil.copyfile(os.path.join(HERE, 'updates', LOG), os.path.join(DEV, zone, 'plugins', 'SG-Gengxin', 'updates', LOG))
print('已写入，备份在', bak)
