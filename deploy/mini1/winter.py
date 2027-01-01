"""北桥两条支线。除桥头的六根栏杆，只在虚空里增建。"""
import math


def build(old):
    blocks = {}

    def put(x, y, z, b):
        blocks[x, y, z] = b

    def box(x1, y1, z1, x2, y2, z2, b):
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                for z in range(z1, z2 + 1):
                    put(x, y, z, b)

    def sign(x, z, name, sub):
        put(x, 65, z, 'spruce_sign[rotation=0]{front_text:{has_glowing_text:1b,color:"yellow",'
            'messages:["","' + name + '","' + sub + '",""]}}')

    def lamp(x, z):
        box(x, 65, z, x, 67, z, 'spruce_fence')
        put(x, 68, z, 'ochre_froglight')
        put(x, 69, z, 'spruce_slab')

    def fir(x, z, height):
        for y in range(3, height):
            r = min(3, (height - y + 2) // 2) if y % 2 else 1
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if dx * dx + dz * dz <= r * r:
                        put(x + dx, 64 + y, z + dz, 'spruce_leaves[persistent=true]')
        box(x, 65, z, x, 64 + height - 1, z, 'spruce_log')
        put(x, 64 + height, z, 'sea_lantern')

    def lodge(x, z):
        # 窗边座位、灯和能走进去的双坡木屋
        box(x-5, 64, z-4, x+5, 64, z+4, 'spruce_planks')
        for dx in range(-5, 6):
            for dz in range(-4, 5):
                if abs(dx) != 5 and abs(dz) != 4:
                    continue
                if abs(dx) <= 1 and dz == 4:
                    continue
                for y in range(65, 69):
                    b = 'spruce_planks'
                    if abs(dx) == 5 and abs(dz) == 4:
                        b = 'stripped_spruce_log'
                    elif y in (66, 67) and (abs(dx) == 3 or abs(dz) <= 1):
                        b = 'yellow_stained_glass'
                    put(x+dx, y, z+dz, b)
        for dx in range(-6, 7):
            h = 72 - abs(dx) // 2
            box(x+dx, h, z-5, x+dx, h, z+5, 'dark_oak_planks')
            box(x+dx, h+1, z-5, x+dx, h+1, z+5, 'snow_block')
            if abs(dx) <= 5:
                for side in (-4, 4):
                    box(x+dx, 69, z+side, x+dx, h-1, z+side, 'spruce_planks')
        box(x-3, 65, z-3, x+3, 65, z-3, 'spruce_slab')
        for dx in (-3, 3):
            put(x+dx, 68, z, 'ochre_froglight')
            put(x+dx, 68, z+4, 'ochre_froglight')
        box(x+3, 69, z-2, x+4, 74, z-1, 'stone_bricks')

    for cx, name in [(-32, '雪岭滑道'), (32, '极光冰湖')]:
        # 椭圆雪岛，底部逐层内收。外缘护栏只在南侧栈桥开口。
        def radius(dx, dz):
            return (dx / 25) ** 2 + (dz / 23) ** 2

        for dx in range(-25, 26):
            for dz in range(-23, 24):
                r = radius(dx, dz)
                if r > 1:
                    continue
                x, z = cx+dx, -98+dz
                box(x, 62-int(9*(1-r)), z, x, 63, z, 'stone' if r < .75 else 'packed_ice')
                put(x, 64, z, 'snow_block')
                if radius(abs(dx)+1, abs(dz)+1) > 1 and (dz < 0 or abs(dx) > 2):
                    put(x, 65, z, 'spruce_fence')
                    if (dx + dz) % 7 == 0:
                        put(x, 66, z, 'sea_lantern')
        box(cx-1, 65, -56, cx+1, 65, -56, 'air')
        box(cx-2, 64, -76, cx+2, 64, -57, 'spruce_planks')
        for x in (cx-2, cx+2):
            box(x, 65, -76, x, 65, -57, 'spruce_fence')
            for z in (-60, -67, -74):
                lamp(x, z)
        sign(cx-1, -57, name, '向前直行 ↑')
        for z in range(-95, -76):
            box(cx-1, 64, z, cx+1, 64, z, 'spruce_planks')
            if z % 6 == 0:
                lamp(cx-3, z)
                lamp(cx+3, z)
        for dx, dz in [(-16, -11), (14, -12), (19, 4), (-18, 6), (10, 14), (-9, 15), (6,-18)]:
            fir(cx+dx, -98+dz, 7 + dx % 4)

    # 西岛：两条有护边的冰坡，中间的台阶通向峰顶。末端平缓收进雪地。
    lodge(-44, -98)
    for z in range(-115, -84):
        h = 64 + min(11, max(0, (-z - 87) // 2))
        for dx in range(-2, 10):
            x = -32 + dx
            box(x, 65, z, x, h, z, 'packed_ice')
            if dx in (-2, 2, 5, 9):
                put(x, h+1, z, 'sea_lantern' if z % 4 == 0 else 'snow_block')
            elif dx in (3, 4):
                put(x, h, z, 'spruce_planks')
            else:
                put(x, h, z, 'blue_ice')
    box(-34, 76, -115, -23, 76, -115, 'spruce_fence')
    box(-30, 76, -113, -27, 76, -111, 'air')
    sign(-28, -84, '登顶看雪', '从中间上山')
    for x in (-34, -23):
        box(x, 76, -111, x, 81, -111, 'spruce_log')
    box(-34, 81, -111, -23, 81, -111, 'cyan_concrete')
    box(-34, 82, -111, -23, 82, -111, 'snow_block')
    for x in (-32, -25):
        put(x, 80, -111, 'sea_lantern')

    # 东岛：湖畔小屋、弧形极光和可穿行的冰洞，洞里藏一颗发光星。
    lodge(18, -94)
    for dx in range(-11, 12):
        for dz in range(-10, 11):
            r = (dx/11)**2 + (dz/10)**2
            if r <= 1:
                put(35+dx, 64, -97+dz, 'blue_ice' if r > .80 else 'packed_ice')
    for i in range(29):
        x = 18+i
        z = -110-round(4*math.sin(i/9))
        h = 72+round(2*math.sin(i/3))
        for j, color in enumerate(('cyan', 'light_blue', 'lime', 'purple')):
            put(x, h+j, z, color + '_stained_glass')
        put(x, h-1, z, 'sea_lantern' if i % 3 == 0 else 'light_blue_concrete')
    for x in range(27, 39):
        for z in range(-110, -104):
            box(x, 65, z, x, 70-abs(x-33)//2, z, 'packed_ice')
            put(x, 71-abs(x-33)//2, z, 'snow_block')
    box(28, 65, -109, 37, 67, -106, 'air')
    box(29, 65, -106, 30, 67, -105, 'air')
    box(36, 65, -106, 37, 67, -105, 'air')
    box(32, 66, -110, 34, 66, -110, 'ochre_froglight')
    box(33, 65, -110, 33, 67, -110, 'ochre_froglight')
    sign(36, -86, '极光下的星', '沿湖寻找冰洞')

    for pos in list(blocks):
        x, y, z = pos
        if pos in old:
            if not (y == 65 and z == -56 and 31 <= abs(x) <= 33 and old[pos] == 'spruce_fence'):
                raise ValueError(f'施工碰到原建筑 {pos} {old[pos]}')
        elif blocks[pos] == 'air':
            del blocks[pos]
    return blocks
