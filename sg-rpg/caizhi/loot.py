"""怪物掉落物的图标（32×32）。坐标原点在图中间，x 向右、y 向上，范围 -16~16；左上受光。"""
import math
from PIL import Image
S = 32
H = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
P = lambda *s: [H(x) for x in s]                 # 一组颜色，从暗到亮
hyp, pi = math.hypot, math.pi
IVORY = P('7d6a4a', 'b59f72', 'dfcf9f', 'f6ecc8', 'fffdf0')
BONE = P('6b6355', '9a9180', 'c6bea9', 'e6e0cd', 'fbf8ec')
ROT = P('2c3a1c', '4c6430', '739048')
FLESH = P('4a1526', '7c2437', 'b04352')
VENOM = P('1f4d12', '3f8c1c', '74d02c', 'c4f86a', 'f3ffd0')
SAC = P('2a1030', '4f1d56', '7c3180', 'ad56a8', 'e09ad2')
POWDER = P('17181c', '2b2d34', '464a54', '6c727e', '9aa1ac')
FIRE = P('7c1606', 'd0390a', 'ff8418', 'ffce3c', 'fff6b8')
GOLD = P('6b3f12', 'b0721c', 'e6a935', 'ffdc72', 'fff7cc')
OLDGOLD = P('3f2c12', '7a5a1e', 'b3882e', 'dcb654', 'f6e096')
BLOOD = P('5a0712', 'a3122a', 'e23a4c', 'ff9aa0')
SHADE = P('0e0a18', '211838', '3a2a60', '5f4596', '9a78dc')
VIOLET = P('3a0f6e', '7226c0', 'ad52f5', 'dda0ff', 'fbeaff')
COPPER = P('5a2614', '93442a', 'c66a44', 'e89a70', 'ffd0ae')
GREY = P('2c3138', '525a64', '808a94', 'b2bcc4', 'e6edf0')
ICE = P('1c5490', '3c8fd0', '7cc8f2', 'bdeafd', 'ffffff')
STAR = P('5c2a8a', '9a4ad0', 'd882f0', 'f8c0fa', 'ffffff')
HOLY = P('a8701c', 'eab53e', 'ffe285', 'fff6cc', 'ffffff')
SKY = P('0f6fae', '35c3f2', 'd5fbff')
PAPER = P('8a6a3c', 'bf9c60', 'e4c98e', 'f7e7ba', 'fffbe6')
ROSE = P('7c1c50', 'c03c86', 'f07cbc')


def shade(pal, k):
    """k 从 0（暗）到 1（亮）。"""
    return pal[max(0, min(len(pal) - 1, int(k * len(pal))))]


def dark(c, k=.38):
    return tuple(int(v * k) for v in c[:3]) + (255,)


def draw(f):
    px = {}
    for j in range(S):
        for i in range(S):
            c = f(i - 15.5, 15.5 - j)
            if c:
                px[i, j] = c
    im = Image.new('RGBA', (S, S))
    for (i, j), c in px.items():
        im.putpixel((i, j), c)
    for j in range(S):
        for i in range(S):
            if (i, j) not in px:
                near = [px[p] for p in ((i, j + 1), (i + 1, j), (i - 1, j), (i, j - 1)) if p in px]
                if near:
                    im.putpixel((i, j), dark(min(near, key=sum)))
    return im


def curve(pts, wide, n=60):
    """贝塞尔曲线变成一条带子。返回 f(x,y) -> (t, 左右 -1~1) 或 None。wide(t) 是半宽。"""
    def at(t):
        q = pts
        while len(q) > 1:
            q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(q, q[1:])]
        return q[0]
    line = [(k / n, at(k / n)) for k in range(n + 1)]

    def f(x, y):
        k = min(range(n + 1), key=lambda k: hyp(x - line[k][1][0], y - line[k][1][1]))
        t, (a, b) = line[k]
        d, w = hyp(x - a, y - b), wide(t)
        if d > w:
            return None
        (c, e), (g, h) = line[max(0, k - 1)][1], line[min(n, k + 1)][1]
        return t, math.copysign(d / max(w, .1), (x - a) * (h - e) - (y - b) * (g - c))
    return f


def ball(x, y, r, pal, hi=True):
    """圆球明暗。"""
    k = .62 + (-x + y) / r * .36 - (hyp(x, y) / r) ** 3 * .25
    if hi and hyp(x + r * .4, y - r * .42) < r * .17:
        return pal[-1]
    return shade(pal, k)


def star(x, y, r, n=5, inner=.45, turn=0):
    """落在 n 角星里返回 0~1（中心 0），否则 None。"""
    a = (math.atan2(x, y) + turn) % (2 * pi / n)
    a = min(a, 2 * pi / n - a)
    p, q = (0, r), (math.sin(pi / n) * r * inner, math.cos(pi / n) * r * inner)
    d = hyp(x, y)
    u, v = math.sin(a) * d, math.cos(a) * d
    k = ((q[0] - p[0]) * (0 - p[1]) - (q[1] - p[1]) * (0 - p[0]))
    m = ((q[0] - p[0]) * (v - p[1]) - (q[1] - p[1]) * (u - p[0])) / k
    return 1 - m if m >= 0 else None


def poly(x, y, pts):
    ok = False
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
            ok = not ok
    return ok


def ribbon(x, y, a, b):
    """奖章上面的绶带，两种颜色。"""
    if 5 < y < 15 and abs(x) < 2 + (y - 5) * .62 and abs(x) > (y - 9) * .55:
        return a[1 if abs(x) % 3.2 < 1.5 else 2] if x < 0 else a[0 if abs(x) % 3.2 < 1.5 else 1] if b is None else b


# —— 各个图标 ——
_fang = curve([(-8, 11), (9, 9), (7, -13)], lambda t: 5.6 * (1 - t) ** .75 + .3)


def yachi(x, y):                                  # 僵尸獠牙：弯牙，牙根带着烂肉
    r = _fang(x, y)
    if r:
        t, v = r
        if t < .2 + .05 * math.sin(v * 7):
            return FLESH[0 if v > .4 else 1 if t < .1 or v > -.3 else 2] if v < .75 else ROT[1]
        if t < .3 + .05 * math.sin(v * 7):
            return ROT[2 if v < 0 else 1]
        return shade(IVORY, .62 - v * .42 - (.12 if int(t * 22) % 4 == 0 and v > 0 else 0))


_bone = curve([(-8, -8), (-1, 0), (7, 6)], lambda t: 3.1)


def gupian(x, y):                                 # 风化骨片：一头是骨节，一头断成尖茬，带裂纹
    k1, k2 = hyp(x + 10.5, y + 6.5), hyp(x + 6.5, y + 11)
    if min(k1, k2) < 3.7:
        d = (x + 10.5, y + 6.5) if k1 < k2 else (x + 6.5, y + 11)
        return ball(d[0], d[1], 3.9, BONE)
    u, v = (x + y) / 1.414, (x - y) / 1.414
    top = 12.5 - [0, 5, 2, 7, 1, 4, 0][int(v + 3.5) % 7] * .9
    if -11 < u < top and abs(v) < 3.3 + .04 * (u - 2) ** 2 * (u > 0) * .5:
        if abs(v - math.sin(u * 1.3) * .9) < .55 and -4 < u < 9:
            return BONE[0]
        if (int(u * 1.3) * 7 + int(v * 2 + 9) * 5) % 17 == 0:
            return BONE[1]
        return shade(BONE, .6 - v * .11)
    if hyp(x - 12, y + 3) < 1.6 or hyp(x - 7.5, y + 7) < 1.3:
        return BONE[3 if x < 11 else 2]


def xiannang(x, y):                               # 毒蛛腺囊：鼓鼓的紫色毒囊，里面绿毒液，下面滴一滴
    r = hyp(x / 1.0, (y + 1) * .92)
    if r < 9.6:
        if r < 6 + .9 * math.sin(math.atan2(y, x) * 5) and y < 3.6 + .6 * math.sin(x):
            return ball(x, y + 1, 7, VENOM, False) if hyp(x - 2, y + 2) > 1.3 and hyp(x + 2.5, y + 4.5) > 1 else VENOM[4]
        return ball(x, y + 1, 10, SAC)
    for s in (-1, 1):                             # 血管一样的筋
        if y > 7 and abs(x - s * (1.5 + (y - 8) * .75)) < 1.5 and y < 14:
            return SAC[3 if s < 0 else 2]
    if abs(x) < 1.8 and 7 < y < 11:
        return SAC[1]
    if (hyp(x - 3, y + 13) < 1.9) or (abs(x - 3) < .8 and -13 < y < -9):
        return VENOM[3 if x < 3 else 2]


def huoyaohe(x, y):                               # 不稳定火药核：黑火药球，裂缝里往外冒火
    r = hyp(x, y + 1.5)
    a = math.atan2(y + 1.5, x)
    if r < 10:
        crack = min(abs(((a - c + pi) % (2 * pi) - pi) * r + math.sin(r * 1.4 + c) * 1.1) for c in (.5, 1.9, 3.2, 4.4, 5.5))
        if r < 2.6:
            return FIRE[4]
        if r < 3.9:
            return FIRE[3]
        if crack < .8 and r < 9.2:
            return FIRE[3 if r < 5.5 else 2 if r < 7.5 else 1]
        if crack < 1.5 and r < 8:
            return FIRE[0]
        if (int(x + 20) * 7 + int(y + 20) * 11) % 9 == 0:
            return POWDER[3]
        return ball(x, y + 1.5, 10.5, POWDER[:4], False)
    for c, d in ((.5, 13), (1.9, 14), (3.2, 13), (1.1, 13.6), (2.6, 14.5)):
        if hyp(x - math.cos(c) * d, y + 1.5 - math.sin(c) * d) < 1.15:
            return FIRE[3 if c < 2 else 2]


def sword_mark(x, y, pal):                        # 徽章上竖着的小剑
    if abs(x) < 1.1 and -2.5 < y < 7.5 - abs(x):
        return pal[4 if x < 0 else 3]
    if abs(x) < 3.6 and -3.6 < y < -2:
        return pal[3]
    if abs(x) < 1.1 and -6.5 < y < -3:
        return pal[2]


def huiji(x, y):                                  # 精英徽记：金边红底盾徽，中间一把剑
    def w(y):
        return 10.5 if y > -1 else 10.5 * (1 - ((-1 - y) / 13) ** 1.9) if y > -14 else -1
    top = 12 - abs(abs(x) - 5.2) * .35
    if y < top and abs(x) <= w(y):
        d = min(top - y, w(y) - abs(x), w(y - 2) - abs(x) + 2)
        if d < 2.3:
            return GOLD[(3 if x < 0 else 1) + (1 if d < 1.1 and y > 0 else 0)]
        if d < 3.2:
            return GOLD[0]
        return sword_mark(x, y - .5, GREY) or BLOOD[2 if x < 0 and y > 1 else 1 if x < 0 or y > 1 else 0]


def wangguan(x, y):                               # 尸王王冠碎片：半个旧金王冠，右边断开，嵌血红宝石
    edge = 7.5 + [0, 2, -1, 2.5, .5, 3, 1][int(y + 20) % 7] * .9
    if x > edge:
        return BONE[1] if False else None
    u = x + 12.5
    if u < 0:
        return None
    if -11 < y < -4.5:                            # 冠圈
        if hyp((x + 4), y + 7.7) < 2.5:
            return BLOOD[3 if x < -4.5 and y > -7.5 else 2 if x < -3.5 else 1]
        if y > -6 or y < -9.6:
            return OLDGOLD[3 if x < 0 else 2]
        return ROT[1] if (int(u) * 5 + int(y + 30) * 3) % 13 == 0 else OLDGOLD[2 if x < -4 else 1]
    k = u % 8.4
    h = 11.5 if u > 8.4 else 7.5
    tip = -4.5 + (1 - abs(k - 4.2) / 4.2) * (h + 4.5)
    if y >= -4.5 and y < tip:
        return OLDGOLD[3 if k < 3.6 else 2 if k < 5 else 1]
    if hyp(k - 4.2, y - h - .6) < 1.9 and u < 17:
        return BLOOD[2 if k < 4.2 else 1]


def canren(x, y):                                 # 暗影残刃：断掉的黑紫剑刃，刃口发紫光
    u, v = (x + y) / 1.414, (x - y) / 1.414
    low = -12 + [0, 3.4, 1.2, 5, 2, 6, 3.5, 1, 4][int(v + 4.5) % 9]
    w = 4.4 if u < 8 else 4.4 * (1 - (u - 8) / 9)
    if low < u < 17 and abs(v) < w:
        if abs(v) > w - 1.2:
            return VIOLET[3 if v < 0 else 2]
        if abs(v) < .8 and u < 9:
            return VIOLET[1]
        if u < low + 1.6:
            return SHADE[4]
        return SHADE[3 if v < -1.6 else 2 if v < 1 else 1]
    for a, b, r in ((-12.5, -7, 1.3), (-7, -12.5, 1.6), (-11.5, -12, 1.1)):     # 掉下来的碎渣
        if abs(x - a) + abs(y - b) < r + .6:
            return VIOLET[2]


def yujin(x, y):                                  # 熔火余烬：烧红的炭块，上面还有火苗
    if y < 1.5 + 1.5 * math.sin(x * .9) and (x / 12) ** 2 + ((y + 6) / 7.2) ** 2 < 1:
        g = abs(math.sin(x * .75 + y * .35) + math.sin(y * 1.05 - x * .3))
        if g < .34:
            return FIRE[3]
        if g < .68:
            return FIRE[2 if y > -7 else 1]
        return POWDER[1 if x + y * -1 > 8 else 2 if y > -5 and x < 2 else 1]
    for cx, h, w, lean in ((-.5, 14.5, 5.4, 1.5), (-6.5, 7, 3, -1), (6.5, 9, 3.2, 1)):
        k = (y + 2) / (h + 2)
        if 0 <= k < 1:
            c = cx + lean * math.sin(k * 4.2)
            d = abs(x - c) / (w * (1 - k) ** .7 * (.75 + .5 * math.sin(min(k * 3.2 + .7, pi))) + .01)
            if d < 1:
                e = d + k * .55
                return FIRE[4 if e < .45 else 3 if e < .8 else 2 if e < 1.15 else 1]


def yaozha(x, y):                                 # 瘟疫药渣：碎药罐里一摊冒泡的绿渣
    for cx, cy, r in ((-4, 9.5, 2.3), (3.5, 12.3, 1.7), (6.5, 7.5, 1.3)):
        d = hyp(x - cx, y - cy)
        if d < r:
            return VENOM[4 if x < cx - .3 and y > cy else 2 if d > r - 1 else 3]
    heap = 5.6 - (x / 5.2) ** 2 + .9 * math.sin(x * 1.5)
    rim = 1.5 + [0, 1.6, .5, 2.4, .2, 1.3][int((x + 16) / 2) % 6] * .8
    if -12.5 < y < rim and (x / 12) ** 2 + ((y - 1) / 13.2) ** 2 < 1:
        if y > rim - 1.5:
            return STONE[3]
        if abs(x - 4 - math.sin(y) * .8) < .7 and y > -8:
            return STONE[0]
        if -7 < y < -4.6:
            return VENOM[1 if int(x + 20) % 4 < 2 else 0]
        return STONE[2 if x < -5 else 1 if x < 5 else 0]
    if rim <= y < heap and abs(x) < 11:
        n = math.sin(x * 2.1) + math.sin(y * 2.7 + x)
        return VENOM[3 if y > heap - 1.3 else 1 if n < -.6 else 2]
    if 10 < abs(x) < 12.3 and False:
        return None


STONE = P('33231c', '5b4034', '7f5c4a', 'aa8068')


def huizhang(x, y):                               # 掠夺者徽章：圆铜章，上面是灾厄村民的脸
    r = hyp(x, y)
    if r < 13:
        if r > 10.6:
            a = int((math.atan2(y, x) + pi) / (2 * pi) * 24)
            return COPPER[(3 if y - x > 0 else 1) + (a % 2 if r < 11.9 else 0)]
        if r > 9.7:
            return COPPER[0]
        a = abs(x)
        if a < 5 and -7.2 < y < 7.5 - a * .25:    # 脸
            if 1.1 < y < 3.2 and a > .9 and y < 3.4 - (4.4 - a) * .28 + .3:
                return BLOOD[2] if 1.6 < a < 3.6 and y < 2.4 else GREY[0]
            if a < 1.5 and -4.6 < y < 1.6:        # 大鼻子
                return GREY[3 if x < 0 else 1]
            if a < 3 and -6 < y < -5:
                return GREY[0]
            return GREY[3 if x < -2 and y > 0 else 2]
        return COPPER[1 if x - y > 3 else 2]


def huiji_jj(x, y):                               # 进阶徽记：带翅膀的紫晶银徽
    a = abs(x)
    d = a * 1.0 + abs(y + 1) * .78
    if d < 9.2:
        if d > 7.2:
            return GREY[4 if x < 0 and y > -1 else 3 if x < 0 or y > -1 else 1]
        if d > 6.2:
            return VIOLET[0]
        s = star(x, y + 1, 5.2, 4, .42)
        if s is not None:
            return VIOLET[4 if s < .6 else 3]
        return VIOLET[2 if x < 0 and y > -1 else 1]
    for k, (y0, ln) in enumerate(((7.5, 15.3), (3.6, 13.6), (0, 11))):          # 三层羽毛
        mid = y0 + (a - 6) * .42
        if 3.5 < a < ln and abs(y - mid) < 1.9 - max(0, a - ln + 3) * .5:
            return GREY[4 if y > mid + .3 else 3 if y > mid - .9 else 2] if x < 0 else GREY[3 if y > mid + .3 else 2 if y > mid - .9 else 1]
    if a < 1.8 and -14.5 < y < -9:
        return GREY[2]


def shenyuanhe(x, y):                             # 深渊之核：黑紫球体，里面一只竖瞳，外面绕一圈光环
    r = hyp(x, y)
    u, v = x * .94 + y * .34, -x * .34 + y * .94
    ring = hyp(u / 15, v / 4.6)
    if .8 < ring < 1.02 and (v < 0 or r > 9.3):
        return VIOLET[4 if u < -6 else 3 if u < 5 else 2]
    if r < 9.4:
        if hyp(x / 1.0, (y - 1.2) / 1.0) < 5.4:
            w = 1.7 * (1 - (abs(y - 1.2) / 5) ** 2)
            if abs(x) < w:
                return SHADE[0]
            d = hyp(x, y - 1.2)
            return VIOLET[3 if d < 3 else 2 if d < 4.3 else 1]
        sw = math.sin(math.atan2(y, x) * 3 + r * .9)
        return SHADE[4] if hyp(x + 5, y - 6) < 1.3 else SHADE[3 if sw > .75 else 2 if x - y < 2 else 1]


def crown(x, y, w, h, pal, gem=BLOOD):
    """小王冠，底边在 y=0。"""
    if 0 <= y < 2.4 and abs(x) < w:
        return gem[2] if abs(x) < 1.1 else pal[3 if x < 0 else 2]
    for c, t in ((0, h), (-w + 1, h * .8), (w - 1, h * .8)):
        if 2.4 <= y < t and abs(x - c) < w * .42 * (1 - (y - 2.4) / (t - 1.6)):
            return pal[3 if x < c else 2]
        if hyp(x - c, y - t) < 1.1:
            return pal[4]


def wangzhe(x, y):                                # 王者之核：发光的金核，戴着王冠
    c = crown(x, y - 5, 6.8, 8.5, GOLD)
    if c:
        return c
    r = hyp(x, y + 4)
    if r < 9.6:
        s = star(x, y + 4, 7.4, 4, .34)
        if s is not None:
            return GOLD[4] if s < .7 else GOLD[3]
        if r > 8.2:
            return GOLD[3 if y + 4 > x else 1]
        return FIRE[2 if y + 4 > x else 1]
    for a, b in ((-12.5, 2), (12.5, 1), (-11, -11.5), (11.5, -11)):
        if abs(x - a) + abs(y - b) < 1.7:
            return GOLD[4]


def shuangpo(x, y):                               # 霜魄：冰晶，中间亮，周围是六角霜花
    r, a = hyp(x, y), math.atan2(x, y)
    b = (a + pi / 6) % (pi / 3) - pi / 6
    u, v = r * math.cos(b), abs(r * math.sin(b))
    if r < 4.6 * 1 / math.cos(b) * .95:
        return ICE[4 if r < 2.2 else 3 if x - y < 0 else 2]
    if u < 14.3 and v < 1.15:
        return ICE[4 if x - y < 0 else 3]
    for at, ln in ((7.2, 4.2), (11, 2.6)):        # 分叉
        if 0 < u - at < ln and abs(v - (u - at)) < .95:
            return ICE[3 if x - y < 0 else 2]


def xinghui(x, y):                                # 星辉碎片：缺了一角的星星，拖着细碎星光
    s = star(x + 1, y - .5, 13.5, 5, .47, .1)
    if s is not None and not (x - y > 10 + 1.8 * math.sin(y * 1.9)):
        a = (math.atan2(x + 1, y - .5) + .1) % (2 * pi / 5)
        return STAR[4] if s < .22 or hyp(x + 4, y - 4) < 1 else STAR[3 if a > pi / 5 else 2 if s < .8 else 1]
    for a, b, q in ((10.5, -8.5, 2.3), (13, -3, 1.3), (5.5, -13, 1.4)):
        if abs(x - a) + abs(y - b) < q:
            return STAR[3]


def shenghui(x, y):                               # 圣光徽记：金色太阳圆章，中间白色十字光
    r, a = hyp(x, y), math.atan2(x, y)
    if r < 9:
        if r > 7.2:
            return HOLY[3 if y - x > 0 else 1]
        if r > 6.3:
            return HOLY[0]
        s = star(x, y, 6.6, 4, .3)
        if s is not None:
            return HOLY[4]
        return SKY[1 if y - x > 0 else 0]
    b = a % (pi / 4)
    b = min(b, pi / 4 - b)
    long = int((a + pi / 8) % (2 * pi) / (pi / 4)) % 2 == 0
    if r < (15 if long else 12.3) and b * r < (2.3 if long else 1.9) * (1 - (r - 9) / (6.6 if long else 4)):
        return HOLY[2 if y - x > 0 else 1]


def heart(x, y, r):
    x, y = x / r, y / r + .12
    return (x * x + y * y - .62) ** 3 - 1.15 * x * x * y ** 3 < 0


def shengxin(x, y):                               # 圣光之心：金色的心，里面透出白光，带一圈小光点
    if heart(x, y - .5, 12.6):
        if not heart(x, y - .5, 11):
            return GOLD[3 if x < 0 or y > 5 else 1]
        s = star(x, y - .5, 6.2, 4, .3)
        if s is not None:
            return HOLY[4]
        if hyp(x + 5.5, y - 5) < 1.7:
            return HOLY[4]
        return HOLY[3] if hyp(x, y) < 4 else GOLD[2] if y - x > -2 else FIRE[2]
    for a, b in ((-13, -6), (13, -5), (0, 13.5), (-8, -11.5), (9, -11)):
        if abs(x - a) + abs(y - b) < 1.6:
            return HOLY[3]


def shipu(soup, bits, pot):                       # 食谱：旧纸卷，画着那道菜（汤色、料、碗还是锅）
    def f(x, y):
        if abs(x) < 9 and -11 < y < 11:
            if abs(x) > 8 and int(y + 20) % 5 == 0:
                return None
            if -7.5 < y < -1 and abs(x) < (6 if pot else 6.2 * math.cos((-1 - y) / 6.5 * 1.2)):
                return pot[2 if x < -2 else 1] if pot else ROSE[2 if x < -1 else 1]
            if pot and abs(y + 2.5) < 1 and 6 < abs(x) < 7.6:
                return pot[1]
            if -1 <= y < 1.6 and abs(x) < 6.2:
                return bits[int(x + 20) // 2 % len(bits)] if y > .2 and int(x + 20) % 2 else soup
            if 3.2 < y < 8 and min(abs(x - c - math.sin(y * 1.3) * .8) for c in (-3, 0, 3)) < .6:
                return PAPER[1]
            return PAPER[3 if x < 4 else 2]
        for s in (1, -1):                         # 上下两根轴
            if abs(y - s * 12) < 2 and abs(x) < 12 and (abs(x) < 10 or abs(y - s * 12) < 1.3):
                return PAPER[0 if abs(x) > 10 else 2 if y > s * 12 else 1]
    return f


def suiji(x, y):                                  # 未鉴定的宝石：裹着石壳，裂口里露出彩色宝石
    r, a = hyp(x, y), math.atan2(y, x)
    w = 11.6 + 1.1 * math.sin(a * 5 + 1) + .7 * math.sin(a * 9)
    if r < w:
        g = poly(x, y, [(-5.5, 5), (-1, 8), (5.5, 5.5), (7, -.5), (2.5, -6.5), (-4, -5), (-7, 0)])
        if g:
            k = int((a + pi) / (2 * pi) * 6)
            return ROSE[2] if r < 1.8 else (VIOLET[3], SKY[2], SKY[1], VIOLET[4], ROSE[2], VIOLET[2])[k % 6]
        if poly(x * .84, y * .84, [(-5.5, 5), (-1, 8), (5.5, 5.5), (7, -.5), (2.5, -6.5), (-4, -5), (-7, 0)]):
            return GREY[0]
        return GREY[3 if y - x > 9 else 2 if y - x > -3 else 1] if (int(x + 20) * 5 + int(y + 20) * 7) % 11 else GREY[1]


def zixuan(x, y):                                 # 自选宝石袋：金绳扎口的布袋，冒出几颗宝石
    for cx, cy, pal in ((-4.6, 9, BLOOD[1:]), (4.6, 9, SKY), (0, 11.5, VENOM[1:])):
        d = abs(x - cx) + abs(y - cy)
        if d < 3.9:
            return pal[2 if x < cx and y > cy - .5 else 1 if x < cx or y > cy else 0]
    if 3.2 < y < 7.5 and abs(x) < 4.5 + (y - 3.2) * .7:
        return VIOLET[1 if int(x + 20) % 3 else 0]
    if 1 < y <= 3.2 and abs(x) < 5.2:
        return GOLD[3 if x < 0 else 2]
    if y <= 1 and (x / 11) ** 2 + ((y + 5.5) / 8.4) ** 2 < 1:
        if star(x, y + 5.5, 4.6, 4, .4) is not None:
            return GOLD[3]
        return VIOLET[2 if y - x > 3 else 1 if y - x > -8 else 0]
    if y < 2 and hyp(x - 6.8, y - .5) < 1.5:
        return GOLD[2]


# —— 稀有鱼：斜着画，头朝右上。u 从尾到头，v 是背（正）到肚子（负） ——
def fish(ln, high, back, belly, fin, mark=None, extra=None, king=False, snout=0):
    def f(x, y):
        u, v = x * .86 + y * .51, -x * .51 + y * .86
        if extra:
            c = extra(u, v)
            if c:
                return c
        if king:
            c = crown((u - ln * .5) * 1.0, v - high * .8, 3.6, 5.6, GOLD)
            if c:
                return c
        k = (u + ln) / (2 * ln)
        h = high * math.sin(pi * k ** .78) ** .72 if 0 < k < 1 else 0
        h = max(h, 1.5) if 0 < k < .25 else h
        if abs(v) < h:
            if hyp(u - ln * .62, v - high * .22) < 1.25:
                return H('101418') if u > ln * .62 - .4 else H('ffffff')
            if abs(u - ln * .36 - abs(v) * -.25) < .55 and abs(v) < h * .8:
                return back[0]
            c = mark(u, v / h, k) if mark else None
            if c:
                return c
            t = v / h
            return back[1] if t > .55 else back[2] if t > .1 else belly[1] if t > -.5 else belly[0]
        if snout and ln - 1 < u < ln + snout and abs(v) < .8:
            return back[1]
        if -ln - 4.5 < u < -ln + 2:               # 尾巴
            w = (-ln + 2 - u) * .95 + 1
            if abs(v) < w and not (u < -ln - 1.5 and abs(v) < (-ln - 1.5 - u) * .8):
                return fin[1 if int(abs(v) * 1.2) % 2 else 0]
        if 0 < v < h + high * .55 * max(0, 1 - abs(u + 1) / (ln * .5)) or -h - high * .4 * max(0, 1 - abs(u + 2) / (ln * .28)) < v < 0:
            return fin[1 if int(u + 30) % 3 else 0]
    return f


def stripes(c, n=5, w=.3):
    return lambda u, t, k: c if k < .72 and (k * n) % 1 < w and t > -.6 else None


def spots(c, lo=-.3):
    return lambda u, t, k: c if t > lo and k < .7 and (int(u * .8 + 30) * 5 + int(t * 3 + 9) * 3) % 7 == 0 else None


def _lure(u, v):                                  # 鮟鱇头上的小灯笼
    if hyp(u - 11.5, v - 7.5) < 2.3:
        return VENOM[4] if hyp(u - 11, v - 8) < 1.2 else VENOM[3]
    if 5 < u < 11 and abs(v - 9.5 + (u - 8) ** 2 * .16) < .7:
        return ROT[1]
    if 7.2 < u < 10.5 and -3.4 < v < -1.8:        # 牙
        return H('ffffff') if int(u * 1.3) % 2 else SHADE[0]


def _whisk(u, v):                                 # 龙须
    if 9 < u < 15 and min(abs(v + 1.5 + (u - 9) * .7), abs(v - 1.8 - (u - 9) * .55)) < .6:
        return GOLD[3]


C = lambda s: P(*s.split())
FISH = {
    'gui': fish(10.5, 6.2, C('3d3a16 6f6a26 a39a3e'), C('e9dfa4 cfc070'), C('7a5a20 a98232'), spots(C('3b2c12')[0])),
    'heman': fish(13, 3, C('1d2a20 35473a 4f6a55'), C('e8dfae c9bd80'), C('2b3d30 46604d')),
    'xun': fish(12.5, 4.6, C('2c3440 4b5868 748396'), C('f0ece0 cfc9b8'), C('57483a 86705a'), lambda u, t, k: C('e8e0cc')[0] if abs(t - .5) < .16 and int(u + 30) % 3 == 0 else None, king=True, snout=3),
    'shiban': fish(10.5, 6.6, C('5a1f18 94382a c4583e'), C('f2c9a4 d99a76'), C('7c2a20 b0463a'), spots(C('fff0d8')[0], -.8)),
    'qi': fish(11, 4, C('12265c 1f4699 3a76d0'), C('e2eef8 b4cbe0'), C('1a2f78 3458b8'), stripes(C('8ec4f4')[0], 6, .22),
              lambda u, v: C('1a2f78 3458b8')[int(u + 30) % 2] if -5 < u < 5.5 and 2 < v < 9.5 - abs(u) * .45 and v > 3.2 else None, snout=6),
    'jinqiang': fish(11.5, 5.4, C('0d1c44 173a7e 2a62b8'), C('dfe8f0 a9bccc'), C('c89418 f4c83a'), king=True),
    'long': fish(11.5, 4.6, C('9a5208 d88a14 f6bd34'), C('fff0b0 ffdc78'), C('c0480c ee7c1c'), lambda u, t, k: C('fff6cc')[0] if k < .7 and (int(u + 30) + int(t * 3 + 9)) % 3 == 0 and t > -.5 else None, _whisk),
    'shirenchang': fish(9.5, 7, C('1e2a34 34485a 4f6a80'), C('e8482c b02818'), C('5c1414 8c2420'),
                        None, lambda u, v: H('ffffff') if 6.3 < u < 9.3 and -2.9 < v < -1.3 and int(u * 1.5) % 2 else SHADE[0] if 6.3 < u < 9.3 and -2.9 < v < -1.3 else None),
    'jugu': fish(13, 4.8, C('2e3a2c 4d6048 738a66'), C('e0745a b84632'), C('7c1c1c b43428'), lambda u, t, k: C('c8402c')[0] if k < .45 and (int(u + 30) + int(t * 3 + 9)) % 2 == 0 else None, king=True),
    'yinxue': fish(12, 4.4, C('5a6a78 8fa2b2 bccbd6'), C('ffffff e2ebf0'), C('7c8e9c a8b9c6'), spots(C('6a7c8a')[0], .1)),
    'jiguang': fish(10.5, 5.4, C('1c3a6e 2a7a9a 38c0a0'), C('c8ffe0 a4f0c4'), C('7a3cc0 c070f0'),
                    lambda u, t, k: C('5cf0a8 4cd8e8 8a8cf8 d07cf0')[int(k * 7 + t * 1.2) % 4] if k < .72 and abs(t) < .75 else None),
    'diwang': fish(12, 5, C('2c6ab0 64aee4 a4dcf8'), C('ffffff dff4ff'), C('4c94d4 b8e6fc'), spots(C('ffffff')[0], -.2), king=True),
    'ankang': fish(9, 7.6, C('1c2620 31443a 4a6654'), C('7c947c 5c745e'), C('2a5a44 46c088'), spots(VENOM[3], -.7), _lure),
    'shuijing': fish(10.5, 5.6, C('38a4c8 84e0f4 c8f8ff'), C('ffffff e4fcff'), C('8cd0f4 d8f6ff'), lambda u, t, k: C('ffffff 5cc8ec')[int(u + 30) % 2] if (int(u + 30) + int(t * 4 + 9)) % 5 == 0 else None),
    'shenyuan': fish(12.5, 5.2, C('120a28 2a1656 4c2890'), C('a04ae8 6a24b4'), C('4a1694 b45cff'), stripes(C('d48cff')[0], 5, .2), _whisk, king=True),
}


# —— 作物珍品和作物王 ——
def ear(x, y, x0, y0, x1, y1, pal, stem, big=1.0):
    """一根麦穗：从 (x0,y0) 长到 (x1,y1)。"""
    dx, dy = x1 - x0, y1 - y0
    ln = hyp(dx, dy)
    u, v = ((x - x0) * dx + (y - y0) * dy) / ln, ((x - x0) * dy - (y - y0) * dx) / ln
    if 0 < u < ln:
        k = u / ln
        if k > .45:
            w = (2.5 if int(u * .8) % 2 else 1.8) * big * (1 if k < .9 else .5)
            if abs(v) < w:
                return pal[3 if v < -.4 else 2] if int(u * .8) % 2 else pal[2 if v < 0 else 1]
        elif abs(v) < .8:
            return stem[1 if v < 0 else 0]


GRASS = P('5a7a1e', '8aae34', 'b8d858')
LEAVES = P('1f5a1a', '3a8a2a', '6cc048')
MOON = P('3c5c9c', '6c94d0', 'a8ccf4', 'e0f2ff', 'ffffff')
SEAL = P('8a1a1a', 'd8383a')


def wheat(ends, pal, stem, more):
    def f(x, y):
        c = more(x, y)
        if c:
            return c
        if hyp(x, (y + 7) * 1.6) < 3.4:           # 扎麦子的绳
            return SEAL[1 if x < .5 else 0]
        for e in ends:
            c = ear(x, y, -e[0] * .28, -14, e[0], e[1], pal, stem, e[2])
            if c:
                return c
    return f


def leafy(x, y, y0, pal=LEAVES):                  # 萝卜、甜菜的叶子
    for s, h in ((0, 15), (-6, 13), (6, 12.5)):
        k = (y - y0) / (h - y0)
        if 0 <= k < 1:
            c = s * k
            if abs(x - c) < 2.5 * math.sin(pi * min(1, k * .8 + .15)):
                return pal[2 if x < c - .3 else 1 if x < c + .9 else 0]


def carrot(pal, wide=6.2, low=-14.5, leaf=LEAVES, lines=True, more=None):
    def f(x, y):
        c = more(x, y) if more else None
        if c:
            return c
        k = (5 - y) / (5 - low)
        if 0 <= k < 1:
            w = wide * (1 - k ** 1.7) * (1 if k > .08 else .82)
            if abs(x) < w:
                if lines and int(y + 30) % 5 == 0 and (x > w * .15 if int(y + 30) % 2 else x < -w * .3):
                    return pal[0]
                return pal[4] if abs(x + w * .5) < .8 and k < .45 else pal[3 if x < -w * .2 else 2 if x < w * .45 else 1]
        return leafy(x, y, 4, leaf)
    return f


def renshen(x, y):                                # 人参萝卜：像小人，分出手脚
    for pts, w in ((((0, 5), (0, -1), (-5, -14)), 3.1), (((0, 1), (2, -6), (6, -13)), 2.8), (((-2, 2), (-8, 2), (-10, -5)), 1.9), (((2, 2), (8, 3), (11, -3)), 1.8)):
        r = _root(pts, w)(x, y)
        if r:
            t, v = r
            return C('a06a34 c8944e e6bd7c f6dcaa')[0 if int(t * 13) % 4 == 0 and v > 0 else 3 if v < -.3 else 2 if v < .4 else 1]
    if hyp(x, y - 4.5) < 4:
        return C('a06a34 c8944e e6bd7c f6dcaa')[3 if y - x > 4 else 2 if y - x > 1 else 1]
    for cx, cy in ((-1.5, 13.5), (1.7, 13), (0, 11.3)):
        if hyp(x - cx, y - cy) < 1.5:
            return BLOOD[2 if x < cx else 1]
    return leafy(x, y, 7)


_memo = {}


def _root(pts, w):
    if pts not in _memo:
        _memo[pts] = curve(pts, lambda t: w * (1 - t * .7), 40)
    return _memo[pts]


def facet(x, y):                                  # 水晶萝卜：切面
    k = (5 - y) / 19.5
    w = 6.4 * (1 - k ** 1.5) if 0 <= k < 1 else 0
    if abs(x) < w:
        u = x / w
        z = int(k * 4 + abs(u) * .9)
        return C('1c86b4 42b8de 86e0f6 c6f6ff ffffff')[4 if abs(u + .35) < .12 else 3 if u < -.35 else (2, 3, 1, 2, 1)[z % 5] if u < .4 else 1 if z % 2 else 0]


def potato(shape, pal, eyes=True, more=None):
    def f(x, y):
        c = more(x, y) if more else None
        if c:
            return c
        r = shape(x, y)
        if r is not None and r < 1:
            if eyes and any(hyp(x - a, (y - b) * 1.5) < 1.3 for a, b in ((-3, -3), (4, 1), (1.5, -6.5), (-5.5, 2.5))):
                return pal[0]
            k = .62 + (y - x) * .035 - r * .22
            return pal[4] if hyp(x + 5, y - 3.2) < 1.4 else shade(pal[:4], k)
    return f


lump = lambda x, y: hyp((x * .93 + y * .36) / 12.3, (-x * .36 + y * .93) / (9 + .6 * math.sin(x * .5)))


def _heart(x, y):
    return .5 if heart(x, y, 12.4) and heart(x, y, 9.5) else .9 if heart(x, y, 12.4) else None


def beet(pal, band=None, more=None, leaf=LEAVES, top=BLOOD):
    def f(x, y):
        c = more(x, y) if more else None
        if c:
            return c
        r = hyp(x / 9.4, (y + 3) / 8.2)
        if r < 1 or (y < -8 and abs(x) < 1.6 * (y + 15.5) / 5 and y > -15.5):
            if band and r < 1:
                n = int(r * 5.5 + .25 * math.sin(math.atan2(y + 3, x) * 3))
                return band[n % len(band)]
            return pal[4] if hyp(x + 4.2, y - .8) < 1.5 else shade(pal[:4], .62 + (y + 3 - x) * .04 - r * .2)
        k = (y - 4) / 3
        if 0 <= k < 1 and abs(abs(x) - 2) < 1:
            return top[1]
        return leafy(x, y, 5, leaf)
    return f


def beans(pal, more=None):
    def f(x, y):
        c = more(x, y) if more else None
        if c:
            return c
        for cx, cy, a in ((-5.5, 4.5, .6), (5.5, 2, -.5), (-1, -7, .2)):
            u, v = (x - cx) * math.cos(a) + (y - cy) * math.sin(a), -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
            r = hyp(u / 6.1, v / 4.4)
            if r < 1:
                if abs(v - .5 * math.sin(u * .8)) < .6 and abs(u) < 4.2:
                    return pal[0]
                return pal[4] if hyp(u + 2.5, v - 2) < 1 else pal[3 if v > 1 else 2 if v > -1.8 else 1]
    return f


def _flower(x, y):                                # 香草花
    r, a = hyp(x - 6.5, y + 7.5), math.atan2(y + 7.5, x - 6.5)
    if r < 1.7:
        return GOLD[3]
    if r < 3.4 + 2.2 * abs(math.cos(a * 2.5)):
        return C('ffffff fff2c4')[0 if y + 7.5 > x - 6.5 else 1]


def pod(x, y):                                    # 可可巨果：剖开半边的大果荚
    u, v = (x + y) / 1.414, (x - y) / 1.414
    r = hyp(u / 15.5, v / 8.6)
    if r < 1:
        if v > .6 and hyp(u / 12.5, (v - .6) / 6.4) < 1:
            for c in (-8, -4, 0, 4, 8):
                if hyp(u - c, v - 3.1) < 1.9:
                    return C('fff8e8 e0c8a4')[0 if v < 3.3 else 1]
            return C('8a3c2a')[0]
        return C('6a2c0c a04c14 d07c24 f0ac48')[0 if int(v + 20) % 3 == 0 else 3 if v < -5 else 2 if v < 0 else 1]


def wart(pal, tall=1.0, more=None):
    def f(x, y):
        c = more(x, y) if more else None
        if c:
            return c
        for cx, cy, r in ((0, 6.5 * tall, 5.6), (-7.5, 1.5, 4.3), (7.5, 2.5, 4.1), (-3, -2.5, 3.4), (4, -3.5, 3.2)):
            d = hyp(x - cx, y - cy)
            if d < r:
                return pal[4] if hyp(x - cx + r * .4, y - cy - r * .4) < r * .25 else shade(pal[:4], .64 + (y - cy - x + cx) / r * .3) if (int(x + 20) * 3 + int(y + 20) * 5) % 8 else pal[1]
        if -14 < y < 0 and abs(x - math.sin(y * .5) * .8) < 1.8 + (2 if y < -11 else 0):
            return pal[0 if x > 0 else 1]
        for s in (-1, 1):
            if -9 < y < 1 and abs(x - s * (1 + (y + 9) * .6)) < 1.1:
                return pal[0]
    return f


def _flames(x, y):
    for cx, h in ((-7.5, 11), (0, 15.5), (7.5, 12)):
        k = (y - h + 7) / 7
        if 0 <= k < 1 and abs(x - cx - math.sin(k * 4) * .8) < 2.4 * (1 - k):
            return FIRE[4 if k < .25 else 3 if k < .6 else 2]


top_crown = lambda y0, w=6, h=7.5: lambda x, y: crown(x, y - y0, w, h, GOLD)
fan = [(math.sin(a) * 14.5, math.cos(a) * 17 - 2.5, .8) for a in (-1.15, 1.15, -.86, .86, -.57, .57, -.28, .28, 0)]
CROP = {
    'jinsui': wheat([(-9, 11, 1), (9, 11, 1), (0, 15, 1.15)], GOLD, GRASS, lambda x, y: GOLD[4] if min(abs(x - a) + abs(y - b) for a, b in ((-13, 3), (13, 2), (5, 15))) < 1.5 else None),
    'yueguang': wheat([(-9, 9, 1), (7, 9, 1), (-1, 13, 1.1)], MOON, P('3a5a7c', '6088ac'), lambda x, y: P('ffe89a')[0] if hyp(x - 10, y - 10.5) < 4.2 and hyp(x - 12, y - 12) > 3.6 else None),
    'jiusui': wheat(fan, GOLD, GRASS, lambda x, y: crown(x, y + 9.5, 5.6, 6.5, GOLD)),
    'shuijing': lambda x, y: facet(x, y) or leafy(x, y, 4, P('14809c', '3cc4d8', 'a4f4fa')),
    'renshen': renshen,
    'qianjin': carrot(P('a83c08', 'd85a10', 'f88824', 'ffb454', 'ffe0a8'), 10.5, -14.5, more=lambda x, y: GOLD[3 if x < 0 else 2] if -3.4 < y < -.6 and abs(x) < 9.3 else None),
    'ziyu': potato(lump, P('3c1468', '6a30a8', '9a5cd8', 'c89af4', 'f4e2ff')),
    'xinxing': potato(_heart, P('8a5a20', 'b88432', 'dcae56', 'f4d68e', 'fff4d0')),
    'dawang': potato(lambda x, y: lump(x, y + 4), P('8a5a20', 'b88432', 'dcae56', 'f4d68e', 'fff4d0'), more=top_crown(4.5, 7, 8)),
    'manao': beet(BLOOD + [H('ffd8d8')], P('ffe8e0', 'e2604a', 'a82418', 'f0a078', '7c1410')),
    'xuetang': beet(P('b8a0c0', 'd8c8e0', 'f2ecf8', 'ffffff', 'ffffff'), more=lambda x, y: ROSE[2] if r_band(x, y) else None, top=ROSE),
    'zhixin': lambda x, y: (BLOOD[3] if hyp(x + 4.5, y - 1.5) < 1.5 else GOLD[3] if heart(x, y + 3.5, 5) else BLOOD[2 if y + 3 > x else 1]) if heart(x, y + 3.5, 11) else leafy(x, y, 2),
    'baiyu': beans(P('8cb0a0', 'b4d4c4', 'd8eee2', 'f4fffa', 'ffffff')),
    'xiangcao': beans(P('4a2410', '7c4420', 'a86a38', 'd09a60', 'f4d0a0'), _flower),
    'juguo': pod,
    'youlan': wart(P('0c2c6c', '1a54ac', '2c8ce4', '74c8fc', 'dcf6ff')),
    'huowen': wart(P('4c0808', '8c1410', 'c83018', 'f4702c', 'ffd070'), .8, _flames),
    'lianyu': wart(P('2c0410', '6a0a1c', 'a8142c', 'e0384c', 'ffa49c'), .55, top_crown(7, 6, 7.5)),
}


def r_band(x, y):                                 # 雪糖甜菜的粉色糖纹
    return hyp(x / 9.4, (y + 3) / 8.2) < .97 and abs(math.sin((y + x * .35) * .62)) < .2


# —— 镶嵌宝石：六种形状、颜色都不同；一级是小原石，二级大一圈有银托，三级最大、金托带星光，下面的小点数就是等级 ——
def _drop(x, y):                                  # 火苗 / 水滴
    k = (y + 9) / 19
    return 0 <= k <= 1 and abs(x) < 8.2 * math.sin(pi * min(1, k * .93 + .07) ** .62) ** .85


GEMS = {  # 形状（半径约 9 的范围里）、颜色、中间的记号
    'chiyan': (lambda x, y: _drop(x - max(0, y) ** 2 * .035, y) or 0 < y < 6.5 and abs(x + 5.2 - y * .1) < (6.5 - y) * .42,
               P('6e0a04', 'b81e08', 'ee4a14', 'ff8c2c', 'ffe48a'), lambda x, y: _drop(x * 2.1, (y + 3.6) * 2.1)),
    'lieshou': (lambda x, y: abs(x) < 7 and y < 9.5 - abs(x) * .9 and y > -9.5 + abs(x) * 1.25,
                P('2c0a4c', '5c1c94', '8c3cd0', 'bc78f4', 'f0d4ff'),
                lambda x, y: 2.4 < hyp(x, y) < 3.7 or (abs(x) < .7 or abs(y) < .7) and 2.4 < hyp(x, y) < 5.6),
    'shengming': (lambda x, y: heart(x, y, 9.6), P('06441c', '0e7a30', '22b44c', '66e080', 'd4ffd8'),
                  lambda x, y: heart(x, y - .4, 4)),
    'jifeng': (lambda x, y: abs(x - y * .55) < 5.4 and abs(y) < 9 - abs(x - y * .55) * .35,
               P('0c4a70', '1884b0', '34c0e4', '8ceafa', 'eaffff'),
               lambda x, y: any(abs(y - c - math.sin((x - y * .55) * .8) * 1.1) < .75 and abs(x - y * .55) < 3.9 for c in (-4, 0, 4))),
    'huichun': (lambda x, y: hyp(x, y) < 8.9 and max(abs(x), abs(y)) < 8.2, P('74144c', 'b83080', 'ec64ac', 'ffa4d0', 'ffeaf6'),
                lambda x, y: min(abs(x), abs(y)) < 1.5 and max(abs(x), abs(y)) < 4.7),
    'shengyou': (lambda x, y: abs(x) < 8 and y < 8.4 - abs(abs(x) - 4) * .25 and abs(x) < (8 if y > -1 else 8 * (1 - ((-1 - y) / 9) ** 1.7) if y > -10 else 0),
                 P('7c4a04', 'c48410', 'f0bc28', 'ffe470', 'fffbd8'), lambda x, y: star(x, y - .3, 5, 4, .36) is not None),
}


def gem(kind, lv):
    shape, pal, mark = GEMS[kind]
    k = (.78, 1, 1.18)[lv - 1]
    metal = (None, GREY, GOLD)[lv - 1]

    def f(x, y):
        for n in range(lv):                       # 等级点
            if abs(x - ((0,), (-3, 3), (-5, 0, 5))[lv - 1][n]) < 1 and abs(y + 14) < 1:
                return GOLD[3]
        y -= 2.6
        u, v = x / k, y / k
        if shape(u, v):
            if lv > 1 and mark(u, v):
                return pal[4]
            if shape(u * 1.55, v * 1.55):         # 中间的台面
                return pal[4] if u < -1 and v > 1.5 and u - v < -4 and u - v > -6 else pal[3 if v - u > 0 else 2]
            a = int((math.atan2(v, u) + pi) / (pi / 4)) % 8    # 四周的切面，左上亮右下暗
            return pal[(1, 1, 0, 0, 1, 2, 3, 2)[a] if lv > 1 else (1, 1, 1, 1, 2, 2, 2, 2)[a]]
        if metal and shape(x / (k + .21), y / (k + .21)):
            return metal[3 if y > x else 1]
        if lv == 3:
            for a, b in ((-13.5, 8.5), (13.5, 9.5), (14, -6.5), (-13.5, -6.5)):
                if abs(x - a) + abs(y - b) < 1.7:
                    return pal[4]
    return f


# 贴图名 -> (画法, 哪种物品, 名字, 名字颜色, 是否粗体)。按名字认（材质包直接看物品的 custom_name），所以服务器上什么都不用改，
# 老的掉落物也一起变样，新旧照常叠在一起。名字、颜色、粗体要和 MythicMobs 的 Display 完全一样，改名字要同时改这里
ICONS = {n: (f, item, name, color, bold) for n, f, item, name, color, bold in [
    ('yachi', yachi, 'ghast_tear', '僵尸獠牙', 'white', 0), ('gupian', gupian, 'prismarine_shard', '风化骨片', 'white', 0),
    ('xiannang', xiannang, 'fermented_spider_eye', '毒蛛腺囊', 'white', 0), ('huoyaohe', huoyaohe, 'firework_star', '不稳定火药核', 'white', 0),
    ('huiji', huiji, 'echo_shard', '精英徽记', 'gold', 1), ('wangguan', wangguan, 'nautilus_shell', '尸王王冠碎片', 'dark_red', 1),
    ('canren', canren, 'disc_fragment_5', '暗影残刃', 'white', 0), ('yujin', yujin, 'magma_cream', '熔火余烬', 'white', 0),
    ('yaozha', yaozha, 'glow_ink_sac', '瘟疫药渣', 'white', 0), ('huizhang', huizhang, 'trial_key', '掠夺者徽章', 'white', 0),
    ('huiji_jj', huiji_jj, 'ominous_trial_key', '进阶徽记', 'light_purple', 1), ('shenyuanhe', shenyuanhe, 'amethyst_shard', '深渊之核', 'dark_purple', 1),
    ('wangzhe', wangzhe, 'prismarine_crystals', '王者之核', 'gold', 1), ('shuangpo', shuangpo, 'blue_ice', '霜魄', 'aqua', 0),
    ('xinghui', xinghui, 'glowstone_dust', '星辉碎片', 'light_purple', 0), ('shenghui', shenghui, 'gold_nugget', '圣光徽记', 'yellow', 1),
    ('shengxin', shengxin, 'nether_star', '圣光之心', 'gold', 1), ('bs_suiji', suiji, 'heart_of_the_sea', '未鉴定的宝石', 'light_purple', 1),
    ('bs_zixuan', zixuan, 'nether_star', '自选宝石袋', 'gold', 1),
    ('sp_changshou', shipu(GOLD[3], [PAPER[4], GOLD[2]], None), 'paper', '食谱：桃源长寿面', 'light_purple', 1),
    ('sp_tieguo', shipu(COPPER[1], [GREY[3], LEAVES[1]], POWDER), 'paper', '食谱：铁锅炖鱼', 'light_purple', 1),
    ('sp_luosong', shipu(BLOOD[1], [BLOOD[2], PAPER[4], GOLD[2]], None), 'paper', '食谱：罗宋汤', 'light_purple', 1),
    ('sp_yufu', shipu(SKY[1], [FIRE[2], GREY[4], LEAVES[2]], COPPER), 'paper', '食谱：渔夫杂鱼锅', 'light_purple', 1)]}
for _n, _item, _name, _king in [
    ('gui', 'salmon', '鳜鱼', 0), ('heman', 'cod', '河鳗', 0), ('xun', 'salmon', '中华鲟', 1), ('shiban', 'cod', '石斑鱼', 0),
    ('qi', 'salmon', '旗鱼', 0), ('jinqiang', 'cod', '蓝鳍金枪鱼', 1), ('long', 'tropical_fish', '金龙鱼', 0),
    ('shirenchang', 'tropical_fish', '食人鲳', 0), ('jugu', 'salmon', '巨骨舌鱼', 1), ('yinxue', 'cod', '银鳕鱼', 0),
    ('jiguang', 'tropical_fish', '极光鱼', 0), ('diwang', 'salmon', '霜冠帝王鲑', 1), ('ankang', 'pufferfish', '荧光鮟鱇', 0),
    ('shuijing', 'tropical_fish', '水晶鱼', 0), ('shenyuan', 'salmon', '深渊龙鱼', 1)]:
    ICONS['yu_' + _n] = (FISH[_n], _item, _name, 'gold' if _king else 'aqua', _king)
for _item, _three in {'wheat': 'jinsui 金穗麦 yueguang 月光麦 jiusui 九穗麦王', 'carrot': 'shuijing 水晶萝卜 renshen 人参萝卜 qianjin 千斤萝卜',
                      'potato': 'ziyu 紫玉土豆 xinxing 心形土豆 dawang 土豆大王', 'beetroot': 'manao 玛瑙甜菜 xuetang 雪糖甜菜 zhixin 甜菜之心',
                      'cocoa_beans': 'baiyu 白玉可可 xiangcao 香草可可 juguo 可可巨果', 'nether_wart': 'youlan 幽蓝疣 huowen 火纹疣 lianyu 炼狱疣王'}.items():
    _w = _three.split()
    for _i in range(3):
        ICONS['cai_' + _w[_i * 2]] = (CROP[_w[_i * 2]], _item, _w[_i * 2 + 1], 'gold' if _i == 2 else 'aqua', _i == 2)

# 镶嵌宝石的名字由三段组成（名字、点、等级），见 SG-RPG 的 Gems.item；物品种类是 gems.yml 里的 model
for _id, _name, _c, _item in [('chiyan', '赤焰石', 'red', 'fire_charge'), ('lieshou', '猎首石', 'dark_purple', 'amethyst_shard'),
                              ('shengming', '生命石', 'green', 'emerald'), ('jifeng', '疾风石', 'aqua', 'prismarine_crystals'),
                              ('huichun', '回春石', 'light_purple', 'ghast_tear'), ('shengyou', '圣佑石', 'yellow', 'raw_gold')]:
    for _lv in (1, 2, 3):
        ICONS['bs_%s_%d' % (_id, _lv)] = (gem(_id, _lv), _item, (_name, '一二三'[_lv - 1] + '级'), _c, 1)

if __name__ == '__main__':                        # python loot.py 预览.png
    import sys
    o = Image.new('RGB', (10 * 140, 8 * 140), (139, 139, 139))
    for n, v in enumerate(list(ICONS.values())[::-1][:18][::-1] if len(sys.argv) > 2 else ICONS.values()):
        im = draw(v[0])
        o.paste(im.resize((128, 128), 0), (n % 10 * 140 + 6, n // 10 * 140 + 6), im.resize((128, 128), 0))
    o.save(sys.argv[1])
