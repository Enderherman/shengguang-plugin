"""桃源生活（远航商队、茶馆牌桌、桃源来客、小伙伴）放进生存一区。要 PyYAML。
python -X utf8 -I apply.py <surv1 目录> <3DGames-1.0.1.jar 的路径> [--write 备份目录]
对不上就停下，什么都不写。写完要重启；重启前别 sgtaoyuan reload、sgtitle reload、sggengxin reload。回退：把备份盖回去，再删掉下面 new 里新放的文件。"""
import gzip, hashlib, os, shutil, sys
import yaml
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, HERE)
import gai
P = os.path.join(sys.argv[1], 'plugins')
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
def bad(s): sys.exit('停下，什么都没改：' + s)
def rd(*p):
    with open(os.path.join(*p), 'rb') as f: return f.read()
def at(*p): return os.path.join(P, *p)
JAR3D = '4018b90615c51d0b9650bc4d8a534715a42cb2cc54198e54d9a2fda6c4246434'
TITLES = {'haijin': ('&b&l[近海舵手]', '近海'), 'nanyang': ('&b&l[南洋船长]', '南洋'), 'yuanyang': ('&b&l[远洋船王]', '远洋')}
TITLE = ''.join('  %s:\n    display: "%s"\n    how: "生存一区远航商队集齐%s的 8 件异乡风物（/shangdui）"\n' % (k, d, n) for k, (d, n) in TITLES.items())

have = [f.lower() for f in os.listdir(P)]
if any(f.startswith(('sg-shenghuo', '3dgames')) for f in have): bad('plugins 里已经有 SG-Shenghuo 或 3DGames')
up = at('update', 'SG-Taoyuan-1.0.0.jar')
if os.path.exists(up): bad('update 里已经有等着换的 SG-Taoyuan')
if not os.path.exists(at('SG-Taoyuan-1.0.0.jar')): bad('没找到 SG-Taoyuan-1.0.0.jar')
if os.path.exists(at('SG-Taoyuan', 'blueprints', 'chaguan_1.txt.gz')): bad('已经有茶馆图纸')
j = rd(sys.argv[2])
if hashlib.sha256(j).hexdigest() != JAR3D: bad('3DGames 的 jar 校验不对')

def edit(rel, fn, check):
    b = rd(P, *rel); s = b.decode('utf8'); n = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
    want, t = yaml.safe_load(s), fn(s); got = yaml.safe_load(t)
    check(want, got)
    if want != got: bad('/'.join(rel) + ' 改完对不上')      # check 会把新加的几项拿掉，剩下的必须和原来一样
    return t.replace('\n', n).encode('utf8')

def ty(want, got):
    for sec, k in (('labels', 'chaguan'), ('npcs', 'chaboshi'), ('extras', 'chaguan'), ('halls', 'chaguan')):
        if k in want[sec]: bad('SG-Taoyuan 里已经有茶馆')
        got[sec].pop(k)
    if len(want['halls']) > 6: bad('共建菜单放不下了')

def ti(want, got):
    for k in TITLES:
        if k in want['titles']: bad('已经有称号 ' + k)
        got['titles'].pop(k)

def title(s):
    if s.count('\n  bowu:\n') != 1: bad('SG-Title 里没找到 bowu')
    return s.replace('\n  bowu:\n', '\n' + TITLE + '  bowu:\n')

ups = at('SG-Gengxin', 'updates')
if not os.path.isdir(ups): bad('没有 SG-Gengxin 的 updates')
mod = {at('SG-Taoyuan', 'config.yml'): edit(('SG-Taoyuan', 'config.yml'), gai.taoyuan, ty),
       at('SG-Title', 'config.yml'): edit(('SG-Title', 'config.yml'), title, ti)}
new = {at('SG-Shenghuo-1.0.0.jar'): rd(HERE, 'bin', 'SG-Shenghuo-1.0.0.jar'), at('3DGames-1.0.1.jar'): j,
       at('3DGames', 'config.yml'): rd(HERE, '3DGames', 'config.yml'), up: rd(HERE, 'bin', 'SG-Taoyuan-1.7.2.jar'),
       at('SG-Taoyuan', 'blueprints', 'chaguan_1.txt.gz'): rd(HERE, 'blueprints', 'chaguan_1.txt.gz'),
       os.path.join(ups, '2027-01-01-shenghuo.yml'): rd(HERE, 'updates', '2027-01-01-shenghuo.yml')}
gzip.decompress(new[at('SG-Taoyuan', 'blueprints', 'chaguan_1.txt.gz')])
if any(os.path.exists(f) for f in new): bad('要新放的文件里有已经存在的')
print('检查通过：改 %d 个，新放 %d 个' % (len(mod), len(new)))
if WRITE is None: sys.exit()
if os.path.exists(WRITE): bad('备份目录已经存在')
for f in [*mod, at('SG-Taoyuan-1.0.0.jar'), at('SG-Taoyuan', 'state.yml')]:
    d = os.path.join(WRITE, os.path.relpath(f, P)); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(f, d)
for f, b in {**new, **mod}.items():
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f + '.tmp', 'wb') as h: h.write(b)
for f in {**new, **mod}: os.replace(f + '.tmp', f)
print('已写入，备份在', WRITE)
