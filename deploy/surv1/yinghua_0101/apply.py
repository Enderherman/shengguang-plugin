"""生存一区：SG-Choujiang 1.3.0（樱花外观特效）、材质包换成 -14、奖品说明两句、更新日志一条。
python -X utf8 apply.py <surv1 目录> [--write 备份目录]
对不上就停下，什么都不写。先把 材质包/shengguang-caizhi-14.zip 传到 Gitee 再带 --write。"""
import hashlib, os, shutil, sys, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
S = Path(sys.argv[1])
WRITE = Path(sys.argv[sys.argv.index('--write') + 1]) if '--write' in sys.argv else None
NEW = ('shengguang-caizhi-14.zip', 'c038bd05f28f7dfa16f8bbb5ff72e4d8eeeeccc8')
OLD = ('shengguang-caizhi-13.zip', '35b0e0363b93f69130537c7b73e30244aa7ff3c1')
LOG = '2027-01-01-yinghua.yml'
TEXT = {'兑换来的剑和斧都能用，挥动时飘樱花瓣': '兑换来的剑和斧都能用，拿着有花瓣绕身，挥砍、命中、击杀都开樱花',
        '闪烁专用，挥动时飘樱花瓣': '闪烁专用，拿着有花瓣绕身，挥砍、命中、击杀、闪现都开樱花'}


def bad(s):
    sys.exit('停下，什么都没改：' + str(s))


if hashlib.sha1((HERE.parents[2] / '材质包' / NEW[0]).read_bytes()).hexdigest() != NEW[1]:
    bad('材质包 -14 的 sha1 不对')
new = {}
f = S / 'server.properties'
p = f.read_bytes()
if any(p.count(x.encode()) != 1 for x in OLD):
    bad('server.properties 里的材质包不是 -13')
new[f] = p.replace(OLD[0].encode(), NEW[0].encode()).replace(OLD[1].encode(), NEW[1].encode())

jars = list((S / 'plugins').glob('SG-Choujiang*.jar'))
if len(jars) != 1:
    bad('plugins 里的 SG-Choujiang 不是正好一个：%s' % jars)
if b'1.2.2' not in zipfile.ZipFile(jars[0]).read('plugin.yml'):
    bad('线上的 SG-Choujiang 不是 1.2.2')
up = S / 'plugins' / 'update' / jars[0].name
if up.exists():
    bad('update 里已经有 ' + up.name)

f = S / 'plugins' / 'SG-Choujiang' / 'config.yml'
c = f.read_bytes()
if c.count(b'look: true') != 1:
    bad('SG-Choujiang 的 gui.look 没开，紫色流光会盖住粉色')
for a, b in TEXT.items():
    if c.count(a.encode()) != 1:
        bad('config.yml 里找不到：' + a)
    c = c.replace(a.encode(), b.encode())
new[f] = c

log = S / 'plugins' / 'SG-Gengxin' / 'updates' / LOG
if not log.parent.is_dir() or log.exists():
    bad('更新日志文件夹不在，或者已经有 ' + LOG)
old = list(new) + [jars[0]]
new[log] = (HERE / 'updates' / LOG).read_bytes()
new[up] = (HERE / 'bin' / 'SG-Choujiang-1.3.0.jar').read_bytes()

print('检查通过，要写：', *new, sep='\n  ')
if WRITE is None:
    sys.exit()
if WRITE.exists():
    bad('备份目录已经存在')
for f in old:
    d = WRITE / f.relative_to(S)
    d.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, d)
up.parent.mkdir(exist_ok=True)
for f, d in new.items():
    Path(str(f) + '.tmp').write_bytes(d)
for f in new:
    os.replace(str(f) + '.tmp', f)
print('已写入，备份在', WRITE, '（退回：把备份盖回去，删掉 update 里的 %s 和 updates 里的 %s）' % (up.name, LOG))
