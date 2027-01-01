"""生存一区：拍卖行 12 个内页换外观、设置页「成交公告」说明改对、材质包换成 -13、更新日志一条。
python -X utf8 apply.py <surv1 目录> [--write 备份目录]
对不上就停下，什么都不写。先把 材质包/shengguang-caizhi-13.zip 传到 Gitee 再带 --write。要装 ruamel.yaml。"""
import hashlib, os, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gai

S = Path(sys.argv[1])
WRITE = Path(sys.argv[sys.argv.index('--write') + 1]) if '--write' in sys.argv else None
NEW = ('shengguang-caizhi-13.zip', '35b0e0363b93f69130537c7b73e30244aa7ff3c1')
OLD = ('shengguang-caizhi-12.zip', '3dcbaa6db80ae72000ca980c815d44e6a771b4e6')
LOG = '2027-01-01-paimai.yml'


def bad(s):
    sys.exit('停下，什么都没改：' + str(s))


if hashlib.sha1((HERE.parents[2] / '材质包' / NEW[0]).read_bytes()).hexdigest() != NEW[1]:
    bad('材质包 -13 的 sha1 不对')
ah = S / 'plugins' / 'zAuctionHouse'
new = {}
for menu in gai.MENUS:
    try:
        text, _ = gai.convert(ah, menu)
    except (ValueError, KeyError, TypeError, OSError) as e:
        bad('%s.yml %s' % (menu, e))
    new[ah / 'inventories' / (menu + '.yml')] = text.encode('utf-8')

f = ah / 'inventories' / 'options.yml'
head, sep, tail = f.read_bytes().partition(b'broadcast-purchase:')
a, b = '有人上架物品时'.encode(), '有人买下物品时'.encode()
if not sep or tail.count(a) != 1:
    bad('options.yml 的成交公告说明和预想的不一样')
new[f] = head + sep + tail.replace(a, b)

f = S / 'server.properties'
p = f.read_bytes()
if any(p.count(x.encode()) != 1 for x in OLD):
    bad('server.properties 里的材质包不是 -12')
new[f] = p.replace(OLD[0].encode(), NEW[0].encode()).replace(OLD[1].encode(), NEW[1].encode())

log = S / 'plugins' / 'SG-Gengxin' / 'updates' / LOG
if not log.parent.is_dir() or log.exists():
    bad('更新日志文件夹不在，或者已经有 ' + LOG)
old = list(new)
new[log] = (HERE / 'updates' / LOG).read_bytes()

print('检查通过，要写 %d 个文件' % len(new))
if WRITE is None:
    sys.exit()
if WRITE.exists():
    bad('备份目录已经存在')
for f in old:
    d = WRITE / f.relative_to(S)
    d.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, d)
for f, d in new.items():
    Path(str(f) + '.tmp').write_bytes(d)
for f in new:
    os.replace(str(f) + '.tmp', f)
print('已写入，备份在', WRITE, '（退回时把备份盖回去，再删掉 updates 里的 %s）' % LOG)
