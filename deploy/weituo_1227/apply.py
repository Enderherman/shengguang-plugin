"""每日委托：做完忘领的也算连续天数，忘开的幸运箱自动补发（SG-Quest 1.7.4）。生存一区、空岛一区。
用法：python -X utf8 -I apply.py <dev 目录> [--write]。线上 jar 对不上就不改，写前备份。只放文件，重启后生效。"""
import filecmp
import glob
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = sys.argv[1]
JAR = os.path.join(HERE, 'bin', 'SG-Quest-1.7.4.jar')
LOG = os.path.join(HERE, 'updates', '2026-12-27-weituo.yml')
LIVE = {'surv1': '52075c0fb474febbb9fafc6d13f87f1539e385d0f1de583e95737cf810962d24',
        'sky1': '99ec1e934fedb17e7f1334d39b9e70d95c8594101ec62fa15f8a039b771288a0'}
saves, copies = [], []
for zone, sha in LIVE.items():
    p = os.path.join(DEV, zone, 'plugins')
    jars = glob.glob(os.path.join(p, 'SG-Quest*.jar'))
    if len(jars) != 1 or hashlib.sha256(open(jars[0], 'rb').read()).hexdigest() != sha:
        sys.exit(zone + ' 的 SG-Quest jar 不是预期的那个，停下')
    for src, dst in ((JAR, os.path.join(p, 'update', os.path.basename(jars[0]))),
                     (LOG, os.path.join(p, 'SG-Gengxin', 'updates', os.path.basename(LOG)))):
        if os.path.exists(dst):
            sys.exit(dst + ' 已经存在，停下')
        copies.append((src, dst))
    saves += [jars[0], os.path.join(p, 'SG-Quest', 'daily.yml'), os.path.join(p, 'SG-Quest', 'state.yml')]
    saves += glob.glob(os.path.join(p, 'SG-Quest', 'data', '*.yml'))

print('检查通过，要放：', *[d for _, d in copies], sep='\n  ')
if '--write' not in sys.argv:
    sys.exit()
bak = os.path.join(DEV, '_build', 'weituo_1227', 'bak')
for f in saves:
    if os.path.exists(f):
        to = os.path.join(bak, os.path.relpath(f, DEV))
        os.makedirs(os.path.dirname(to), exist_ok=True)
        shutil.copy2(f, to)
for src, dst in copies:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    if not filecmp.cmp(src, dst, shallow=False):
        sys.exit(dst + ' 复制不完整')
print('已写入，备份在', bak)
