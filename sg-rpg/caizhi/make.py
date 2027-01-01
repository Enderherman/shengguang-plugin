"""做生存一区的材质包（现在只有鹤嘴锄）：python make.py 输出.zip   要 Pillow
没装包的人看到原版铜镐；装了的人，带 custom_model_data 标记的才换成专门画的，普通铜镐不变。
输出固定（时间写死），同样内容 sha1 不变。"""
import hashlib, io, json, sys, zipfile
from PIL import Image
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
png = io.BytesIO()
im.save(png, 'PNG')
vanilla = {'type': 'minecraft:model', 'model': 'minecraft:item/copper_pickaxe'}
J = lambda o: json.dumps(o, ensure_ascii=False, indent=1).encode()
files = {
    'pack.mcmeta': J({'pack': {'description': '圣光之城', 'min_format': 80, 'max_format': 200}}),
    'pack.png': png.getvalue(),
    'assets/minecraft/items/copper_pickaxe.json': J({'model': {
        'type': 'minecraft:select', 'property': 'minecraft:custom_model_data', 'index': 0,
        'cases': [{'when': 'sg:hezuichu', 'model': {'type': 'minecraft:model', 'model': 'sg:item/hezuichu'}}],
        'fallback': vanilla}}),
    'assets/sg/models/item/hezuichu.json': J({'parent': 'minecraft:item/handheld', 'textures': {'layer0': 'sg:item/hezuichu'}}),
    'assets/sg/textures/item/hezuichu.png': png.getvalue(),
}
with zipfile.ZipFile(sys.argv[1], 'w', zipfile.ZIP_DEFLATED) as z:
    for n, d in files.items():
        i = zipfile.ZipInfo(n, (2026, 12, 31, 0, 0, 0))
        i.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(i, d)
print(hashlib.sha1(open(sys.argv[1], 'rb').read()).hexdigest())
