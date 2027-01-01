"""生存一区玩法平衡第一批（设计/生存一区-玩法平衡-定稿-1229.md 第 2、3、5 节和小旋风）。

python -X utf8 -I apply.py <plugins 目录> [--write 备份目录]     要 PyYAML
逐行改，旧值对不上就整个停下，什么都不写；写之前先把每个文件备份到备份目录。重启后生效。
"""
import os
import re
import shutil
import sys

import yaml

P = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = '2026-12-29-pingheng.yml'


def stop(why):
    sys.exit('停下，什么都没改：' + why)


def read(*rel):
    with open(os.path.join(P, *rel), encoding='utf-8', newline='') as f:
        return f.read()


def one(text, pattern, repl, what):
    new, n = re.subn(pattern, repl, text)
    if n != 1:
        stop('%s 匹配到 %d 处' % (what, n))
    return new


# ---------------------------------------------------------------- 回收价
RECYCLE = {
    'potato': (0.2, 0.8), 'carrot': (0.2, 0.8), 'baked_potato': (0.4, 1.2), 'bread': (1, 8), 'wheat': (0.4, 2.4), 'beetroot': (0.4, 2.4),
    'sugar_cane': (0.5, 1), 'pumpkin': (0.3, 1.6), 'melon': (0.3, 1.6), 'melon_slice': (0.05, 0.15),
    'cocoa': (1, 1.6), 'nether_wart': (1, 1.6), 'kelp': (0.3, 0.8), 'dried_kelp': (0.4, 0.9), 'cactus': (0.3, 0.8),
    'sweet_berries': (0.5, 0.8), 'glow_berries': (0.5, 0.8), 'cookie': (0.2, 0.9),
    'iron': (1, 2), 'armadillo_scute': (3, 5), 'gunpowder': (1, 2), 'bone': (0.5, 1), 'string': (0.5, 1),
    'name_tag': (50, 3), 'honeycomb': (4, 3), 'honey_bottle': (8, 6), 'saddle': (20, 10),
    'sculk_catalyst': (100, 60), 'sculk_shrieker': (168, 100), 'glass_bottle': (0.5, 0.1), 'other_seeds': (0.2, 0.1),
    'horse_armor_copper': (300, 200), 'horse_armor_iron': (500, 300), 'horse_armor_gold': (750, 450),
    'horse_armor_diamond': (1000, 600), 'horse_armor_netherite': (2300, 1400),
}


def recycle():
    rel = ('SG-Shop', 'recycle.yml')
    t = read(*rel)
    old = yaml.safe_load(t)
    for k, (a, b) in RECYCLE.items():
        t = one(t, r'(?m)^(  %s:\r?\n(?:    [^\r\n]*\r?\n)*?    price: )%s(?=\r?\n)' % (k, re.escape(str(a))),
                lambda m: m.group(1) + str(b), '回收 ' + k)
        old['groups'][k]['price'] = b
    t = one(t, r'(?m)^(      CUT_COPPER: )9(?=\r?\n)', r'\g<1>2.25', '切制铜块')
    old['groups']['copper']['materials']['CUT_COPPER'] = 2.25
    if yaml.safe_load(t) != old:
        stop('recycle.yml 改完对不上')
    return rel, t


# ---------------------------------------------------------------- 系统商店
REDSTONE = [
    ('REDSTONE', 'wire', 15, '红石粉'), ('REDSTONE_TORCH', 'wire', 10, '红石火把'), ('LEVER', 'wire', 10, '拉杆'),
    ('REPEATER', 'wire', 50, '红石中继器'), ('COMPARATOR', 'wire', 70, '红石比较器'),
    ('PISTON', 'machine', 60, '活塞'), ('STICKY_PISTON', 'machine', 90, '黏性活塞'), ('OBSERVER', 'machine', 60, '侦测器'),
    ('DROPPER', 'machine', 40, '投掷器'), ('DISPENSER', 'machine', 70, '发射器'), ('HOPPER', 'machine', 150, '漏斗'),
    ('CRAFTER', 'machine', 150, '合成器'), ('RAIL', 'rail', 10, '铁轨'), ('POWERED_RAIL', 'rail', 60, '动力铁轨'),
]


def shop():
    rel = ('SG-Shop', 'shop.yml')
    t = read(*rel)
    nl = '\r\n' if '\r\n' in t else '\n'
    old = yaml.safe_load(t)
    cats = old['categories']
    if len(cats) != 8 or 'redstone' in cats:
        stop('商店分类不是预期的 8 个')
    ids = {i['id'] for c in cats.values() for i in c['items']}
    mats = {i.get('material') for c in cats.values() for i in c['items']}
    for m, *_ in REDSTONE:
        if m.lower() in ids or m in mats:
            stop('商店里已经有 ' + m)
    t = one(t, r'(?m)^(      - \{id: hay_block, [^\r\n]*price: )20,', r'\g<1>45,', '干草捆')
    for i in cats['blocks']['items']:
        if i['id'] == 'hay_block':
            i['price'] = 45
    block = ["  redstone:", "    name: '&c&l红石机械'", "    icon: REDSTONE", "    color: RED",
             "    desc: ['红石粉、活塞、漏斗……', '造机器要用的都在这里']", "    groups:",
             "      wire: {name: '线路开关', icon: REPEATER}", "      machine: {name: '机械', icon: PISTON}",
             "      rail: {name: '铁轨', icon: POWERED_RAIL}", "    items:"]
    block += ["      - {id: %s, group: %s, material: %s, amount: 1, price: %d, name: '&f%s'}" % (m.lower(), g, m, p, n)
              for m, g, p, n in REDSTONE]
    cats['redstone'] = yaml.safe_load(nl.join(block))['redstone']
    if list(yaml.safe_load(t)) and not re.search(r'(?m)^categories:', t):
        stop('shop.yml 没有 categories')
    if list(old)[-1] != 'categories':
        stop('shop.yml 最后一段不是 categories')
    t = t.rstrip('\r\n') + nl + nl.join(block) + nl
    if yaml.safe_load(t) != old:
        stop('shop.yml 改完对不上')
    return rel, t


# ---------------------------------------------------------------- 尖塔悬赏
KILLS = {60: 90, 50: 75, 40: 60, 35: 50, 30: 45, 25: 40, 20: 30, 18: 27, 16: 24, 14: 21}
W_BOSS = {2: 10000, 4: 13000, 6: 16000, 8: 20000, 10: 24000}


def bounty():
    rel = ('SG-PvE', 'config.yml')
    t = read(*rel)
    old = yaml.safe_load(t)
    b = old['bounty']
    if len(b['daily']) != 33 or len(b['weekly']) != 15 or 'max-rank-level' in b:
        stop('悬赏条数和预期不同')
    for part in ('daily', 'weekly'):
        for q in b[part]:
            f, r, i = q['floor'], q['reward'], q['id']
            before = (q['amount'], r['gold'], r['rank-exp'], q['name'])
            if q['type'] == 'streak':
                r['gold'] = {30: 900, 50: 1800}[q['amount']]
            elif part == 'weekly':
                r['gold'] = W_BOSS[f] if i.endswith('_boss') else 7000 + 1000 * f
            elif i.endswith('_jy'):
                r['gold'] = 650 + 250 * f
            else:
                r['gold'] = 450 + 150 * f
                q['amount'] = KILLS[q['amount']]
                q['name'] = one(q['name'], r'^击杀 %d 只' % before[0], '击杀 %d 只' % q['amount'], i + ' 名字')
            if r['gold'] > before[1]:
                stop(i + ' 反而涨了')
            r['rank-exp'] *= 2

            def line(m, before=before, q=q, r=r):
                s = m.group(0)
                s = one(s, r'name: "%s"' % re.escape(before[3]), lambda _: 'name: "%s"' % q['name'], q['id'])
                s = one(s, r'amount: %d,' % before[0], 'amount: %d,' % q['amount'], q['id'])
                s = one(s, r'gold: %d,' % before[1], 'gold: %d,' % r['gold'], q['id'])
                return one(s, r'rank-exp: %d,' % before[2], 'rank-exp: %d,' % r['rank-exp'], q['id'])
            t = one(t, r'(?m)^    - \{ id: %s,[^\r\n]*' % i, line, i)
    t = one(t, r'(?m)^(  daily-count: 3)(\r?\n)', r'\g<1>\g<2>  # 军衔到这一级就满了：悬赏的军衔经验没用，改成徽记和材料翻倍\g<2>  max-rank-level: 16\g<2>', 'daily-count')
    b['max-rank-level'] = 16
    if yaml.safe_load(t) != old:
        stop('SG-PvE config.yml 改完对不上')
    return rel, t


# ---------------------------------------------------------------- 世界 BOSS 奖金
def boss():
    rel = ('SG-RPG', 'config.yml')
    t = read(*rel)
    old = yaml.safe_load(t)
    for i, (a, b) in enumerate([(20000, 12000), (12000, 7000), (6000, 4000)]):
        if old['world-boss']['top'][i]['gold'] != a:
            stop('世界 BOSS 第 %d 名不是 %d' % (i + 1, a))
        old['world-boss']['top'][i]['gold'] = b
        rank = old['world-boss']['top'][i]['rank-exp']
        t = one(t, r'(?m)^(    - \{ gold: )%d(, rank-exp: %d,)' % (a, rank), r'\g<1>%d\g<2>' % b, '世界 BOSS 第 %d 名' % (i + 1))
    if yaml.safe_load(t) != old:
        stop('SG-RPG config.yml 改完对不上')
    return rel, t


# ---------------------------------------------------------------- 每日委托、每周大单
LEVELS = {'easy': (400, 600), 'normal': (1000, 1500), 'hard': (2500, 3500), 'big': (4000, 8000)}
# 交东西的数量翻倍。恶魂之泪、紫水晶、幻翼膜七天没人做完过，数量不加；骷髅头太难打，只加一个
GOALS = {'huoyanbang': (24, 48), 'canhai': (6, 12), 'qianyingke': (16, 32), 'qingjin': (192, 384), 'kulougutou': (2, 3)}
HARD = ['canhai', 'kulougutou', 'xiji']


def daily():
    rel = ('SG-Quest', 'daily.yml')
    t = read(*rel)
    old = yaml.safe_load(t)
    for k, (a, b) in LEVELS.items():
        t = one(t, r'(?m)^(  %s: \{name: [^\r\n]*reward: \{money: )%d\}' % (k, a), r'\g<1>%d}' % b, k)
        old['levels'][k]['reward']['money'] = b
    head, sep, tail = t.partition('weekly-pool:')
    if not sep:
        stop('没有 weekly-pool')
    pool = old['weekly-pool']
    for k, (a, b) in GOALS.items():
        def line(m, a=a, b=b, k=k):
            s = one(m.group(0), r'goal: %d,' % a, 'goal: %d,' % b, k)
            return one(s, r'(交 )%d( 个)' % a, r'\g<1>%d\g<2>' % b, k + ' 说明')
        tail = one(tail, r'(?m)^  %s: [^\r\n]*' % k, line, k)
        pool[k]['goal'] = b
        pool[k]['desc'] = [x.replace('交 %d 个' % a, '交 %d 个' % b) for x in pool[k]['desc']]
    for k in HARD:
        tail = one(tail, r'(?m)^(  %s: [^\r\n]*reward: \{money: )6000\}' % k, r'\g<1>12000}', k + ' 奖励')
        pool[k]['reward']['money'] = 12000
    t = head + sep + tail
    if yaml.safe_load(t) != old:
        stop('daily.yml 改完对不上')
    return rel, t


# ---------------------------------------------------------------- 7F 小旋风
def breeze():
    rel = ('MythicMobs', 'Mobs', 'shengguang_ta.yml')
    t = read(*rel)
    t = one(t, r"(?m)^(SG_T7_JY_XiaoFeng:\r?\n  Type: BREEZE\r?\n  Display: ')&b小旋风('\r?\n  Health: )40(?=\r?\n)",
            r'\g<1>&b风暴之眼的小旋风\g<2>130', '小旋风')
    rel2 = ('MythicMobs', 'Skills', 'shengguang_ta.yml')
    s = read(*rel2)
    s = one(s, r'(types=SG_T7_JY_XiaoFeng;amount=)0to2;', r'\g<1>0to1;', '小旋风上限')
    s = one(s, r'(summon\{type=SG_T7_JY_XiaoFeng;amount=)2;', r'\g<1>1;', '小旋风数量')
    return [(rel, t), (rel2, s)]


files = [recycle(), shop(), bounty(), boss(), daily()] + breeze()
print('检查通过，要改 %d 个文件：' % len(files))
for rel, _ in files:
    print('  ' + '/'.join(rel))
if WRITE is None:
    sys.exit()
for rel, _ in files:
    dst = os.path.join(WRITE, *rel)
    if os.path.exists(dst):
        stop('备份已经存在，像是写过一次了：' + dst)
for rel, _ in files:
    dst = os.path.join(WRITE, *rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(os.path.join(P, *rel), dst)
for rel, text in files:
    f = os.path.join(P, *rel)
    with open(f + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
    os.replace(f + '.tmp', f)
ups = os.path.join(P, 'SG-Gengxin', 'updates')
if os.path.isdir(ups):
    shutil.copyfile(os.path.join(HERE, 'updates', LOG), os.path.join(ups, LOG))
print('已写入，备份在', WRITE)
