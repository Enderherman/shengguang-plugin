"""玄铁重盾外观：材质包 -8 换成 -9，gear.yml 的 looks 加一行，更新日志一条。不换 jar。
python -X utf8 -I apply.py <surv1 目录> [--write 备份目录]    对不上就停下，什么都不写。重启后生效，重启前别重载 SG-RPG。"""
import hashlib, os, shutil, sys
H = os.path.dirname(os.path.abspath(__file__)); S = sys.argv[1]; P = os.path.join(S, 'plugins')
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
rd = lambda *p: open(os.path.join(*p), 'rb').read()
sha = lambda b: hashlib.sha1(b).hexdigest()
bad = lambda s: sys.exit('停下，什么都没改：' + s)
new = {}
g = os.path.join(P, 'SG-RPG', 'gear.yml'); b = rd(g); nl = b'\r\n' if b'\r\n' in b else b'\n'
a = b'  kaishan_gao: "sg:kaishan_gao"' + nl
if b.count(a) != 1 or b'sg:xuantie_dun' in b: bad('gear.yml 的 looks 段对不上')
new[g] = b.replace(a, a + b'  xuantie_dun: "sg:xuantie_dun"' + nl)
q = os.path.join(S, 'server.properties'); b = rd(q); Z = rd(H, 'shengguang-caizhi-9.zip')
o = b'shengguang-caizhi-8.zip', b'565b85d69dc7994bee4681310939d0b5ca649bcc'
if any(b.count(x) != 1 for x in o): bad('server.properties 里的材质包不是 -8')
new[q] = b.replace(o[0], b'shengguang-caizhi-9.zip').replace(o[1], sha(Z).encode())
old = list(new); L = '2027-01-01-xuantiedun.yml'; log = os.path.join(P, 'SG-Gengxin', 'updates', L)
if not os.path.isdir(os.path.dirname(log)) or os.path.exists(log): bad('更新日志目录不对，或已经有同名文件')
new[log] = rd(H, 'updates', L)
print('检查通过，材质包', sha(Z))
if WRITE is None: sys.exit()
if os.path.exists(WRITE): sys.exit('停下：备份目录已经存在')
for f in old:
    d = os.path.join(WRITE, os.path.relpath(f, S)); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(f, d)
for f, d in new.items():
    with open(f + '.tmp', 'wb') as h: h.write(d)
for f in new: os.replace(f + '.tmp', f)
print('已写入，备份在', WRITE)
