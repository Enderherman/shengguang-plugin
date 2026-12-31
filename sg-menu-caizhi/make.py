"""在现有材质包上加主菜单外观：python make.py 客户端.jar 现有材质包.zip 输出.zip
标题用翻译键 sg.caidan：装了包的显示整张底图，没装的显示 caidan.yml 里写的原来那行字，服务器不用分辨谁装了。
按钮用 custom_model_data 标记 sg:cd_*，没装包的看到原版物品。"""
import hashlib, io, json, sys, zipfile
from PIL import Image
import menu
JAR, OLD = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2])
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()
files = {n: OLD.read(n) for n in OLD.namelist() if not n.endswith('/')}


def png(im):
    b = io.BytesIO(); im.save(b, 'PNG'); return b.getvalue()


# 底图切成四块（一个字最大 256 像素），用自定义字拼回去
im = menu.back(); w, hh = im.width // 2, im.height // 2
UP = menu.UP; prov = []; chars = '\U0010e101\U0010e102\U0010e103\U0010e104'; SP = '\U0010e110\U0010e111\U0010e112'
for i, ch in enumerate(chars):
    tile = im.crop((i % 2 * w, i // 2 * hh, i % 2 * w + w, i // 2 * hh + hh))
    files['assets/sg/textures/font/caidan_%d.png' % i] = png(tile)
    # 标题写在 y=6，基线再往下 7
    prov.append({'type': 'bitmap', 'file': 'sg:font/caidan_%d.png' % i, 'height': hh // 2, 'ascent': 13 + UP - i // 2 * (hh // 2), 'chars': [ch]})
half = w // 2
prov.append({'type': 'space', 'advances': {SP[0]: -8, SP[1]: -1, SP[2]: -2 * half - 1}})
# 单独一个字体，不放进默认字体：装了换字体模组的人，默认字体会先用他自己的字，空格字被顶掉就错位（12-31 出过）
files['assets/sg/font/caidan.json'] = J({'providers': prov})
title = SP[0] + chars[0] + SP[1] + chars[1] + SP[2] + chars[2] + SP[1] + chars[3]
for lang in ('en_us', 'zh_cn'):
    # caidan.yml 标题写的是：没装包的字 + 用 sg:caidan 字体的 sg.caidan.tu；装了包才会显示后面那个
    files['assets/sg/lang/%s.json' % lang] = J({'sg.caidan': '%s', 'sg.caidan.tu': title})

MAT = {0: 'sunflower', 4: 'writable_book', 8: 'compass', 10: 'grass_block', 11: 'wooden_hoe', 12: 'beacon', 13: 'diamond_pickaxe', 14: 'enchanting_table',
       19: 'iron_sword', 20: 'ender_eye', 21: 'paper', 22: 'knowledge_book', 23: 'diamond_sword', 28: 'firework_rocket', 29: 'emerald', 30: 'hopper', 31: 'chest',
       32: 'gold_ingot', 33: 'netherite_sword', 34: 'armor_stand', 37: 'cherry_sapling', 38: 'oak_fence', 39: 'wooden_hoe', 40: 'enchanted_book', 41: 'white_banner',
       42: 'oak_sign', 43: 'fishing_rod', 48: 'gold_block', 49: 'player_head', 50: 'filled_map', 53: 'barrier'}
cases = {p + '_stained_glass_pane': [('cd_kong', {'type': 'minecraft:empty'})] for p in ('gray', 'light_blue', 'red', 'yellow', 'lime')}
MARK = {}
for s, b in menu.BUTTONS.items():
    k = 'cd_' + (b[0] or 'touxiang'); MARK[s] = k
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
