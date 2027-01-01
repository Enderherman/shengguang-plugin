"""主菜单「桃源生活」、二级菜单 taoyuan.yml、任务活动行两个入口、材质包 -12。要和 SG-Shenghuo 同一次重启上线。
python -X utf8 -I apply.py <surv1 目录> [--write 备份目录]    对不上就停下，什么都不写。重启前别重载 zMenu、SG-Quest。"""
import hashlib, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True; sys.path.insert(0, HERE)
import gai
S = sys.argv[1]; P = os.path.join(S, 'plugins')
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
rd = lambda *p: open(os.path.join(*p), 'rb').read()
sha = lambda b: hashlib.sha1(b).hexdigest()
bad = lambda s: sys.exit('停下，什么都没改：' + s)
js = [f for f in os.listdir(P) if f.lower().startswith('sg-shenghuo') and f.endswith('.jar')]
if len(js) != 1: bad('plugins 里应该正好有一个 SG-Shenghuo 的 jar，现在是 %s' % js)
new, old = {}, []
for f, want, fn in ((os.path.join(P, 'zMenu', 'inventories', 'caidan.yml'), 'bfd675a50a9b506a8881a121310c56c94e1c8be8', gai.caidan), (os.path.join(P, 'SG-Quest', 'config.yml'), '29ae8c970eb93b8d24e6695b2a603656d41b1199', gai.quest)):
    b = rd(f)
    if sha(b) != want: bad(f + ' 被改过')
    new[f] = fn(b.decode('utf8')).encode('utf8'); old.append(f)
t = os.path.join(P, 'zMenu', 'inventories', 'taoyuan.yml')
if os.path.exists(t): bad('已经有 taoyuan.yml')
new[t] = gai.taoyuan().encode('utf8')
prop = os.path.join(S, 'server.properties'); p = rd(prop); ZIP = 'shengguang-caizhi-12.zip'; Z = sha(rd(HERE, ZIP))
a = b'shengguang-caizhi-11.zip', b'74db278dfbc1d7a82aba51d5f45001e3ca5130e9'
if any(p.count(x) != 1 for x in a): bad('server.properties 里的材质包不是 -11')
new[prop] = p.replace(a[0], ZIP.encode()).replace(a[1], Z.encode()); old.append(prop)
print('检查通过，要写 %d 个文件，材质包 %s' % (len(new), Z))
if WRITE is None: sys.exit()
if os.path.exists(WRITE): sys.exit('停下：备份目录已经存在')
for f in old:
    d = os.path.join(WRITE, os.path.relpath(f, S)); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(f, d)
for f, d in new.items():
    with open(f + '.tmp', 'wb') as h: h.write(d)
for f in new: os.replace(f + '.tmp', f)
print('已写入，备份在', WRITE)
