"""镶嵌宝石图标：材质包 -10 换成 -11，改一条还没生效的更新日志。不换 jar。
python -X utf8 -I apply.py <surv1 目录> [--write 备份目录]    对不上就停下，什么都不写。重启后生效。"""
import hashlib, os, shutil, sys
H = os.path.dirname(os.path.abspath(__file__)); S = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
rd = lambda *p: open(os.path.join(*p), 'rb').read()
sha = lambda b: hashlib.sha1(b).hexdigest()
bad = lambda s: sys.exit('停下，什么都没改：' + s)
new = {}
q = os.path.join(S, 'server.properties'); b = rd(q); Z = sha(rd(H, 'shengguang-caizhi-11.zip'))
o = b'shengguang-caizhi-10.zip', b'078f0c57d75ee5faf8ff22e30662f478e22d778a'
if any(b.count(x) != 1 for x in o): bad('server.properties 里的材质包不是 -10')
new[q] = b.replace(o[0], b'shengguang-caizhi-11.zip').replace(o[1], Z.encode())
L = '2027-01-01-renwujiemian.yml'; g = os.path.join(S, 'plugins', 'SG-Gengxin', 'updates', L)
if sha(rd(g)) != 'cf1650205cbd1fa8b6298cdf95f531b958bd8de6': bad('更新日志被改过')
new[g] = rd(H, 'updates', L)
print('检查通过，材质包', Z)
if WRITE is None: sys.exit()
if os.path.exists(WRITE): sys.exit('停下：备份目录已经存在')
for f in new:
    d = os.path.join(WRITE, os.path.relpath(f, S)); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(f, d)
for f, d in new.items():
    with open(f + '.tmp', 'wb') as h: h.write(d)
for f in new: os.replace(f + '.tmp', f)
print('已写入，备份在', WRITE)
