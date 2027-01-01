"""抽奖的樱花外观：樱刃（剑、斧）、樱花长枪，会动的贴图；还有挥砍的花弧、命中时绽开的樱花（插件 SG-Choujiang 的 Sakura 放出来）。
武器贴图 48×48，坐标和 art.py 一样按 32 格算：u 从握把到尖端（0~45），v 是左右。一圈 16 帧，接得上头尾。"""
import math
from PIL import Image
H = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
P = lambda *s: [H(x) for x in s]
PINK = P('9c1a5c', 'e8327e', 'ff62a4', 'ff94c2', 'ffc4dc', 'ffeef6')   # 拿在手里侧面会被游戏调暗，所以颜色要艳
WOODS = P('3a1424', '6a2c40', '984a5c', 'c8707c')
GOLD = P('a8641c', 'f0b840', 'fff0a8')
LINE, N, S = H('7c0f48'), 16, 48
hyp, pi, sin, cos = math.hypot, math.pi, math.sin, math.cos


def flower(x, y, r, turn=0.0, light=1):
    """一朵五瓣樱花，落在里面返回颜色。花瓣尖上有缺口。"""
    d = hyp(x, y)
    if d > r:
        return None
    if d < r * .2:
        return GOLD[2 if d < r * .1 else 1]
    a = (math.atan2(x, y) + turn) % (2 * pi / 5) - pi / 5
    w = cos(a * 2.5) ** .55 if abs(a) < pi / 5 else 0
    edge = r * (.5 + .5 * w) - max(0, 1 - abs(a) * 9) * r * .16
    if d > edge:
        return None
    if r > 3 and abs(a) < .1 and d < r * .62:
        return PINK[2]
    if r > 3 and d < r * .36:
        return PINK[1 if abs(a) > .3 else 2]
    k = d / edge
    return PINK[min(5, (3 if k < .6 else 4 if k < .86 else 5 if light else 4) - (1 if abs(a) > .5 else 0))]


def petal(x, y, r, turn):
    """一片飘着的花瓣。"""
    u, v = x * cos(turn) + y * sin(turn), -x * sin(turn) + y * cos(turn)
    if abs(v) < r * .62 * (1 - (u / r) ** 2) and abs(u) < r and not (u > r * .6 and abs(v) < r * .12):
        return PINK[5 if v > r * .15 else 4 if u > -r * .3 else 3]


def drift(t, seed, lo, hi, side):
    """花瓣绕着武器往上飘：返回 u、v、转角、大小。"""
    k = (t + seed * .618) % 1
    return lo + (hi - lo) * k, side * sin(2 * pi * (k + seed * .37)), 2 * pi * (k + seed * .3), 2.3 * min(1, 5 * k, 5 * (1 - k))


def frames(f, line=LINE, flip=False, petals=(5, 8, 42, 8)):
    """f(u, v, t) 画武器，再加飘的花瓣，拼成一长条动图。"""
    n, lo, hi, side = petals
    out = Image.new('RGBA', (S, S * N))
    for k in range(N):
        t, im, px = k / N, Image.new('RGBA', (S, S)), {}
        fly = [drift(t, i, lo, hi, side * (1 if i % 2 else -1)) for i in range(n)]
        for j in range(S):
            for i in range(S):
                x, y = (i + .5) / 1.5, 32 - (j + .5) / 1.5
                u, v = (x + y) / math.sqrt(2), (x - y) / math.sqrt(2)
                c = f(u, v, t)
                if c:
                    px[i, j] = c
                    im.putpixel((i, j), c)
        for (i, j) in list(px):
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (i + a, j + b)
                if p not in px and 0 <= p[0] < S and 0 <= p[1] < S:
                    im.putpixel(p, line)
        for fu, fv, turn, r in fly:
            for j in range(S):
                for i in range(S):
                    x, y = (i + .5) / 1.5, 32 - (j + .5) / 1.5
                    u, v = (x + y) / math.sqrt(2) - fu, (x - y) / math.sqrt(2) - fv
                    if r > .5 and abs(u) < 3 and abs(v) < 3:
                        c = petal(u, v, r, turn)
                        if c:
                            im.putpixel((i, j), c)
        out.paste(im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else im, (0, S * k))
    return out


def shine(u, v, t, lo, hi):
    """一道白光沿着刃往上走。"""
    k = lo + (hi - lo + 10) * t - 5
    return abs(u + v * .8 - k) < 1.5


def branch(u, v, lo, hi, w, t):
    """樱枝做的柄：深色木纹，缠一道粉绸。"""
    if lo <= u <= hi and abs(v) <= w:
        if (u + v * 1.2) % 5.2 < 1.3:
            return PINK[3 if v < 0 else 2]
        return WOODS[3 if v < -w * .4 else 2 if v < w * .35 else 1]


def ribbon(u, v, u0, t, ln=9, s=1):
    """系在上面飘动的粉绸带。"""
    for k, (bend, c) in enumerate(((1, 2), (1.55, 1))):
        d = s * v
        if 0 < d < ln:
            mid = u0 - d * .55 * bend + sin(d * .75 - 2 * pi * t + k) * .9 * d / ln
            if abs(u - mid) < .95 - d / ln * .35:
                return PINK[c + (1 if sin(d * .9 - 2 * pi * t) > .2 else 0)]


def jian(u, v, t):                                # 樱刃 · 剑：微弯的粉刃，樱花护手
    c = flower(u - 14, v, 6.3, .3)
    if c:
        return c
    c = flower(u - 3.4, v, 2.9, t * 0)
    if c:
        return c
    bend = -((u - 15) / 28) ** 2 * 2.6 + .6
    w = v - bend
    if 15 < u < 44.5:
        half = 2.9 if u < 37.5 else 2.9 * ((44.5 - u) / 7) ** .7
        lo = -half if u < 37.5 else -half * .6
        if lo < w < half:
            if shine(u, w, t, 15, 44):
                return PINK[5]
            for k, (fu, fr) in enumerate(((22.5, 2.1), (29.5, 1.8), (35.5, 1.5))):       # 刃上刻的小樱花
                c = flower(u - fu, w - .5, fr, k)
                if c and c not in GOLD:
                    return PINK[5 if c == PINK[5] else 4]
            if w > half - .95:
                return PINK[5]
            if w < lo + .9:
                return PINK[1]
            return PINK[3 if w > .6 else 2]
    return ribbon(u, v, 4, t, 8, 1) or branch(u, v, 4, 13, 1.35, t)


def fu(u, v, t):                                  # 樱刃 · 斧：斧刃是一片大花瓣
    c = flower(u - 27.5, v, 5, .2 + 0 * t)
    if c:
        return c
    if -13 < v < -1:
        k = (-v - 1) / 12
        half = 2.2 + 9.4 * k ** 1.15
        r = hyp(u - 27.5, v)
        if abs(u - 27.5) < half and r < 12.8 - max(0, 1 - abs(u - 27.5) / 1.6) * 2.4:
            if shine(u, 0, t, 18, 37):
                return PINK[5]
            if r > 11 or abs(u - 27.5) > half - .9 and k > .35:
                return PINK[5]
            if abs((u - 27.5) / half) % .36 < .07 and r > 6:                                # 花瓣脉络
                return PINK[1]
            return PINK[4 if r > 9.2 else 3 if u > 27.5 else 2]
    if 2 < v < 9 and abs(u - 27.5 + (v - 2) * .2) < 3.3 * (1 - ((v - 2) / 7) ** 1.4):       # 背后的小花瓣
        return PINK[3 if u > 27.5 else 1]
    for fx, fy, r in ((16, 2.6, 2.7), (9.5, -2.4, 2.3)):
        c = flower(u - fx, v - fy, r, fx)
        if c:
            return c
    return ribbon(u, v, 23.5, t, 8, 1) or branch(u, v, 2.5, 34, 1.35, t)


def qiang_head(u, v, t, at, size=1.0):
    """枪头：花苞形的长刃，根上一朵大樱花。at 是花心。"""
    c = flower(u - at, v, 4.6 * size, .3)
    if c:
        return c
    k = (u - at - 2 * size) / (12.5 * size)
    if 0 < k < 1:
        half = 3.6 * size * sin(pi * k ** .62) ** .8
        if abs(v) < half:
            if shine(u, v, t, at, at + 14 * size) or abs(v) > half - .8:
                return PINK[5 if v < 0 else 4]
            return PINK[1 if abs(v) < .5 else 3 if v < 0 else 2]
    for s in (-1, 1):                             # 两侧翘起的花瓣
        x, y = u - at - 2.5 * size, s * v - 2.6 * size
        if 0 < y < 4.4 * size and abs(x - y * .75) < 1.7 * size * (1 - (y / (4.4 * size)) ** 2):
            return PINK[3 if s < 0 else 2]


def qiang(u, v, t):                               # 樱花长枪（背包图标）
    return (qiang_head(u, v, t, 29.5) or ribbon(u, v, 25.5, t, 8, 1) or ribbon(u, v, 25.5, t + .4, 7, -1)
            or flower(u - 3, v, 2.6, 1) or branch(u, v, 3, 29, 1.15, t))


def qiang_hand(u, v, t):                          # 拿在手里的长图，画得细
    return (qiang_head(u, v, t, 36, .66) or ribbon(u, v, 33.5, t, 5.5, 1) or ribbon(u, v, 33.5, t + .4, 5, -1)
            or flower(u - 1.8, v, 1.9, 1) or branch(u, v, 1.5, 36, .72, t))


def hua(k):
    """绽开的樱花 64×64，第 k 帧（0~5）：从花苞到全开再散。"""
    im = Image.new('RGBA', (64, 64))
    r = (11, 21, 28, 30, 31, 31.5)[k]
    for j in range(64):
        for i in range(64):
            x, y = i - 31.5, 31.5 - j
            d, a = hyp(x, y), (255, 255, 250, 215, 140, 60)[k]
            c = flower(x, y, r, k * .09)
            if c and k >= 4 and d < r * (.35 if k == 4 else .7):
                c = None                          # 花心先散，留一圈花瓣
            if c:
                im.putpixel((i, j), c[:3] + (a,))
            elif k > 1:                           # 外面一圈光点
                b = (math.atan2(x, y) + k * .09) % (pi / 5) - pi / 10
                if abs(d - min(31, r * .92 + k * .6)) < 1.2 and abs(b) * d < 1.3:
                    im.putpixel((i, j), PINK[4][:3] + (a,))
    return im


def zhan(k):
    """挥砍的花弧 64×64，第 k 帧（0~5）：从右扫到左，尾巴碎成花瓣。弧口朝下，圆心在中间偏下。"""
    im = Image.new('RGBA', (64, 64))
    head, tail = (-20, 25, 62, 78, 80, 80)[k], (-80, -78, -60, -25, 15, 45)[k]
    for j in range(64):
        for i in range(64):
            x, y = i - 31.5, 34 - j
            d, a = hyp(x, y), -math.degrees(math.atan2(x, y))
            if not tail < a < head:
                continue
            p = (a - tail) / max(1, head - tail)  # 0 是尾巴，1 是刀尖
            m = (a + 80) / 160
            w = 13 * sin(pi * min(1, max(0, m))) ** .7 * (.25 + .75 * p)
            out = 31
            if out - w < d < out:
                e = (out - d) / w
                c = PINK[5 if e < .16 else 4 if e < .34 else 3 if e < .62 else 2]
                al = int((255 if e < .34 else 225 if e < .62 else 150) * min(1, .25 + p) * (1, 1, 1, .85, .6, .35)[k])
                if p < .45 and (int(a * .35 + 90) * 7 + int(d * .5) * 5) % 5 < 2:
                    continue
                im.putpixel((i, j), c[:3] + (al,))
    for n in range(9):                            # 甩出去的花瓣
        b = math.radians(-70 + n * 17.5)
        if tail - 25 < -math.degrees(b) < head and k > 0:
            r = 20 + (n * 7) % 10 + k * .6
            cx, cy = r * sin(b), r * cos(b)
            for j in range(64):
                for i in range(64):
                    c = petal(i - 31.5 - cx, 34 - j - cy, 2.6, n * 1.3 + k * .5)
                    if c:
                        im.putpixel((i, j), c[:3] + ((255, 255, 255, 230, 170, 100)[k],))
    return im


WEAPONS = {'yh_jian': (jian, False, (5, 8, 44, 8)), 'yh_fu': (fu, False, (5, 8, 42, 9)), 'yh_qiang': (qiang, False, (4, 8, 42, 8)),
           'yh_qiang_hand': (qiang_hand, True, (5, 16, 45, 5))}


def weapon(name):
    f, flip, petals = WEAPONS[name]
    return frames(f, flip=flip, petals=petals)


if __name__ == '__main__':                        # python yinghua.py 预览.png
    import sys
    o = Image.new('RGB', (4 * 340, 340 + 340 + 220 * 2), (70, 90, 76))
    for n, w in enumerate(WEAPONS):
        im = weapon(w)
        for row, k in enumerate((0, 6)):
            a = im.crop((0, k * S, S, k * S + S)).resize((336, 336), 0)
            o.paste(a, (n * 340, row * 340), a)
    for k in range(6):
        for row, g in enumerate((hua, zhan)):
            a = g(k).resize((216, 216), 0)
            o.paste(a, (k * 225, 680 + row * 220), a)
    o.save(sys.argv[1])
