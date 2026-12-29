"""食肆换楼梯、珍宝阁补楼梯：改图纸最后一截，并出食肆的现场修补表。用法 louti.py <仓库 deploy/surv1> <输出目录>"""
import gzip, sys, os, glob
SRC, OUT = sys.argv[1:3]
ST = lambda f: f"spruce_stairs[facing={f},half=bottom,shape=straight,waterlogged=false]"
PL, FL, LT = "spruce_planks", "dark_oak_planks", "lantern[hanging=true,waterlogged=false]"
def load(n):
    g, last = {}, None
    for f in sorted(glob.glob(f'{SRC}/taoyuan*_1225/plugins/SG-Taoyuan/blueprints/{n}_*.txt.gz')):
        last = []
        for l in gzip.open(f, 'rt', encoding='utf-8'):
            a = l.rstrip('\n').split(' ', 3)
            if len(a) == 4: k = tuple(map(int, a[:3])); g[k] = a[3]; last.append((k, a[3]))
    return g, dict(last)
def flight(b, cells, f, y0, under):   # cells：每一级的 (x,z) 列表
    for i, row in enumerate(cells):
        for x, z in row:
            b[x, y0 + i, z] = ST(f)
            for y in range(under, y0 + i): b[x, y, z] = PL
def fence(b, pts, y):
    P = set(pts)
    for x, z in P:
        s = dict(east=(x+1, z) in P, north=(x, z-1) in P, south=(x, z+1) in P, west=(x-1, z) in P)
        b[x, y, z] = "dark_oak_fence[" + ",".join(f"{k}={str(v).lower()}" for k, v in s.items()) + ",waterlogged=false]"
def shisi():
    b = {}
    for z in range(68, 73):
        for y in range(66, 70): b[-24, y, z] = "air"
    for z in range(67, 73): b[-24, 70, z] = FL
    flight(b, [[(-22, z), (-21, z)] for z in range(68, 73)], "south", 66, 66)
    for z in range(68, 72):
        for x in (-22, -21): b[x, 70, z] = "air"
    b[-21, 69, 69] = "air"; b[-19, 69, 69] = LT
    fence(b, [(x, z) for x in (-23, -20) for z in range(67, 72)] + [(-22, 67), (-21, 67)], 71)
    b[-24, 66, 72] = "potted_bamboo"
    return b
def zhenbao():
    b = {}
    flight(b, [[(x, 13), (x, 14)] for x in range(-43, -48, -1)], "west", 66, 66)
    for x in (-46, -45, -44):
        for z in (13, 14): b[x, 70, z] = "air"
    fence(b, [(x, z) for x in (-46, -45, -44) for z in (12, 15)], 71)
    flight(b, [[(-43, z)] for z in range(12, 19)], "south", 71, 71)
    for z in range(14, 18): b[-43, 77, z] = "air"
    fence(b, [(-44, z) for z in range(13, 18)] + [(-42, z) for z in range(13, 18)] + [(-43, 13)], 78)
    for x, z in ((-47, 12), (-47, 20), (-42, 20)): b[x, 76, z] = LT
    for z in range(15, 18):
        for y in (71, 72): b[-49, y, z] = "bookshelf"
    for z in (13, 19): b[-47, 78, z] = LT.replace("true", "false")
    return b
os.makedirs(OUT + '/blueprints', exist_ok=True)
pre = lambda s: s if s.startswith('minecraft:') else 'minecraft:' + s
for n, fn in (("shisi", shisi), ("zhenbao", zhenbao)):
    g, last = load(n); b = {k: pre(v) for k, v in fn().items()}
    if n == "shisi":
        with open(OUT + '/shisi_fix.txt', 'w', encoding='utf-8', newline='\n') as f:   # x y z 旧 新
            for k, v in sorted(b.items(), key=lambda t: (t[0][1], t[0])):
                old = g.get(k, 'minecraft:air')
                if old != v: f.write(f"{k[0]} {k[1]} {k[2]} {old} {v}\n")
    else:
        for k, v in b.items():
            o = g.get(k, 'minecraft:air')
            if o.split('[')[0] not in ('minecraft:air', 'minecraft:dark_oak_planks'): print('盖掉', n, k, o, v)
    last.update(b)
    raw = ''.join(f"{x} {y} {z} {v}\n" for (x, y, z), v in sorted(last.items(), key=lambda t: (t[0][1], t[0][0], t[0][2])))
    with open(f'{OUT}/blueprints/{n}_5.txt.gz', 'wb') as h, gzip.GzipFile('', 'wb', 9, h, 0) as z: z.write(raw.encode())
