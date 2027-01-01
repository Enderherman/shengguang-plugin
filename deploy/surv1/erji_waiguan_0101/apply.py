"""尖塔电梯、系统商店、回收、拍卖行、/dh 的专属外观：SG-Shop 1.3.8、SG-RPG 1.17.1、两份菜单、两份 config、材质包 -7、更新日志。
python -X utf8 -I apply.py <surv1 目录> [--write 备份目录]    对不上就停下，什么都不写。
重启后生效；重启前别 sgshop reload、sgrpg reload、zm reload、ah reload、sggengxin reload。"""
import hashlib, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True; sys.path.insert(0, HERE)
import gai
S = sys.argv[1]; P = os.path.join(S, 'plugins')
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
rd = lambda *p: open(os.path.join(*p), 'rb').read()
sha = lambda b: hashlib.sha1(b).hexdigest()
bad = lambda s: sys.exit('停下，什么都没改：' + s)
new, old = {}, []
for rel, want, f in (('zMenu/inventories/ta.yml', 'a60779e31f2cba498f855eac75f44d09968abf78', gai.ta), ('zAuctionHouse/inventories/auction.yml', '34166d8b2c6c85ac054bbd5b6d6aa1d0d6a0bb2e', gai.paimai),
                     ('SG-Shop/config.yml', '4461cc56f00395d9e3cd94925b139c956994192d', gai.shop), ('SG-RPG/config.yml', '0f96e46fd85f23df64bf5299f6ca4182371a3c3b', gai.rpg)):
    p = os.path.join(P, *rel.split('/')); b = rd(p)
    if sha(b) != want: bad(rel + ' 被改过')
    try: new[p] = f(b.decode('utf8')).encode('utf8')
    except ValueError as e: bad(str(e))
    old.append(p)
for name, want, jar in (('sg-shop', '3f1120d9c2726c5bb1bbdfc7f01dbd32da901c21', 'SG-Shop-1.3.8.jar'), ('sg-rpg', '7311141223d9aa220c16c17b3bb95b0246b54c80', 'SG-RPG-1.17.1.jar')):
    js = [f for f in os.listdir(P) if f.lower().startswith(name + '-') and f.endswith('.jar')]
    if len(js) != 1 or sha(rd(P, js[0])) != want: bad('线上 %s 的 jar 不是预想的 %s' % (name, js))
    up = os.path.join(P, 'update', js[0])
    if os.path.exists(up): bad('update 里已经有待生效的 ' + js[0])
    new[up] = rd(HERE, jar); old.append(os.path.join(P, js[0]))
prop = os.path.join(S, 'server.properties'); p = rd(prop); ZIP = 'shengguang-caizhi-7.zip'; Z = sha(rd(HERE, ZIP))
a = b'shengguang-caizhi-6.zip', b'416c3afefa69158ab05e76740842f6cbec987af0'
if any(p.count(x) != 1 for x in a): bad('server.properties 里的材质包不是 -6')
new[prop] = p.replace(a[0], ZIP.encode()).replace(a[1], Z.encode()); old.append(prop)
L = '2027-01-01-jiemianwaiguan.yml'; log = os.path.join(P, 'SG-Gengxin', 'updates', L)
if not os.path.isdir(os.path.dirname(log)) or os.path.exists(log): bad('更新日志目录不对，或已经有同名文件')
new[log] = rd(HERE, 'updates', L)
print('检查通过，材质包', Z)
if WRITE is None: sys.exit()
if os.path.exists(WRITE): sys.exit('停下：备份目录已经存在')
os.makedirs(WRITE); os.makedirs(os.path.join(P, 'update'), exist_ok=True)
for f in old:
    d = os.path.join(WRITE, os.path.relpath(f, S)); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(f, d)
for f, d in new.items():
    with open(f + '.tmp', 'wb') as h: h.write(d)
for f in new: os.replace(f + '.tmp', f)
print('已写入，备份在', WRITE)
