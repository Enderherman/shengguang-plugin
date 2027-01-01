"""在现有材质包上加主菜单外观：python make.py 客户端.jar 现有材质包.zip 输出.zip
标题用翻译键 sg.caidan：装了包的显示整张底图，没装的显示 caidan.yml 里写的原来那行字，服务器不用分辨谁装了。
按钮用 custom_model_data 标记 sg:cd_*，没装包的看到原版物品。"""
import hashlib, io, json, sys, zipfile
from PIL import Image
import changyong, guanli, jiemian, menu, renwu, renwuli, shenghuo
JAR, OLD = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2])
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()
files = {n: OLD.read(n) for n in OLD.namelist() if not n.endswith('/')}


def png(im):
    b = io.BytesIO(); im.save(b, 'PNG'); return b.getvalue()


def font(name, im, text=False):
    """底图切成四块（一个字最大 256 像素），用自定义字拼回去；返回标题要写的那串字。"""
    w, hh = im.width // 2, im.height // 2
    UP = menu.UP; prov = []; chars = '\U0010e101\U0010e102\U0010e103\U0010e104'; SP = '\U0010e110\U0010e111\U0010e112\U0010e113'
    for i, ch in enumerate(chars):
        tile = im.crop((i % 2 * w, i // 2 * hh, i % 2 * w + w, i // 2 * hh + hh))
        files['assets/sg/textures/font/%s_%d.png' % (name, i)] = png(tile)
        # 标题写在 y=6，基线再往下 7
        prov.append({'type': 'bitmap', 'file': 'sg:font/%s_%d.png' % (name, i), 'height': hh // 2, 'ascent': 13 + UP - i // 2 * (hh // 2), 'chars': [ch]})
    half = w // 2
    prov.append({'type': 'space', 'advances': {SP[0]: -8, SP[1]: -1, SP[2]: -2 * half - 1, SP[3]: 7 - 2 * half}})
    # 单独一个字体，不放进默认字体：装了换字体模组的人，默认字体会先用他自己的字，空格字被顶掉就错位（12-31 出过）
    files['assets/sg/font/%s.json' % name] = J({'providers': prov})
    # text：后面还要接着写字（服务器写的分类名、页码），画完退回标题开头的位置
    return SP[0] + chars[0] + SP[1] + chars[1] + SP[2] + chars[2] + SP[1] + chars[3] + SP[3] * text


title = font('caidan', menu.back()); title2 = font('renwu', renwu.back())
jiemian.JAR = JAR
# 二级界面：zMenu 的标题（尖塔电梯、拍卖行）各用 sg.名字；插件画的（商店、回收、兑换）共用 sg.jm，第一个参数是原来的标题，第二个是底图加字
JM = {'sg.ta': '%s', 'sg.paimai': '%s', 'sg.jm': '%2$s', **{'sg.%s.tu' % k: font(k, f(), True) for k, f in {**jiemian.BACK, **guanli.BACK, **renwuli.BACK, **changyong.BACK, **shenghuo.BACK}.items()}, 'sg.gonghui': '%s', 'sg.paihang': '%s', 'sg.taoyuan': '%s'}
JM.update({'sg.' + k: '%s' for k in jiemian.PM_BACK})
# 格子底色：画在标题里，第 i 种底色在第 r 行是 U+E300 + i*8 + r（SG-Quest 的 Look.java 照这个写）；四个空格是 退 1、进 18、退 162、进 1
prov = [{'type': 'space', 'advances': {'\ue2f0': -1, '\ue2f1': 18, '\ue2f2': -162, '\ue2f3': 1}}]
for i, im in enumerate(renwuli.plates()):
    files['assets/sg/textures/font/ge_%d.png' % i] = png(im)
    prov += [{'type': 'bitmap', 'file': 'sg:font/ge_%d.png' % i, 'height': 18, 'ascent': -4 - 18 * r, 'chars': [chr(0xe300 + i * 8 + r)]} for r in range(6)]
files['assets/sg/font/ge.json'] = J({'providers': prov})
for lang in ('en_us', 'zh_cn'):
    # 标题写的是：没装包的字 + 用 sg:caidan 字体的 sg.caidan.tu；装了包才会显示后面那个。任务总界面（SG-Quest 的 Look.java）同理
    files['assets/sg/lang/%s.json' % lang] = J({'sg.caidan': '%s', 'sg.caidan.tu': title, 'sg.renwu': '%s', 'sg.renwu.tu': title2, **JM})

MAT = {0: 'sunflower', 4: 'writable_book', 8: 'compass', 10: 'grass_block', 11: 'wooden_hoe', 12: 'beacon', 13: 'diamond_pickaxe', 14: 'enchanting_table',
       19: 'iron_sword', 20: 'ender_eye', 21: 'paper', 22: 'knowledge_book', 23: 'diamond_sword', 28: 'firework_rocket', 29: 'emerald', 30: 'hopper', 31: 'chest',
       32: 'gold_ingot', 33: 'netherite_sword', 34: 'armor_stand', 37: 'cherry_sapling', 38: 'oak_fence', 39: 'wooden_hoe', 40: 'enchanted_book', 41: 'white_banner',
       42: 'oak_sign', 43: 'fishing_rod', 48: 'gold_block', 49: 'player_head', 50: 'filled_map', 53: 'barrier'}
cases = {p + '_stained_glass_pane': [('cd_kong', {'type': 'minecraft:empty'})] for p in ('gray', 'light_blue', 'red', 'yellow', 'lime')}
MARK = {}
for s, b in [*menu.BUTTONS.items(), (37, menu.TAOYUAN)]:   # 37 号格：旧的「共建」留着，菜单没换也不会坏
    k = 'cd_' + ('taoyuan' if b is menu.TAOYUAN else b[0] or 'touxiang'); MARK[s] = k
    files['assets/sg/textures/item/%s.png' % k] = png(menu.button(*b))
    files['assets/sg/models/item/%s.json' % k] = J({'parent': 'minecraft:item/generated', 'textures': {'layer0': 'sg:item/' + k}})
    m = {'type': 'minecraft:model', 'model': 'sg:item/' + k}
    if s == 49:   # 牌子前面放玩家自己的头
        head = json.loads(JAR.read('assets/minecraft/items/player_head.json'))['model']
        base = json.loads(JAR.read('assets/minecraft/models/item/template_skull.json'))
        g = base['display']['gui']; g['scale'] = [x * .72 for x in g['scale']]; g['translation'] = [0, 4.6, 40]
        files['assets/sg/models/item/cd_tou.json'] = J(base)
        m = {'type': 'minecraft:composite', 'models': [m, dict(head, base='sg:item/cd_tou')]}
    cases.setdefault(MAT[s], []).append((k, m))


# ---- 任务总界面：标记由 SG-Quest 写，第一个是哪个按钮，第二个是状态 ----
def flat(k, im):
    files['assets/sg/textures/item/%s.png' % k] = png(im)
    files['assets/sg/models/item/%s.json' % k] = J({'parent': 'minecraft:item/generated', 'textures': {'layer0': 'sg:item/' + k}})
    return {'type': 'minecraft:model', 'model': 'sg:item/' + k}


badges = {s: flat('rw_jiao_' + s, renwu.badge(s)) for s in ('ling', 'wan', 'kai')}
RW = {}
for k in renwu.BUTTONS:
    m = flat('rw_' + k, renwu.but(k)); st = {s: {'type': 'minecraft:composite', 'models': [m, b]} for s, b in badges.items()}
    if k.startswith('ch_'): st['suo'] = flat('rw_%s_suo' % k, renwu.locked(k))
    if k == 'all': st['ling'] = flat('rw_all_ling', renwu.claim())
    RW[k] = {'type': 'minecraft:select', 'property': 'minecraft:custom_model_data', 'index': 1, 'cases': [{'when': 'sg:rw_' + s, 'model': x} for s, x in st.items()], 'fallback': m}
RW['kong'] = {'type': 'minecraft:empty'}
# 每种标记会出现在哪些物品上，照线上 config.yml、quests.yml、daily.yml；换了图标物品要在这里补，不然那一格是原版样子
HOST = {'jindu': 'experience_bottle', 'biaoti': 'writable_book', 'bangzhu': 'knowledge_book', 'kong': ' '.join(c + '_stained_glass_pane' for c in ('gray', 'light_blue', 'yellow', 'lime', 'orange')),
        'ch_anjia': 'oak_sapling', 'ch_dixia': 'diamond_pickaxe', 'ch_xiajie': 'netherrack', 'ch_modi': 'end_stone', 'ch_shouhu': 'nether_star', 'ch_tanxian': 'filled_map',
        'ch_tianyuan': 'hay_block', 'ch_lieren': 'iron_sword', 'ch_jineng': 'enchanted_book', 'ch_mingshi': 'bell', 'daily': 'clock', 'weekly': 'chest_minecart',
        'city': 'stone_bricks zombie_head wheat cod oak_log bell emerald pink_petals golden_boots', 'bounty': 'filled_map', 'contest': 'bricks', 'link_yewai': 'spyglass',
        'fishing': 'fishing_rod', 'link_nongshu': 'wheat', 'link_shangdui': 'oak_boat', 'link_laike': 'villager_spawn_egg', 'treasure': 'filled_map', 'menu': 'arrow', 'all': 'minecart chest_minecart', 'close': 'barrier'}
for k, items in HOST.items():
    for it in items.split() + ['gray_dye'] * k.startswith('ch_'): cases.setdefault(it, []).append(('rw_' + k, RW[k]))
# ---- 常用二级界面：标记 sg:jm_*，第二个是 sg:jm_xuan 的是正在看的页签 ----
for k, (im, on, items) in jiemian.tiles().items():
    m = flat('jm_' + k, im)
    if on: m = {'type': 'minecraft:select', 'property': 'minecraft:custom_model_data', 'index': 1, 'cases': [{'when': 'sg:jm_xuan', 'model': flat('jm_%s_xuan' % k, on)}], 'fallback': m}
    for it in items: cases.setdefault(it, []).append(('jm_' + k, m))
GL = guanli.tiles() + renwuli.tiles() + changyong.tiles() + shenghuo.tiles(); assert len({x[:2] for x in GL}) == len(GL), [x[:2] for i, x in enumerate(GL) if x[:2] in {y[:2] for y in GL[:i]}]
for i, (it, name, im) in enumerate(GL):   # 签到、抽奖、地皮、领地、公会、任务里面：标记是按钮名字
    cases.setdefault(it, []).append(('gl:' + name, flat('gl_%03d' % i, im)))
for c in 'white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black'.split():
    cases.setdefault(c + '_stained_glass_pane', []).append(('jm_kong', {'type': 'minecraft:empty'}))
for item, cs in cases.items():
    p = 'assets/minecraft/items/%s.json' % item
    d = json.loads(files[p] if p in files else JAR.read(p)); new = [{'when': 'sg:' + k, 'model': m} for k, m in cs]
    if d['model'].get('property') == 'minecraft:custom_model_data': d['model']['cases'] += new
    else: d['model'] = {'type': 'minecraft:select', 'property': 'minecraft:custom_model_data', 'index': 0, 'cases': new, 'fallback': d['model']}
    files[p] = J(d)
with zipfile.ZipFile(sys.argv[3], 'w', zipfile.ZIP_DEFLATED) as z:
    for n, d in sorted(files.items()):
        i = zipfile.ZipInfo(n, (2026, 12, 31, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, d)
print(hashlib.sha1(open(sys.argv[3], 'rb').read()).hexdigest(), len(open(sys.argv[3], 'rb').read()))
