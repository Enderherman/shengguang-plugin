"""世界 BOSS 场地（中心 0 274 300，半径 40）嵌发光方块。只把原来的整方块换成发光方块，不加新的凸起，不挡路。
W: {(x,y,z): 方块名}；返回 {(x,y,z): (旧方块, 新方块)}"""
import math
Y, CX, CZ, R = 274, 0, 300, 40
OK = {'smooth_quartz', 'quartz_bricks', 'chiseled_quartz_block', 'gold_block', 'quartz_pillar', 'magma_block'}

def plan(W):
    out = {}
    def put(x, y, z, new):
        old = W.get((x, y, z), 'air').split('[')[0]
        if old in OK: out[(x, y, z)] = (old, new)
    def pol(r, a): return round(CX + r * math.cos(math.radians(a))), round(CZ + r * math.sin(math.radians(a)))
    F = Y - 1
    warm, cool = 'ochre_froglight', 'sea_lantern'
    # 地面：八条金线上的暖灯，金线之间的白灯
    for a in range(0, 360, 45):
        for r in (3, 10, 18, 26, 34): put(*[(p := pol(r, a))[0], F, p[1]], warm)
        for r in (13, 21, 25, 36): put(*[(p := pol(r, a + 22.5))[0], F, p[1]], cool)
    for a in range(0, 360, 15): put(*[(p := pol(38, a + 7.5))[0], F, p[1]], warm)
    for a in range(0, 360, 45):
        for d in (10, -10):
            put(*[(p := pol(30, a + d))[0], F, p[1]], cool)
    # 三个高台：顶面四角
    for tx, tz in ((24, 300), (-24, 300), (0, 276)):
        for dx in (-2, 2):
            for dz in (-2, 2): put(tx + dx, Y + 1, tz + dz, warm)
    # 外圈「岩浆槽」：玻璃下面隔几格换一段菌光体
    for (x, y, z), v in W.items():
        if y == Y - 2 and v == 'magma_block' and int((math.degrees(math.atan2(z - CZ, x - CX)) + 360) / 3) % 3 == 0:
            put(x, y, z, 'shroomlight')
    # 八根大柱：每面正中一列灯
    for k in range(8):
        px, pz = pol(30, 22.5 + 45 * k)
        for h in (2, 7, 18, 23, 28, 33, 39):
            for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                put(px + dx // 2, Y + h, pz + dz // 2, warm)
    # 外墙：窗与窗之间的墙垛上、窗下各一列灯（只嵌朝里那层）
    for k in range(16):
        for a, hs in ((22.5 * k, (3, 9, 15, 21, 27, 34, 40)), (22.5 * k + 11.25, (3, 34, 41))):
            r = 43.0
            while r < 47:
                x, z = pol(r, a)
                if W.get((x, Y + 1, z)): break
                r += 0.25
            for h in hs: put(x, Y + h, z, warm if a % 45 else cool)
    return out
