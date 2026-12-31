"""修主菜单底图错位（换字体的客户端）：caidan.yml 标题一行、server.properties 材质包两行。
python -X utf8 -I apply.py <surv1 目录> [--write 备份目录]    对不上就停下，什么都不写。重启后生效，重启前别 zm reload。"""
import hashlib, os, re, shutil, sys
S = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
ZIP = 'shengguang-caizhi-4.zip'
SHA = hashlib.sha1(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), ZIP), 'rb').read()).hexdigest()
menu = os.path.join(S, 'plugins', 'zMenu', 'inventories', 'caidan.yml')
prop = os.path.join(S, 'server.properties')
A = b"<lang_or:sg.caidan:'" + '圣光之城 · 生存一区'.encode() + b"'>"
B = A[:-1] + b":'<white><font:sg:caidan><lang:sg.caidan.tu></font></white>'>"
t, p = open(menu, 'rb').read(), open(prop, 'rb').read()
old = b'shengguang-caizhi-3.zip', b'47ca68baefb7f9dda3f67cf55410fb8c30bde8f5'
if t.count(A) != 1 or any(p.count(x) != 1 for x in old):
    sys.exit('停下，什么都没改：和预想的不一样')
t2, p2 = t.replace(A, B), p.replace(old[0], ZIP.encode()).replace(old[1], SHA.encode())
print('检查通过，', SHA)
if WRITE is None:
    sys.exit()
if os.path.exists(WRITE):
    sys.exit('停下：备份目录已经存在')
os.makedirs(WRITE)
for f, d in ((menu, t2), (prop, p2)):
    shutil.copy2(f, WRITE)
    with open(f + '.tmp', 'wb') as h:
        h.write(d)
    os.replace(f + '.tmp', f)
print('已写入，备份在', WRITE)
