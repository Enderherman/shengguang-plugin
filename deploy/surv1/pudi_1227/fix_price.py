"""apply.py 已经按每块 0.5 写进去的，用这个改成 0.1。用法：python -X utf8 -I fix_price.py <dev 目录>"""
import glob
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(sys.argv[1], 'surv1', 'plugins')
name = os.path.basename(glob.glob(os.path.join(P, 'SG-Zhuangxiu*.jar'))[0])
jar = os.path.join(P, 'update', name)
log = os.path.join(P, 'SG-Gengxin', 'updates', '2026-12-27-pudi.yml')
if not (os.path.exists(jar) and os.path.exists(log)):
    sys.exit('还没写入，直接用 apply.py')
todo = []
for f, a, b in ((os.path.join(P, 'SG-Zhuangxiu', 'config.yml'), 'block-price: 0.5', 'block-price: 0.1'),
                (os.path.join(P, 'zMenu', 'inventories', 'caidan.yml'), '100 金币一次，每块 0.5', '100 金币一次，每块 0.1')):
    t = open(f, encoding='utf-8', newline='').read()
    if t.count(a) != 1:
        sys.exit(f + ' 对不上，停下')
    todo.append((f, t.replace(a, b)))
for f, t in todo:
    with open(f + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(t)
    os.replace(f + '.tmp', f)
shutil.copyfile(os.path.join(HERE, 'bin', 'SG-Zhuangxiu-1.1.0.jar'), jar)
shutil.copyfile(os.path.join(HERE, 'updates', '2026-12-27-pudi.yml'), log)
print('已改成每块 0.1')
