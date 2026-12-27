"""共建桃源食肆的圆石 60000 改 30000，并给以前交过圆石的人补出力（SG-Taoyuan 1.2.1）。
用法：python -X utf8 -I apply.py <dev 目录> [--write]，要 PyYAML。对不上就不改，写前备份。
写完执行一次 sgtaoyuan reload，新数量马上生效；补出力等重启换上 1.2.1 时自动做一次。不改 state.yml。"""
import glob
import hashlib
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(sys.argv[1], 'surv1', 'plugins')
F = os.path.join(P, 'SG-Taoyuan', 'config.yml')
OLD_JAR = '411250e4b24264d3eaf1f8be916fbe6422bc37b34c1aaa20e4cb164c0245cef9'
OLD, NEW, BRICK = 60000, 30000, 3000
ETHAN = '4181cef3-c452-32c8-a544-99ce83c3c2dd'   # 石砖按都是 TA 交的算：别人的出力都对得上整数个圆石
LINE = "      shiliao: {name: '石料', icon: STONE_BRICKS, need: ['COBBLESTONE 60000', 'STONE_BRICKS 3000']}"

jar = glob.glob(os.path.join(P, 'SG-Taoyuan-*.jar'))
if len(jar) != 1 or hashlib.sha256(open(jar[0], 'rb').read()).hexdigest() != OLD_JAR:
    sys.exit('线上 SG-Taoyuan 不是预期的 1.2.0，停下')
raw = open(F, encoding='utf-8', newline='').read()
if raw.count(LINE) != 1:
    sys.exit('石料那一行和预期不同，停下')
pack = yaml.safe_load(open(os.path.join(P, 'SG-Taoyuan', 'state.yml'), encoding='utf-8'))['phase']['shisi']['packs']['shiliao']
have, credit = pack['have'], pack['credit']
stone = have['COBBLESTONE']
if have['STONE_BRICKS'] != BRICK or 'top' in pack:
    sys.exit('石砖没交满或石料包已经交满，停下')
if abs(sum(credit.values()) - (0.5 + stone / OLD / 2)) > 1e-6:
    sys.exit('出力合计和交的数量对不上，停下')
if stone >= NEW:
    sys.exit('圆石已经超过 %d，要另外处理发奖，停下' % NEW)
# 出力里圆石那部分原来是 个数/60000/2，翻倍就等于再加一份
gave = {u: c - (0.5 if u == ETHAN else 0) for u, c in credit.items()}
if min(gave.values()) < -1e-9 or any(abs(g * 2 * OLD - round(g * 2 * OLD)) > 1e-3 for g in gave.values()):
    sys.exit('每个人的圆石数不是整数，停下')
fix = ', '.join("'%s': %.8f" % (u, g) for u, g in gave.items() if g > 0)
text = raw.replace(LINE, LINE.replace(str(OLD), str(NEW))[:-1] + ', credit-fix: {%s}}' % fix)
new, old = yaml.safe_load(text), yaml.safe_load(raw)
p = old['phases']['shisi']['packs']['shiliao']
p['need'][0] = 'COBBLESTONE %d' % NEW
p['credit-fix'] = new['phases']['shisi']['packs']['shiliao']['credit-fix']
if new != old:
    sys.exit('改完对不上，停下')
print('检查通过，已交圆石', stone, '每人', {u: round(g * 2 * OLD) for u, g in gave.items()})
if '--write' not in sys.argv:
    sys.exit()
bak = os.path.join(sys.argv[1], '_build', 'gongjian_half_1227', 'bak')
os.makedirs(bak, exist_ok=True)
for f in (F, jar[0], os.path.join(P, 'SG-Taoyuan', 'state.yml')):
    shutil.copy2(f, bak)
os.makedirs(os.path.join(P, 'update'), exist_ok=True)
shutil.copyfile(os.path.join(HERE, 'bin', 'SG-Taoyuan-1.2.1.jar'), os.path.join(P, 'update', os.path.basename(jar[0])))
with open(F + '.tmp', 'w', encoding='utf-8', newline='') as fh:
    fh.write(text)
os.replace(F + '.tmp', F)
shutil.copyfile(os.path.join(HERE, 'updates', '2026-12-27-gongjian.yml'), os.path.join(P, 'SG-Gengxin', 'updates', '2026-12-27-gongjian.yml'))
print('已写入，备份在', bak, '（state.yml 只作留底，回退时别盖回去）')
