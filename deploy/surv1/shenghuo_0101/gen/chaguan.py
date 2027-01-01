"""桃源茶馆：主城祠堂西边的空地，一间大敞厅，中间没有柱子，地上六块深色地板是摆牌桌的位置。只有一截。
用法：先把 taoyuan_1225/gen 和 taoyuan2_1225/gen 放进 PYTHONPATH；chaguan.py <主城 World 的 pkl> <输出图纸 .txt.gz> [预览前缀]"""
import sys, pickle, collections, gzip, json
import anvil
from shisi import Local, STAIR, SLAB, LOG, DARK, LANT
from later import site, room, roof, gable, GLAMP, BARREL, FENCE

L = Local(-34, 64, -18, "south"); W, D = 16, 12; out = []
site(L, W, D, out, front=5)
room(L, 0, W, 0, D, 2, 7, door=8, open_sides="")
roof(L, 0, W, 0, D, 7); gable(L, 0, W, 0, D, 10)
for u in range(1, W):
    for v in range(1, D):
        L.put(u, 7, v, "dark_oak_planks")
for u in (7, 8, 9):                                   # 大门三格宽，中间不留柱子
    for y in range(2, 6): L.put(u, y, 0, "air")
    L.put(u, 6, 0, "dark_oak_planks")
for cu in (4, 8, 12):                                  # 六个桌位：地板换色，和走道一样平；四人麻将的椅子离桌心远，要离墙四格
    for cv in (4, 8):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1): L.put(cu + a, 1, cv + b, "dark_oak_planks")
        L.put(cu, 1, cv, "stripped_cherry_wood[axis=y]")
        L.put(cu, 6, cv, LANT)
# 后墙一排茶柜：都贴着墙，不挡路
P = "decorated_pot[cracked=false,facing=north,waterlogged=false]"
for u, b in zip(range(1, W), ["potted_bamboo", BARREL, BARREL, "bookshelf", "bookshelf", BARREL, "smoker[facing=north,lit=true]", "crafting_table", "water_cauldron[level=3]", BARREL, "bookshelf", "bookshelf", BARREL, BARREL, "potted_cherry_sapling"]):
    L.put(u, 2, D - 1, b)
for u, b in ((2, P), (3, "potted_azalea_bush"), (4, P), (5, "bookshelf"), (6, GLAMP), (10, GLAMP), (11, "bookshelf"), (12, P), (13, "potted_flowering_azalea_bush"), (14, P)):
    L.put(u, 3, D - 1, b)
for u in (1, W - 1): L.put(u, 2, 1, "potted_bamboo")
for u in (-2, W + 2):                                  # 门前两张露天茶桌和花
    L.put(u, 1, -2, "flowering_azalea" if u < 0 else "azalea")
for u in (2, 14):
    L.put(u, 1, -3, FENCE()); L.put(u, 2, -3, "red_carpet")
    L.put(u - 1, 1, -3, STAIR("spruce_stairs", "west")); L.put(u + 1, 1, -3, STAIR("spruce_stairs", "east"))
pts = dict(npc=(8, 2, 10, "north"), gate=(8, 1, -6, "south"), label=(8, 9.2, -2.6, "north"), door=(8, 2, 1, "south"), a=(1, 2, 1, "north"), b=(W - 1, 2, D - 1, "north"))

WD = pickle.load(open(sys.argv[1], "rb")); st = dict(L.b); name = lambda b: b.partition("[")[0]
foot = {(k[0], k[2]) for k in st}; xs = [p[0] for p in foot]; zs = [p[1] for p in foot]
tree = lambda b: name(b).endswith(("_leaves", "_log")) or name(b) in ("bee_nest", "vine")
seen = set(); q = [(x, y, z) for x, z in foot for y in range(65, 95) if name(WD.get(x, y, z)).endswith("_log")]
while q:
    c = q.pop()
    if c in seen: continue
    seen.add(c)
    q += [n for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) for n in [(c[0] + a, c[1] + b, c[2] + d)] if n not in seen and name(WD.get(*n)).endswith("_log")]
X = range(min(xs) - 8, max(xs) + 9); Z = range(min(zs) - 8, max(zs) + 9)
other = [(x, y, z) for x in range(X[0] - 6, X[-1] + 7) for z in range(Z[0] - 6, Z[-1] + 7) for y in range(65, 95) if name(WD.get(x, y, z)).endswith("_log") and (x, y, z) not in seen]
near = lambda c, S, r: any(abs(c[0] - l[0]) + abs(c[1] - l[1]) + abs(c[2] - l[2]) <= r for l in S)
kill = set(seen)
for x in X:
    for z in Z:
        for y in range(65, 95):
            if name(WD.get(x, y, z)).endswith("_leaves") and ((x, z) in foot or near((x, y, z), seen, 6) and not near((x, y, z), other, 5)): kill.add((x, y, z))
odd = collections.Counter()
for x, z in foot:
    for y in range(65, 95):
        b = WD.get(x, y, z)
        if name(b) != "air":
            kill.add((x, y, z))
            if not tree(b): odd[name(b)] += 1
full = {**{k: "air" for k in kill}, **st}
print("范围 x", min(xs), max(xs), "z", min(zs), max(zs), "清掉", len(kill), dict(odd), "地面", collections.Counter(name(WD.get(x, 64, z)) for x, z in foot).most_common(6), "方块", len(full))
YAW = dict(north=180, east=-90, south=0, west=90)
for k, (u, y, v, f) in pts.items():
    x, yy, z = L.pos(u, y, v); print(k, f"{x + .5:g} {yy:g} {z + .5:g} {YAW[L.turn(f)]}")
rows = sorted(full.items(), key=lambda t: (t[0][1], t[0][0], t[0][2]))
with open(sys.argv[2], "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g:
    g.write("".join(f"{x} {y} {z} minecraft:{b}\n" for (x, y, z), b in rows).encode())
if len(sys.argv) > 3:
    import mesh
    WD.a = WD.a.copy()
    for k, b in full.items(): WD.set(*k, b)
    if sys.argv[4:] == ["in"]:                         # 掀掉屋顶看里面
        for k in full:
            if k[1] >= 64 + 7: WD.set(*k, "air")
    cx, cz = (min(xs) + max(xs)) // 2, (min(zs) + max(zs)) // 2
    mesh.build(WD, (cx - 30, cx + 30, 58, 100, cz - 30, cz + 30), sys.argv[3])
