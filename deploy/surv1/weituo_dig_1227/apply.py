"""生存一区每日委托加挖掘 5 条、种地 2 条（SG-Quest\\daily.yml）。用法：python -X utf8 -I apply.py <dev 目录> [--write]，要 PyYAML。
对不上就不改，写前备份。重启或 sgquest reload 后生效，已经抽到的不变。"""
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = sys.argv[1]
P = os.path.join(DEV, 'surv1', 'plugins')
F = os.path.join(P, 'SG-Quest', 'daily.yml')
LOG = '2026-12-27-weituo2.yml'
# 加在哪条后面: 新的几条
ADD = {
    ('pool', 'wajue'): [
        "wantu: {name: 填院子, icon: DIRT, level: easy, tag: dig, desc: ['&7&o泥瓦匠：新院子的地还没垫平。', '&f挖 128 块泥土或草方块'], stat: MINE_BLOCK, materials: [DIRT, GRASS_BLOCK], goal: 128, unit: 块}",
        "wanian: {name: 烧陶的泥, icon: CLAY_BALL, level: easy, tag: dig, desc: ['&7&o陶匠：好陶要用好泥。', '&f挖 32 块黏土', '&7河底、沼泽和繁茂洞穴里有'], stat: MINE_BLOCK, materials: [CLAY], goal: 32, unit: 块}",
        "gua: {name: 瓜熟蒂落, icon: MELON, level: easy, tag: farm, desc: ['&7&o老农：天热，切个瓜。', '&f亲手摘 24 个西瓜或南瓜'], stat: MINE_BLOCK, materials: [MELON, PUMPKIN], goal: 24, unit: 个}"],
    ('pool', 'shouge400'): [
        "washa400: {name: 玻璃厂大单, icon: SAND, level: normal, tag: dig, desc: ['&7&o泥瓦匠：玻璃厂又来催了，这回要一整车。', '&f挖 400 块沙子、红沙或沙砾', '&7沙漠、海滩和河边有'], stat: MINE_BLOCK, materials: [SAND, RED_SAND, GRAVEL], goal: 400, unit: 块}",
        "linghunsha: {name: 会叹气的沙子, icon: SOUL_SAND, level: normal, tag: dig, needs-world: ziyuan_nether, desc: ['&7&o药铺：种地狱疣，非它不可。', '&f挖 128 块灵魂沙或灵魂土', '&7资源下界的灵魂沙峡谷里最多'], stat: MINE_BLOCK, materials: [SOUL_SAND, SOUL_SOIL], goal: 128, unit: 块}"],
    ('pool', 'canhai'): [
        "shouge1200: {name: 颗粒归仓, icon: GOLDEN_HOE, level: hard, tag: farm, desc: ['&7&o老农：一粒都别落下。', '&f收 1200 株成熟的庄稼'], event: harvest, goal: 1200, unit: 株}"],
    ('weekly-pool', 'kuang3000'): [
        "watu2000: {name: 挖护城河, icon: DIAMOND_SHOVEL, level: big, tag: dig, desc: ['&7&o村长：城墙修好了，还差一条河。', '&f挖 2000 块泥土、草方块、沙子、红沙、沙砾或黏土'], stat: MINE_BLOCK, materials: [DIRT, GRASS_BLOCK, SAND, RED_SAND, GRAVEL, CLAY], goal: 2000, unit: 块}"],
}

raw = open(F, encoding='utf-8', newline='').read()
old = yaml.safe_load(raw)
nl = '\r\n' if '\r\n' in raw else '\n'
out, top, done = [], '', set()
for line in raw.splitlines(keepends=True):
    if line[:1].isalpha():
        top = line.split(':')[0]
    key = (top, line.strip().split(':')[0])
    entry = line.startswith('  ') and line[2:3].isalpha()
    if entry and key == ('pool', 'wajue'):
        if line.count('tag: mine') != 1:
            sys.exit('「挖沙子」和预期不同，停下')
        line = line.replace('tag: mine', 'tag: dig')
    out.append(line)
    if entry and key in ADD:
        done.add(key)
        out += ['  ' + x + nl for x in ADD[key]]
text = ''.join(out)
if done != set(ADD):
    sys.exit('找不到 %s，停下' % (set(ADD) - done))
new = yaml.safe_load(text)
for (sec, _), lines in ADD.items():
    for x in lines:
        for k, v in yaml.safe_load(x).items():
            if k in old[sec]:
                sys.exit('已经有 %s，停下' % k)
            old[sec][k] = v
old['pool']['wajue']['tag'] = 'dig'
if new != old:
    sys.exit('改完对不上，停下')
print('检查通过：每日 %d 种，每周 %d 种' % (len(new['pool']), len(new['weekly-pool'])))
if '--write' not in sys.argv:
    sys.exit()
bak = os.path.join(DEV, '_build', 'weituo_dig_1227', 'bak')
os.makedirs(bak, exist_ok=True)
shutil.copy2(F, bak)
with open(F + '.tmp', 'w', encoding='utf-8', newline='') as fh:
    fh.write(text)
os.replace(F + '.tmp', F)
shutil.copyfile(os.path.join(HERE, 'updates', LOG), os.path.join(P, 'SG-Gengxin', 'updates', LOG))
print('已写入，备份在', bak)
