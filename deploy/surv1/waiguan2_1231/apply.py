"""圣光武器和工具的外观：往线上 gear.yml 加 looks 段，改 server.properties 的材质包三行，放更新日志。jar 另外放 plugins\\update。
python -X utf8 -I apply.py <surv1 目录> [--write 备份目录]    要 PyYAML。对不上就停下，什么都不写。重启后生效。"""
import hashlib, os, re, shutil, sys
import yaml

S = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
HERE = os.path.dirname(os.path.abspath(__file__))
MARK = '# 装备。slot：SWORD'
LOG = '2026-12-31-waiguan2.yml'
ZIP = 'shengguang-caizhi-2.zip'
LOOKS = '''# 专门画的外观：装备 id → 材质包里认的标记。材质包在 sg-rpg/caizhi，没装的人看到原版样子。删掉一行就换回原版（新兑换的和以后刷新的）
looks:
  hezui_chu: "sg:hezuichu"
  sg_sword: "sg:shengguang_jian"
  sg_axe: "sg:shengguang_fu"
  sg_bow: "sg:shengguang_gong"
  sg_crossbow: "sg:shengguang_nu"
  sg_spear: "sg:shengguang_mao"
  sg_mace: "sg:shengguang_chui"
  sg_trident: "sg:shengguang_ji"
  ronglu_gao: "sg:ronglu_gao"
  shuangmo_gao: "sg:shuangmo_gao"
  famu_fu: "sg:famu_fu"
  kaishan_gao: "sg:kaishan_gao"

'''


def read(p, enc):
    raw = open(p, encoding=enc, newline='').read()
    return raw.replace('\r\n', '\n'), '\r\n' if '\r\n' in raw else '\n'


gear = os.path.join(S, 'plugins', 'SG-RPG', 'gear.yml')
t, nl = read(gear, 'utf-8')
old = yaml.safe_load(t)
if 'looks' in old or t.count(MARK) != 1:
    sys.exit('停下，什么都没改：已经加过，或找不到插入的位置')
new = t.replace(MARK, LOOKS + MARK)
got = yaml.safe_load(new)
looks = got.pop('looks')
missing = [k for k in looks if k not in old['pieces']]
if got != old or missing:
    sys.exit(f'停下，什么都没改：加完和预期对不上 {missing}')

prop = os.path.join(S, 'server.properties')
pt, pnl = read(prop, 'latin-1')
text = '圣光服务器专属外观，很小，点否也能正常玩'
want = {
    'resource-pack': 'https\\://gitee.com/wei-dacang/shengguang_resources/raw/master/' + ZIP,
    'resource-pack-sha1': hashlib.sha1(open(os.path.join(HERE, ZIP), 'rb').read()).hexdigest(),
    'resource-pack-prompt': '{"text"\\:"' + ''.join(f'\\u{ord(c):04x}' for c in text) + '"}',
}
pn = pt
for k, v in want.items():
    pn, n = re.subn(rf'(?m)^{k}=.*$', lambda m: f'{k}={v}', pn)
    if n != 1:
        sys.exit(f'停下，什么都没改：server.properties 里 {k} 有 {n} 行')
if 'require-resource-pack=false' not in pn:
    sys.exit('停下，什么都没改：require-resource-pack 不是 false')
print('检查通过，', len(old['pieces']), '件，加', len(looks), '个外观；server.properties 改', sum(a != b for a, b in zip(pt.split('\n'), pn.split('\n'))), '行')
if WRITE is None:
    sys.exit()
if os.path.exists(WRITE):
    sys.exit('停下：备份目录已经存在，像是写过一次了')
os.makedirs(WRITE)
shutil.copy2(gear, WRITE)
shutil.copy2(prop, WRITE)
for p, s, e, enc in ((gear, new, nl, 'utf-8'), (prop, pn, pnl, 'latin-1')):
    with open(p + '.tmp', 'w', encoding=enc, newline='') as f:
        f.write(s.replace('\n', e))
    os.replace(p + '.tmp', p)
shutil.copyfile(os.path.join(HERE, 'updates', LOG), os.path.join(S, 'plugins', 'SG-Gengxin', 'updates', LOG))
print('已写入，备份在', WRITE)
