"""生存一区主菜单专属外观：caidan.yml 换标题、给按钮加标记、横幅四格也能点任务；server.properties 换材质包；放更新日志。
python -X utf8 -I apply.py <surv1 目录> [--write 备份目录]    要 PyYAML。对不上就停下，什么都不写。重启后生效，重启前别 zm reload。"""
import copy, hashlib, os, re, shutil, sys
import yaml

S = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = '2026-12-31-caidanwaiguan.yml'
ZIP = 'shengguang-caizhi-3.zip'
OLD_SHA = 'f00e0a8240b4cc6b7a60772182afe92a4631ff57'   # 新包是在这个包上加的
# 按钮：格子、物品、标记（物品种类要和材质包里的一样）
WANT = {'qiandao': (0, 'SUNFLOWER', 'qiandao'), 'renwu': (4, 'WRITABLE_BOOK', 'renwu'), 'lobby': (8, 'COMPASS', 'dating'),
        'dipi_home': (10, 'GRASS_BLOCK', 'dipi'), 'lingdi': (11, 'WOODEN_HOE', 'lingdi'), 'spawn': (12, 'BEACON', 'zhucheng'),
        'ziyuan': (13, 'DIAMOND_PICKAXE', 'ziyuan'), 'fumo': (14, 'ENCHANTING_TABLE', 'fumo'),
        'shuaguai': (19, 'IRON_SWORD', 'jianta'), 'shenyuan': (20, 'ENDER_EYE', 'shenyuan'), 'xuanshang': (21, 'PAPER', 'xuanshang'),
        'tujian': (22, 'KNOWLEDGE_BOOK', 'tujian'), 'yanwu': (23, 'DIAMOND_SWORD', 'jingji'),
        'choujiang': (28, 'FIREWORK_ROCKET', 'choujiang'), 'sd': (29, 'EMERALD', 'shangdian'), 'huishou': (30, 'HOPPER', 'huishou'),
        'shangdian': (31, 'CHEST', 'shiji'), 'auction': (32, 'GOLD_INGOT', 'paimai'), 'duihuan': (33, 'NETHERITE_SWORD', 'shenqi'),
        'zahuo': (34, 'ARMOR_STAND', 'zhuangxiu'),
        'gongjian': (37, 'CHERRY_SAPLING', 'gongjian'), 'dipi': (38, 'OAK_FENCE', 'guan_dipi'), 'lingdiguanli': (39, 'WOODEN_HOE', 'guan_lingdi'),
        'skills': (40, 'ENCHANTED_BOOK', 'jineng'), 'gonghui': (41, 'WHITE_BANNER', 'gonghui'), 'gonggaolan': (42, 'OAK_SIGN', 'gonggao'),
        'yutu': (43, 'FISHING_ROD', 'yu'), 'paihang': (48, 'GOLD_BLOCK', 'paihang'), 'info': (49, None, 'touxiang'),
        'gengxin': (50, 'FILLED_MAP', 'gengxin'), 'close': (53, 'BARRIER', 'guanbi')}
PANES = {'background': [1, 2, 3, 5, 6, 7, 45, 46, 47, 51, 52], 'label_chuansong': [9, 17], 'label_zhandou': [18, 26], 'label_jiaoyi': [27, 35], 'label_gongneng': [36, 44]}
NOGLINT = ('lobby', 'skills')       # 罗盘、附魔书自带紫光，盖在小图上不好看
TITLE = "<lang_or:sg.caidan:'圣光之城 · 生存一区'>"


def stop(why):
    sys.exit('停下，什么都没改：' + why)


def read(p, enc):
    raw = open(p, encoding=enc, newline='').read()
    return raw.replace('\r\n', '\n'), '\r\n' if '\r\n' in raw else '\n'


def comp(mark, glint):
    return ('        custom-model-data:\n          strings: ["sg:cd_%s"]\n' % mark) + ('        enchantment-glint-override: false\n' if glint else '')


def tag(block, mark, glint=False):
    if '\n      components:\n' in block:
        return block.replace('\n      components:\n', '\n      components:\n' + comp(mark, glint), 1)
    return block.replace('\n    item:\n', '\n    item:\n      components:\n' + comp(mark, glint), 1)


menu = os.path.join(S, 'plugins', 'zMenu', 'inventories', 'caidan.yml')
t, nl = read(menu, 'utf-8')
old = yaml.safe_load(t)
it = old['items']
if set(it) != set(WANT) | set(PANES):
    stop('按钮和预想的不一样：%s' % (set(it) ^ (set(WANT) | set(PANES))))
for k, (slot, mat, _) in WANT.items():
    if it[k].get('slot') != slot or it[k]['item'].get('material') != mat or (mat is None and 'playerHead' not in it[k]['item']):
        stop('%s 的格子或物品不一样：%s' % (k, it[k]))
for k, slots in PANES.items():
    if it[k]['slots'] != slots:
        stop('%s 的格子不一样：%s' % (k, it[k]['slots']))
want = copy.deepcopy(old)
want['name'] = TITLE
for k in it:
    c = want['items'][k]['item'].setdefault('components', {})
    if 'custom-model-data' in c:
        stop('已经加过标记')
    c['custom-model-data'] = {'strings': ['sg:cd_' + (WANT[k][2] if k in WANT else 'kong')]}
    if k in NOGLINT:
        c['enchantment-glint-override'] = False
want['items']['background']['slots'] = [1, 7, 45, 46, 47, 51, 52]
bar = copy.deepcopy(old['items']['renwu'])
del bar['slot']
bar['item'].pop('glow', None)
bar.update(slots=[2, 3, 5, 6])
bar['item'].update(material='GRAY_STAINED_GLASS_PANE', components={'custom-model-data': {'strings': ['sg:cd_kong']}})
want['items']['renwu_heng'] = bar

new, n = re.subn(r'(?m)^name:.*$', lambda m: 'name: "%s"' % TITLE, t)
if n != 1:
    stop('标题')
new = new.rstrip('\n') + '\n'
for k in it:
    m = re.search(r'(?m)^  %s:\n(?:(?:    .*|[ \t]*)\n)+' % re.escape(k), new)
    b = tag(m[0], WANT[k][2] if k in WANT else 'kong', k in NOGLINT)
    if k == 'background':
        b = re.sub(r'(?m)^    slots: .*$', '    slots: [1,7,45,46,47,51,52]', b)
    new = new[:m.start()] + b + new[m.end():]
    if k == 'renwu':
        h = m[0].replace('  renwu:\n', '  renwu_heng:\n', 1).replace('    slot: 4\n', '    slots: [2,3,5,6]\n', 1).replace('      glow: true\n', '', 1)
        h = tag(h.replace('material: WRITABLE_BOOK', 'material: GRAY_STAINED_GLASS_PANE', 1), 'kong')
new += '  # 横幅上带字的四格，点了和「生存任务」一样；改任务按钮时这里一起改\n' + h.rstrip('\n') + '\n'
if yaml.safe_load(new) != want:
    stop('主菜单改完和预期对不上')

prop = os.path.join(S, 'server.properties')
pt, pnl = read(prop, 'latin-1')
if 'resource-pack-sha1=' + OLD_SHA not in pt or 'require-resource-pack=false' not in pt:
    stop('线上的材质包不是预想的那个，要在新的上面重新合并')
pn = pt
for k, v in {'resource-pack': 'https\\://gitee.com/wei-dacang/shengguang_resources/raw/master/' + ZIP,
             'resource-pack-sha1': hashlib.sha1(open(os.path.join(HERE, ZIP), 'rb').read()).hexdigest()}.items():
    pn, n = re.subn(rf'(?m)^{k}=.*$', lambda m: f'{k}={v}', pn)
    if n != 1:
        stop(f'server.properties 里 {k} 有 {n} 行')
log = os.path.join(S, 'plugins', 'SG-Gengxin', 'updates', LOG)
if os.path.exists(log) or not os.path.isdir(os.path.dirname(log)):
    stop('更新日志')
print('检查通过，按钮', len(WANT), '个')
if WRITE is None:
    sys.exit()
if os.path.exists(WRITE):
    stop('备份目录已经存在，像是写过一次了')
os.makedirs(WRITE)
shutil.copy2(menu, WRITE)
shutil.copy2(prop, WRITE)
for p, s, e, enc in ((menu, new, nl, 'utf-8'), (prop, pn, pnl, 'latin-1')):
    with open(p + '.tmp', 'w', encoding=enc, newline='') as f:
        f.write(s.replace('\n', e))
    os.replace(p + '.tmp', p)
shutil.copyfile(os.path.join(HERE, 'updates', LOG), log)
print('已写入，备份在', WRITE)
