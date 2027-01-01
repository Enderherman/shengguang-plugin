"""任务总界面和主菜单的标题都挪到左边（右上角会被 JEI 按钮挡住）：只换材质包，改 server.properties 两行。
python -X utf8 -I apply.py <surv1 目录> [--write 备份目录]    对不上就停下，什么都不写。重启后生效。"""
import hashlib, os, shutil, sys
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
ZIP = 'shengguang-caizhi-6.zip'
SHA = hashlib.sha1(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), ZIP), 'rb').read()).hexdigest()
prop = os.path.join(sys.argv[1], 'server.properties')
p = open(prop, 'rb').read()
old = b'shengguang-caizhi-5.zip', b'4537da117896cfe06edb12f6e332e7de9e61d013'
if any(p.count(x) != 1 for x in old):
    sys.exit('停下，什么都没改：和预想的不一样')
print('检查通过，', SHA)
if WRITE is None:
    sys.exit()
if os.path.exists(WRITE):
    sys.exit('停下：备份目录已经存在')
os.makedirs(WRITE); shutil.copy2(prop, WRITE)
with open(prop + '.tmp', 'wb') as h:
    h.write(p.replace(old[0], ZIP.encode()).replace(old[1], SHA.encode()))
os.replace(prop + '.tmp', prop)
print('已写入，备份在', WRITE)
