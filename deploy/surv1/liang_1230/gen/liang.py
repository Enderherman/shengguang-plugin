"""食肆二楼：拆掉垂到头顶高度的柱头，墙脚换成平的木板，吊灯改用铁链挂到屋顶。用法 liang.py <deploy/surv1>"""
import gzip, sys, glob
S = sys.argv[1]; g = {}; last = {}
def rd(f):
    for l in gzip.open(f, 'rt', encoding='utf-8'):
        a = l.rstrip('\n').split(' ', 3); yield tuple(map(int, a[:3])), a[3]
for i in range(5): g.update(rd(f'{S}/taoyuan_1225/plugins/SG-Taoyuan/blueprints/shisi_{i}.txt.gz'))
last = dict(rd(f'{S}/louti_1229/blueprints/shisi_5.txt.gz')); g.update(last); b = {}
A, P = 'minecraft:air', 'minecraft:dark_oak_planks'
for (x, y, z), v in g.items():
    if v.startswith('minecraft:stripped_mangrove_log') and -23 <= x <= -14 and 57 <= z <= 73:
        if y == 72: b[x, y, z] = A
        if y == 73: b[x, y, z] = P
for x in range(-24, -12):                 # 露在二楼地面上的一层梁换成地板；墙脚一格高的死缝封上
    for z in range(56, 75):
        if g.get((x, 70, z), A).startswith('minecraft:stripped_dark_oak_log'): b[x, 70, z] = P
        if (x in (-24, -13) or z in (56, 74)) and g.get((x, 71, z), A) == A: b[x, 71, z] = P
for z in (61, 65, 69):
    x = next(k[0] for k, v in g.items() if k[1] == 76 and k[2] == z and 'lantern' in v)
    y = 77
    while y == 77 or g.get((x, y, z), A) == A: b[x, y, z] = 'minecraft:iron_chain[axis=y,waterlogged=false]'; y += 1
    print('吊灯', x, z, '铁链到', y - 1, '上面是', g[x, y, z])
with open(f'{S}/liang_1230/fix.txt', 'w', encoding='utf-8', newline='\n') as f:
    for k, v in sorted(b.items(), key=lambda t: (t[0][1], t[0])): f.write(f"{k[0]} {k[1]} {k[2]} {g.get(k, A)} {v}\n")
last.update(b); print(len(b))
raw = ''.join(f"{x} {y} {z} {v}\n" for (x, y, z), v in sorted(last.items(), key=lambda t: (t[0][1], t[0][0], t[0][2])))
with open(f'{S}/liang_1230/blueprints/shisi_5.txt.gz', 'wb') as h, gzip.GzipFile('', 'wb', 9, h, 0) as z: z.write(raw.encode())
# 珍宝阁（还没盖）：二楼、三楼墙脚一格高的死缝也封上
g = {}
for i in range(5): g.update(rd(f'{S}/taoyuan2_1225/plugins/SG-Taoyuan/blueprints/zhenbao_{i}.txt.gz'))
last = dict(rd(f'{S}/louti_1229/blueprints/zhenbao_5.txt.gz')); g.update(last); n = 0
for y in (71, 78):
    for x in range(-52, -37):
        for z in range(8, 25):
            if g.get((x, y, z), A) == A and g.get((x, y + 1, z)) == P: last[x, y, z] = P; n += 1
print('珍宝阁封', n)
raw = ''.join(f"{x} {y} {z} {v}\n" for (x, y, z), v in sorted(last.items(), key=lambda t: (t[0][1], t[0][0], t[0][2])))
with open(f'{S}/liang_1230/blueprints/zhenbao_5.txt.gz', 'wb') as h, gzip.GzipFile('', 'wb', 9, h, 0) as z: z.write(raw.encode())
