"""做圣光之城的材质包：python make.py 客户端.jar 输出.zip   要 Pillow；客户端用 26.3 的（26.1~26.4.1 这几个物品的定义都一样）
没装包的人看到原版样子；装了的人，带 custom_model_data 标记的才换成专门画的，普通物品不变。标记和装备的对应在 gear.yml 的 looks。
输出固定（时间写死），同样内容 sha1 不变。扔出去的三叉戟是实体，改不了单独一把，飞出去时还是原版样子。"""
import hashlib, io, json, sys, zipfile
import math
from PIL import Image
import art, loot, yinghua
JAR = zipfile.ZipFile(sys.argv[1])
COLORS = {'o': (30, 24, 28), 'd': (52, 44, 50), 'm': (77, 70, 77), 'l': (109, 101, 109), 'h': (140, 130, 138),
          's': (40, 30, 11), 'w': (104, 78, 30), 'W': (137, 103, 39), 'g': (214, 164, 58)}
ART = """
................
....oooo........
...olhhhoo......
....oollhlooo...
......oomlgWo...
.......ooggwlo..
.........wWgmlo.
........sWwomhlo
.......sWw..omho
......sWw...omho
.....sWw....omlo
....sWw.....olo.
...sWw.......o..
..sWw...........
.sWw............
.sw.............
""".strip().split('\n')
im = Image.new('RGBA', (16, 16))
for y, row in enumerate(ART):
    for x, ch in enumerate(row):
        if ch != '.':
            im.putpixel((x, y), COLORS[ch] + (255,))


def png(image):
    b = io.BytesIO()
    image.save(b, 'PNG')
    return b.getvalue()


J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()
vanilla = lambda path: json.loads(JAR.read('assets/minecraft/' + path + '.json'))
model = lambda name: {'type': 'minecraft:model', 'model': 'sg:item/' + name}
files = {'pack.mcmeta': J({'pack': {'description': '圣光之城', 'min_format': 80, 'max_format': 200}}),
         'pack.png': png(im.resize((64, 64), 0))}


def texture(name, image, parent):
    files['assets/sg/textures/item/%s.png' % name] = png(image)
    files['assets/sg/models/item/%s.json' % name] = J({'parent': parent, 'textures': {'layer0': 'sg:item/' + name}})


def swap(o, names):
    """把原版定义里的模型换成我们的。"""
    if isinstance(o, dict):
        if o.get('type') == 'minecraft:model' and o['model'] in names:
            to = names[o['model']]
            return to if isinstance(to, dict) else model(to)
        return {k: swap(v, names) for k, v in o.items()}
    return [swap(x, names) for x in o] if isinstance(o, list) else o


cases = {'copper_pickaxe': {'hezuichu': model('hezuichu')}}
texture('hezuichu', im, 'minecraft:item/handheld')
for name, (f, line) in art.ART.items():
    texture(name, art.draw(f, line), 'minecraft:item/' + {'shengguang_chui': 'handheld_mace', 'shengguang_mao': 'generated',
                                                          'shengguang_ji': 'generated'}.get(name, 'handheld'))
for item, names in {'netherite_sword': ['shengguang_jian'], 'mace': ['shengguang_chui'], 'netherite_axe': ['shengguang_fu', 'famu_fu'],
                    'netherite_pickaxe': ['ronglu_gao', 'shuangmo_gao', 'kaishan_gao']}.items():
    cases[item] = {n: model(n) for n in names}

# 弓、弩：每一帧照原版轮廓上色，拉弦、装箭的判断沿用原版
for item, mark in (('bow', 'shengguang_gong'), ('crossbow', 'shengguang_nu')):
    names = {}
    for frame in {'bow': ['bow', 'bow_pulling_0', 'bow_pulling_1', 'bow_pulling_2'],
                  'crossbow': ['crossbow', 'crossbow_arrow', 'crossbow_firework', 'crossbow_pulling_0', 'crossbow_pulling_1',
                               'crossbow_pulling_2']}[item]:
        src = Image.open(io.BytesIO(JAR.read('assets/minecraft/textures/item/%s.png' % frame.replace('crossbow', 'crossbow_standby')
                                             if frame == 'crossbow' else 'assets/minecraft/textures/item/%s.png' % frame)))
        mine = frame.replace(item, mark)
        texture(mine, art.bow(src), 'minecraft:item/' + item)
        names['minecraft:item/' + frame] = mine
    cases[item] = {mark: swap(vanilla('items/' + item)['model'], names)}

# 矛：手里的图要长，照原版 32×32 那张上色
src = Image.open(io.BytesIO(JAR.read('assets/minecraft/textures/item/netherite_spear_in_hand.png')))
texture('shengguang_mao_in_hand', art.spear_hand(src), 'minecraft:item/spear_in_hand')
cases['netherite_spear'] = {'shengguang_mao': swap(vanilla('items/netherite_spear')['model'], {
    'minecraft:item/netherite_spear': 'shengguang_mao', 'minecraft:item/netherite_spear_in_hand': 'shengguang_mao_in_hand'})}


# 三叉戟：原版手里是实体模型，换不了图，所以照它的尺寸搭一个。原点在原版那里，整体抬高 16 再用显示位移补回来
def rot(a, v):
    x, y, z = v
    c, s = [math.cos(math.radians(t)) for t in a], [math.sin(math.radians(t)) for t in a]
    x, y = x * c[2] - y * s[2], x * s[2] + y * c[2]
    x, z = x * c[1] + z * s[1], -x * s[1] + z * c[1]
    y, z = y * c[0] - z * s[0], y * s[0] + z * c[0]
    return x, y, z


SWATCH = [art.GRIP[1], art.GRIP[2], art.GOLD[2], art.GOLD[3], art.WHITE[3], art.WHITE[4], art.GEM[1], art.GOLD[1]]
tex = Image.new('RGBA', (16, 16))
for i, c in enumerate(SWATCH):
    for x in range(4):
        for y in range(4):
            tex.putpixel((i % 4 * 4 + x, i // 4 * 4 + y), c)
files['assets/sg/textures/item/shengguang_ji_3d.png'] = png(tex)


def box(a, b, c):
    u, v = c % 4 * 4 + 1, c // 4 * 4 + 1
    return {'from': [a[0], a[1] + 16, a[2]], 'to': [b[0], b[1] + 16, b[2]],
            'faces': {f: {'uv': [u, v, u + 2, v + 2], 'texture': '#t'} for f in ('north', 'south', 'east', 'west', 'up', 'down')}}


parts = [box((-.5, -27 + i * 5, -.5), (.5, -23 + i * 5, .5), i % 2) for i in range(5)]
parts += [box((-.65, -23 + i * 5, -.65), (.65, -22 + i * 5, .65), 2) for i in range(5)]
parts += [box((-.7, -27.8, -.7), (.7, -27, .7), 6), box((-3, -2, -.6), (3, -.8, .6), 3), box((-.9, -2.6, -.9), (.9, -.2, .9), 6)]
for x in (-2.5, 0, 2.5):
    top = 5 if x == 0 else 3.4
    parts += [box((x - .5, -.8, -.5), (x + .5, top - 1.6, .5), 4), box((x - .4, top - 1.6, -.4), (x + .4, top, .4), 5)]
for x in (-3.5, 2.7):
    parts.append(box((x, 1, -.35), (x + .8, 2, .35), 3))
for pose in ('in_hand', 'throwing'):
    show = vanilla('models/item/trident_' + pose)['display']
    for d in show.values():
        off = rot(d['rotation'], [0, -16 * d['scale'][1], 0])
        d['translation'] = [round(t + o, 3) for t, o in zip(d['translation'], off)]
    files['assets/sg/models/item/shengguang_ji_%s.json' % pose] = J({
        'gui_light': 'front', 'textures': {'t': 'sg:item/shengguang_ji_3d', 'particle': 'sg:item/shengguang_ji_3d'},
        'elements': parts, 'display': show})
t = vanilla('items/trident')['model']
t['cases'][0]['model'] = model('shengguang_ji')
t['fallback'] = {'type': 'minecraft:condition', 'property': 'minecraft:using_item',
                 'on_true': model('shengguang_ji_throwing'), 'on_false': model('shengguang_ji_in_hand')}
cases['trident'] = {'shengguang_ji': t}

# 玄铁重盾：原版盾是实体模型，照它的位置（正面朝 +z，中心在原点）用小方块堆一面，举盾姿势沿用原版
px = art.shield()
tex = Image.new('RGBA', (64, 64))
for (x, y), (c, _, _, back) in px.items():
    tex.putpixel((x, y), c)
    tex.putpixel((28 + x, y), back)
for x in range(8):
    for y in range(8):
        tex.putpixel((56 + x, y), art.WOOD[1 if x % 3 else 0])
files['assets/sg/textures/item/xuantie_dun.png'] = png(tex)
DEPTH = [1.3, 1.7, 2.3, 2.9, 3.5]


def slab(x0, y0, x1, y1, front, back, glow):
    """像素范围（含头不含尾）做成一块，四周用边上那一排像素的颜色。"""
    q = lambda a, b, c, d: {'uv': [a / 4, b / 4, c / 4, d / 4], 'texture': '#t'}
    e = {'from': [x0 / 2 - 7, 12 - y1 / 2, back], 'to': [x1 / 2 - 7, 12 - y0 / 2, front],
         'faces': {'south': q(x0, y0, x1, y1), 'up': q(x0, y0, x1, y0 + 1), 'down': q(x0, y1 - 1, x1, y1),
                   'west': q(x0, y0, x0 + 1, y1), 'east': q(x1 - 1, y0, x1, y1)}}
    if glow:
        e['light_emission'] = 15
    return e


left, slabs = dict(px), []
while left:                                                  # 同一层同样发光的拼成尽量大的长方形
    x, y = min(left, key=lambda p: (p[1], p[0]))
    same = lambda i, j: (i, j) in left and left[i, j][1:3] == px[x, y][1:3]
    w = h = 1
    while same(x + w, y):
        w += 1
    while all(same(x + i, y + h) for i in range(w)):
        h += 1
    for i in range(w):
        for j in range(h):
            del left[x + i, y + j]
    slabs.append(slab(x, y, x + w, y + h, DEPTH[px[x, y][1]], 1, px[x, y][2]))
for y in range(48):                                          # 背面：一行一条
    xs = [x for x in range(28) if (x, y) in px]
    runs = [[a, b] for a, b in zip([x for x in xs if x - 1 not in xs], [x + 1 for x in xs if x + 1 not in xs])]
    for a, b in runs:
        slabs.append({'from': [a / 2 - 7, 11.5 - y / 2, .9], 'to': [b / 2 - 7, 12 - y / 2, 1],
                      'faces': {'north': {'uv': [7 + b / 4, y / 4, 7 + a / 4, y / 4 + .25], 'texture': '#t'}}})
slabs.append({'from': [-1, -3, -5], 'to': [1, 3, 1],
              'faces': {f: {'uv': [14, 0, 16, 2], 'texture': '#t'} for f in ('north', 'south', 'east', 'west', 'up', 'down')}})
for pose in ('shield', 'shield_blocking'):
    show = vanilla('models/item/' + pose)['display']
    if pose == 'shield_blocking':                            # 两个尖角比原版盾高，自己看的时候往下放一点，不挡视线
        for hand in ('firstperson_righthand', 'firstperson_lefthand'):
            show[hand]['translation'][1] -= 2
    files['assets/sg/models/item/%s.json' % pose.replace('shield', 'xuantie_dun')] = J({
        'gui_light': 'front', 'textures': {'t': 'sg:item/xuantie_dun', 'particle': 'sg:item/xuantie_dun'},
        'elements': slabs, 'display': show})
cases['shield'] = {'xuantie_dun': {'type': 'minecraft:condition', 'property': 'minecraft:using_item',
                                   'on_true': model('xuantie_dun_blocking'), 'on_false': model('xuantie_dun')}}

for item, marks in cases.items():
    d = vanilla('items/' + item)
    d['model'] = {'type': 'minecraft:select', 'property': 'minecraft:custom_model_data', 'index': 0,
                  'cases': [{'when': 'sg:' + k, 'model': v} for k, v in marks.items()], 'fallback': d['model']}
    files['assets/minecraft/items/%s.json' % item] = J(d)

# 抽奖的樱花外观：套了外观的武器 item_model 是原版铜武器，身上带着插件写的 sgchoujiang:skin，照这个认，以前套上的也变。
# 贴图会动（.mcmeta）；拿在手里比原版大一圈
def skinned(item, skin, yes):
    p = 'assets/minecraft/items/%s.json' % item
    assert p not in files, p
    d = vanilla('items/' + item)
    d['model'] = {'type': 'minecraft:condition', 'property': 'minecraft:component', 'predicate': 'minecraft:custom_data',
                  'value': {'PublicBukkitValues': {'sgchoujiang:skin': skin}}, 'on_true': yes, 'on_false': d['model']}
    files[p] = J(d)


def bigger(path, k):
    show = {}
    while path:
        m = vanilla('models/' + path)
        show = {**m.get('display', {}), **show}
        path = m.get('parent', '').replace('minecraft:', '').replace('builtin/generated', '')
    return {h: {**d, 'scale': [round(s * k, 3) for s in d['scale']]} for h, d in show.items() if 'person' in h}


for name, parent, k in (('yh_jian', 'item/handheld', 1.22), ('yh_fu', 'item/handheld', 1.15), ('yh_qiang', 'item/generated', 1),
                        ('yh_qiang_hand', 'item/spear_in_hand', 1.1)):
    texture(name, yinghua.weapon(name), 'minecraft:' + parent)
    files['assets/sg/textures/item/%s.png.mcmeta' % name] = J({'animation': {'frametime': 2}})
    m = json.loads(files['assets/sg/models/item/%s.json' % name])
    m['display'] = bigger(parent, k)
    files['assets/sg/models/item/%s.json' % name] = J(m)
    # 正反两面再贴一层自己发光的，夜里、洞里也是粉的
    files['assets/sg/models/item/%s_guang.json' % name] = J({**m, 'textures': {'layer0': 'sg:item/' + name, 't': 'sg:item/' + name}, 'elements': [
        {'from': [0, 0, z], 'to': [16, 16, z], 'shade': False, 'light_emission': 15, 'faces': {side: {'uv': uv, 'texture': '#t'}}}
        for z, side, uv in ((8.52, 'south', [0, 0, 16, 16]), (7.48, 'north', [16, 0, 0, 16]))]})


def lit(name):
    return {'type': 'minecraft:composite', 'models': [model(name), model(name + '_guang')]}


skinned('copper_sword', 'w_yingren', lit('yh_jian'))
skinned('copper_axe', 'w_yingren', lit('yh_fu'))
skinned('copper_spear', 'w_changqiang', swap(vanilla('items/copper_spear')['model'], {
    'minecraft:item/copper_spear': 'yh_qiang', 'minecraft:item/copper_spear_in_hand': lit('yh_qiang_hand')}))

# 挥砍花弧、绽开的樱花：插件用展示实体放，一帧一个标记；两面都看得见，自己发光
frames = {}
for g, draw in (('hua', yinghua.hua), ('zhan', yinghua.zhan)):
    for k in range(6):
        n = 'yh_%s_%d' % (g, k)
        files['assets/sg/textures/item/%s.png' % n] = png(draw(k))
        files['assets/sg/models/item/%s.json' % n] = J({'textures': {'t': 'sg:item/' + n, 'particle': 'sg:item/' + n}, 'elements': [{
            'from': [0, 0, 8], 'to': [16, 16, 8], 'shade': False, 'light_emission': 15,
            'faces': {'south': {'uv': [0, 0, 16, 16], 'texture': '#t'}, 'north': {'uv': [16, 0, 0, 16], 'texture': '#t'}}}]})
        frames[n] = model(n)
d = vanilla('items/pink_petals')
d['model'] = {'type': 'minecraft:select', 'property': 'minecraft:custom_model_data', 'index': 0,
              'cases': [{'when': 'sg:' + n, 'model': m} for n, m in frames.items()], 'fallback': d['model']}
files['assets/minecraft/items/pink_petals.json'] = J(d)

# 怪物掉落物、稀有鱼、作物珍品：直接看名字换图（回收页里的图标名字是白色的，也算）
named = {}
for name, (f, item, text, color, bold) in loot.ICONS.items():
    texture('wu_' + name, loot.draw(f), 'minecraft:item/generated')
    if isinstance(text, tuple):                              # 镶嵌宝石：名字、点、等级三段颜色不同
        when = [{'text': '', 'italic': False, 'extra': [{'text': text[0] + ' ', 'color': color, 'bold': True},
                                                        {'text': '· ', 'color': 'gray'}, {'text': text[1], 'color': 'white'}]}]
        named.setdefault(item, []).append({'when': when, 'model': model('wu_' + name)})
        continue
    when = [{'text': text, 'italic': False, 'color': color, **({'bold': True} if bold else {})}]
    if when[0] != {'text': text, 'italic': False, 'color': 'white'}:
        when.append({'text': text, 'italic': False, 'color': 'white'})
    named.setdefault(item, []).append({'when': when, 'model': model('wu_' + name)})
for item, cs in named.items():
    p = 'assets/minecraft/items/%s.json' % item
    assert p not in files, p
    d = vanilla('items/' + item)
    d['model'] = {'type': 'minecraft:select', 'property': 'minecraft:component', 'component': 'minecraft:custom_name',
                  'cases': cs, 'fallback': d['model']}
    files[p] = J(d)

with zipfile.ZipFile(sys.argv[2], 'w', zipfile.ZIP_DEFLATED) as z:
    for n, d in files.items():
        i = zipfile.ZipInfo(n, (2026, 12, 31, 0, 0, 0))
        i.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(i, d)
print(hashlib.sha1(open(sys.argv[2], 'rb').read()).hexdigest())
