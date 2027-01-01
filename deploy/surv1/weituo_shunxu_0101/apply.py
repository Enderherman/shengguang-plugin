"""任务总界面委托那一行换成 每日、每周、全城：daily.yml 里 city.slot 和 weekly.slot 对调。
python -X utf8 -I apply.py <surv1 目录> [--write 备份目录]    对不上就停下，什么都不写。重启后生效，重启前别 sgquest reload。"""
import hashlib, os, re, shutil, sys
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
f = os.path.join(sys.argv[1], 'plugins', 'SG-Quest', 'daily.yml')
t = open(f, 'rb').read()
if hashlib.sha1(t).hexdigest() != '8743ac65a742b3e75dc58b5ad49d6301fd08d8cf':
    sys.exit('停下，什么都没改：daily.yml 被改过')
n = t
for k, a, b in ((b'city', b'31', b'32'), (b'weekly', b'32', b'31')):
    n, c = re.subn(rb'(?m)^(' + k + rb':\r?\n(?:[ #][^\n]*\n|\r?\n)*?  slot: )' + a + rb'\b', rb'\g<1>' + b, n, count=1)
    if c != 1:
        sys.exit('停下，什么都没改：找不到 ' + k.decode())
print('检查通过')
if WRITE is None:
    sys.exit()
if os.path.exists(WRITE):
    sys.exit('停下：备份目录已经存在')
os.makedirs(WRITE); shutil.copy2(f, WRITE)
with open(f + '.tmp', 'wb') as h:
    h.write(n)
os.replace(f + '.tmp', f)
print('已写入，备份在', WRITE)
