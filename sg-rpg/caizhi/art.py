"""画圣光武器和工具的贴图（32×32）。沿对角线的坐标画：u 从握把到尖端，v 是左右（正的在右下）。"""
import math
from PIL import Image
S = 32
H = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
GOLD = [H(x) for x in ('6b3f12', 'b9771f', 'eab03c', 'ffdf7a', 'fff6c8')]
WHITE = [H(x) for x in ('8d7a52', 'cdbb86', 'f1e6bd', 'fffbe6', 'ffffff')]
GRIP = [H(x) for x in ('1d2a55', '2f4a8c', '4d74c4')]
GEM = [H(x) for x in ('0f6fae', '35c3f2', 'd5fbff')]
WOOD = [H(x) for x in ('3a2510', '6b4720', '94682f')]
STEEL = [H(x) for x in ('3c4350', '6d7787', 'a3aebb', 'dbe4ea')]
OBS = [H(x) for x in ('1c1626', '2f2740', '4a3f60')]
FIRE = [H(x) for x in ('c23a0a', 'ff8a1c', 'ffe36a')]
EMER = [H(x) for x in ('0c6b34', '1fb95b', '7ff0a0')]
DIAM = [H(x) for x in ('157f86', '36cfc9', 'b5fff6')]
LEAF = [H(x) for x in ('2c5a1a', '4f9a2c', '95d455')]
STONE = [H(x) for x in ('4b4238', '7d6c58', 'ab9779', 'd9c7a2')]
GOLDLINE, DARK = H('4a2a0c'), H('16121c')


def draw(f, line):
    """f(u,v,x,y) 返回颜色或 None；空的地方挨着有色的就描边。"""
    im = Image.new('RGBA', (S, S))
    for y in range(S):
        for x in range(S):
            a, b = x + .5, S - y - .5
            c = f((a + b) / math.sqrt(2), (a - b) / math.sqrt(2), x, y)
            if c:
                im.putpixel((x, y), c)
    out = im.copy()
    for y in range(S):
        for x in range(S):
            if im.getpixel((x, y))[3] == 0 and any(
                    0 <= x + i < S and 0 <= y + j < S and im.getpixel((x + i, y + j))[3]
                    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out.putpixel((x, y), line)
    return out


def grip(u, v, lo, hi, w=1.3, pal=GRIP, wrap=True):
    if lo <= u <= hi and abs(v) <= w:
        if wrap and int(u / 1.42) % 3 == 0:
            return GOLD[2] if pal is GRIP else pal[0]
        return pal[2] if v < -.3 else pal[1] if v < .6 else pal[0]


def gem(u, v, cu, cv, r=1.9, pal=GEM):
    d = math.hypot(u - cu, v - cv)
    if d <= r:
        return pal[2] if (u - cu) - (v - cv) > .9 else pal[1] if d < r * .75 else pal[0]


def sword(u, v, x, y):
    c = gem(u, v, 14.6, 0) or gem(u, v, 3.2, 0, 1.6)
    if c: return c
    # 护手：往上翘的一对翅膀
    c0 = 14 + (abs(v) / 7.5) ** 2 * 5
    if abs(v) <= 8.5 and abs(u - c0) <= 1.9 - abs(v) * .1:
        return GOLD[4] if u - c0 > .5 else GOLD[2] if u - c0 > -.8 else GOLD[1]
    if 15 < u <= 43:
        w = 2.9 if u < 38 else 2.9 * (43 - u) / 5
        if abs(v) <= w:
            if abs(v) < .75 and u < 37: return GOLD[2]
            return WHITE[4] if v < -1.4 else WHITE[3] if v < 0 else WHITE[2] if v < 1.6 else WHITE[1]
    return grip(u, v, 4.5, 13)


def axe(u, v, x, y):
    c = gem(u, v, 30, 0, 1.9)
    if c: return c
    # 左上大刃，右下小尖
    if -14 <= v <= -1.4:
        t = (-v - 1.4) / 12.6
        half = 2.6 + 8.2 * t ** 1.4
        if abs(u - 30) <= half and math.hypot(u - 30, v) <= 14:
            r = math.hypot(u - 30, v)
            if r > 12.3: return WHITE[4]
            if r > 10.6: return WHITE[2]
            if 5.6 < r < 7: return GOLD[4]
            return GOLD[3] if u > 30 else GOLD[2]
    if 1.4 <= v <= 8.5 and abs(u - 30 + (v - 1.4) * .25) <= 3 * (8.6 - v) / 7.2:
        return GOLD[3] if u > 30 else GOLD[1]
    if 26.5 <= u <= 33.5 and abs(v) <= 1.9: return GOLD[2] if v < 0 else GOLD[1]
    if 33.5 < u <= 37 and abs(v) <= (37.2 - u) * .5: return WHITE[3]
    return gem(u, v, 3.2, 0, 1.6) or grip(u, v, 4.5, 26.5)


def mace(u, v, x, y):
    c = gem(u, v, 33, 0, 2.6)
    if c: return c
    if 26.5 <= u <= 39.5 and abs(v) <= 6.6:
        edge = min(u - 26.5, 39.5 - u, 6.6 - abs(v))
        if min(u - 26.5, 39.5 - u) + (6.6 - abs(v)) < 2.2: return None
        if abs(v) > 4.4 and int(u - 26.5) % 4 == 3: return GOLD[0]
        if edge < 1.5: return GOLD[4] if v < 0 or u > 38 else GOLD[1]
        if abs(v) < 4: return WHITE[4] if v < -1.2 else WHITE[2] if v < 1.5 else WHITE[1]
        return GOLD[3] if v < 0 else GOLD[2]
    if 39.5 < u <= 42.5 and abs(v) <= (42.8 - u) * .7: return GOLD[4]
    if 24.6 <= u < 26.5 and abs(v) <= 3: return GOLD[2]
    return gem(u, v, 6, 0, 1.6) or grip(u, v, 7, 24.6)


def spear(k):
    """k：整根缩放，手持图要长。"""
    def f(u, v, x, y):
        c = gem(u, v, 31.2, 0, 1.6)
        if c: return c
        if 32 < u <= 44:
            w = 3.3 * (1 - abs(u - 35) / 3.4 * .3) if u < 35 else 3.3 * (44 - u) / 9
            if abs(v) <= w:
                if abs(v) < .7: return GOLD[2]
                return WHITE[4] if v < 0 else WHITE[2] if v < 1.6 else WHITE[1]
        c0 = 30.5 + (abs(v) / 5) ** 2 * 3
        if abs(v) <= 5.2 and abs(u - c0) <= 1.3: return GOLD[4] if v < 0 else GOLD[2]
        if 1 <= u <= 3 and abs(v) <= 1.2: return GOLD[3]
        if 3 < u < 30 and abs(v) <= 1.0:
            return GOLD[2] if int(u / 1.42) % 5 == 0 else WHITE[3] if v < 0 else WHITE[1]
    return f


def trident(u, v, x, y):
    c = gem(u, v, 29.5, 0, 1.7)
    if c: return c
    for cv, top in ((0, 42), (-5.5, 37.5), (5.5, 37.5)):
        if 30 <= u <= top and abs(v - cv) <= min(1.25, (top - u) * .55 + .2):
            return WHITE[4] if u > top - 3.5 else GOLD[4] if v < cv else GOLD[2]
        if cv and top - 4.6 <= u <= top - 3 and 0 <= (v - cv) * (1 if cv > 0 else -1) <= 2.4: return GOLD[3]
    if 28.2 <= u <= 30.8 and abs(v) <= 6.5: return GOLD[3] if u > 29.5 else GOLD[1]
    return grip(u, v, 2, 28.2, 1.1)


def pick(head, handle, span=15, thick=2.3, drop=.032, mid=None):
    def f(u, v, x, y):
        if mid:
            c = mid(u, v)
            if c: return c
        c0 = 34.5 - drop * v * v
        w = thick * (1 - (abs(v) / span) ** 2 * .75)
        if abs(v) <= span and abs(u - c0) <= w:
            return head(u - c0, v, w, x, y)
        return grip(u, v, 3, 32.5, 1.3, handle)
    return f


def smelt(d, v, w, x, y):
    crack = (x * 7 + y * 5) % 11
    if abs(v) > 10: return FIRE[2] if abs(v) > 12.6 else FIRE[1]
    if crack in (0, 4) or abs(d) < .5 and int(abs(v)) % 4 == 1: return FIRE[1] if crack else FIRE[2]
    return OBS[2] if d > .9 else OBS[1] if d > -.6 else OBS[0]


def dual(d, v, w, x, y):
    pal = EMER if v < 0 else DIAM
    return pal[2] if d > .7 else pal[1] if d > -.8 else pal[0]


def quarry(d, v, w, x, y):
    if abs(v) > 11: return STEEL[3]
    if abs(v) > 9.6: return STEEL[1]
    if (x + y * 2) % 9 == 0: return STONE[0]
    return STONE[3] if d > 1.6 else STONE[2] if d > 0 else STONE[1] if d > -1.6 else STONE[0]


def fell(u, v, x, y):
    if 26.6 <= u <= 35.4 and abs(v) <= 1.9: return LEAF[2] if v < -.4 else LEAF[1]
    if -14 <= v <= -1.9:
        t = (-v - 1.9) / 12.1
        if abs(u - 31 + 2.5 * t) <= 3 + 6.2 * t ** 1.3:
            if t > .86: return STEEL[3]
            if t > .72: return STEEL[2]
            if t < .3 and abs(u - 31) < 1.6: return LEAF[2]
            return STEEL[1] if u > 31 else STEEL[0]
    if 1.9 <= v <= 5 and abs(u - 31) <= 2.6: return STEEL[1] if u > 31 else STEEL[0]
    # 柄上缠一圈藤
    if 3 <= u < 26.6 and abs(v) <= 1.9 and abs(v - 1.5 * math.sin(u * .75)) < .75 and u > 9: return LEAF[1]
    return grip(u, v, 3, 26.6, 1.3, WOOD, False)


def bow(src):
    """弓和弩照原版每一帧的轮廓上色：越亮越靠近白金；弦和箭不动。"""
    im = src.convert('RGBA').resize((S, S), 0)
    out = Image.new('RGBA', (S, S))
    solid = lambda x, y: 0 <= x < S and 0 <= y < S and im.getpixel((x, y))[3] > 0
    ramp = [GOLDLINE] + GOLD
    for y in range(S):
        for x in range(S):
            r, g, b, a = im.getpixel((x, y))
            if not a: continue
            lum = (r * 3 + g * 5 + b * 2) / 10
            if max(r, g, b) - min(r, g, b) < 24:   # 灰的：弦、铁件、箭头
                out.putpixel((x, y), (r, g, b, a) if lum > 110 else [GRIP[0], GRIP[1], GRIP[2]][min(2, int(lum / 38))])
                continue
            i = min(5, max(0, int(lum / 24) + (1 if lum > 48 else 0)))
            c = ramp[i]
            if i and not solid(x - 1, y) and i < 5: c = ramp[i + 1]
            out.putpixel((x, y), c)
    return out


ART = {
    'shengguang_jian': (sword, GOLDLINE), 'shengguang_fu': (axe, GOLDLINE), 'shengguang_chui': (mace, GOLDLINE),
    'shengguang_mao': (spear(1), GOLDLINE), 'shengguang_ji': (trident, GOLDLINE),
    'ronglu_gao': (pick(smelt, OBS, mid=lambda u, v: gem(u, v, 34.5, 0, 2, FIRE)), DARK),
    'shuangmo_gao': (pick(dual, STEEL, mid=lambda u, v: (GOLD[3] if v < 0 else GOLD[2]) if abs(u - 34.2) < 2.6 and abs(v) < 1.7 else None), DARK),
    'kaishan_gao': (pick(quarry, WOOD, 14.5, 4.2, .03, lambda u, v: STEEL[2 if u > 33 else 1] if abs(u - 33) < 4.6 and abs(v) < 2 else None), DARK),
    'famu_fu': (fell, DARK),
}


def spear_hand(src):
    """矛拿在手里的长图：矛头白金，杆子蓝金相间。"""
    im = src.convert('RGBA')
    out = Image.new('RGBA', im.size)
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = im.getpixel((x, y))
            if not a: continue
            lum = (r * 3 + g * 5 + b * 2) / 10
            k = x + y
            if k < 15:
                c = GOLDLINE if lum < 34 else WHITE[1] if lum < 50 else WHITE[3] if lum < 80 else WHITE[4]
            elif k < 19:
                c = GEM[1] if lum > 45 else GOLD[1]
            else:
                c = GOLD[2 if lum > 40 else 1] if k // 2 % 5 == 0 else GRIP[2] if lum > 60 else GRIP[1] if lum > 36 else GRIP[0]
            out.putpixel((x, y), c)
    return out


# 玄铁重盾：正面 28×48，每像素半格。返回 (颜色, 凸起层数, 发不发光, 背面颜色)
IRON = [H(x) for x in ('0d1017', '171c28', '222a3a', '303b50', '45536c')]
RIM = [H(x) for x in ('3a4252', '5e6a7e', '8c9aae', 'c3d0de', 'f0f7fc')]
RUNE = [H(x) for x in ('1466c8', '2fb4ff', 'b8f2ff')]


def shield():
    W, T = 28, 48

    def inside(x, y):
        a = abs(x - 13.5)
        top = 1.5 + a * .55 if a < 6 else 4.8 - (a - 6) * .68
        half = 13.9 - 1.1 * math.sin(math.pi * y / 26) if y < 26 else 13.9 * (1 - ((y - 26) / 22) ** 1.8)
        return 0 <= x < W and top <= y < T and a <= half
    empty = [(x, y) for x in range(-3, W + 3) for y in range(-3, T + 3) if not inside(x, y)]
    out = {}
    for x in range(W):
        for y in range(T):
            if not inside(x, y):
                continue
            a, side = abs(x - 13.5), x - 13.5
            d = min(math.hypot(x - i, y - j) for i, j in empty)
            g, lit = a + abs(y - 19.5) * .8, (side < 0) + (y < 26)       # 左上受光
            if g < 4.3:
                px = (RUNE[2] if g < 1.6 or (side < 0 and y < 19 and g < 3) else RUNE[1] if g < 3.2 else RUNE[0], 4, True)
            elif g < 6.6:
                px = (RIM[(side < 0) + 1 + 2 * (y < 20)], 3, False)
            elif d < 1.5:
                px = (RIM[1 + lit], 2, False)
            elif d < 2.9:
                px = (RIM[2 + lit] if (x * 3 + y) % 9 == 0 else RIM[lit], 2, False)
            elif d < 3.9:
                px = (IRON[0], 0, False)
            elif a < 1.6 and d > 3:
                px = (RIM[3 if side < 0 else 1], 2, False)               # 中脊
            elif any(6.4 < a < 11 and abs(y - c - k * (a - 6)) < .75 for c, k in ((17, -1), (22, 1), (28, 1))) or (
                    1.6 < a < 5 and abs(y - 36.5 + a) < .8):
                px = (RUNE[1] if a < 9 else RUNE[0], 1, True)            # 发光的纹路
            else:
                v = 2 + (side < 0) - (y > 28) + (1 if (y + int(a)) % 8 == 0 else -1 if (y + int(a)) % 8 == 1 else 0)
                px = (IRON[max(1, min(4, v))], 1, False)
            # 背面是拿盾的人一直看着的：钢边、两道铁箍、几笔蓝纹
            ring = abs(y - 13 - a * .25) < 1.1 or abs(y - 32) < 1.1
            back = (RIM[lit] if d < 1.5 else RIM[1 + (a < 7)] if d < 2.9 else IRON[0] if d < 3.9 else
                    RUNE[1] if 3 < a < 9 and abs(y - 8 - (9 - a) * .5) < .8 else RIM[1 if y % 2 else 0] if ring else
                    IRON[1 if int(a) % 4 == 3 else 2 + (y < 24)])
            out[x, y] = px + (back,)
    return out
