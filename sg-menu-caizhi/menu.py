"""主菜单的底图和按钮。排布以线上为准：格子号 -> (小图, 按钮上的字, 哪一行的颜色)。"""
import functools, os
from PIL import Image, ImageDraw, ImageFont
import icons
h = icons.h
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'font')
face = functools.cache(lambda s: ImageFont.truetype('%s/f%d.ttf' % (FONT, s), s))
# 每行：深、中、亮、字
ROW = {'chuansong': [h(x) for x in ('14305e', '23559c', '5fb2f2', 'e3f6ff')], 'zhandou': [h(x) for x in ('571a24', '96303a', 'f07a6a', 'ffe9e2')],
       'jinrong': [h(x) for x in ('5c3d0c', '9a6c1a', 'f2c14e', 'fff5cf')], 'gongneng': [h(x) for x in ('1c4a24', '327a37', '86d468', 'edffe0')],
       'jin': [h(x) for x in ('7a4a10', 'c08a25', 'ffe08a', 'fffbe4')], 'hui': [h(x) for x in ('26304f', '43527c', '8ea2d0', 'f2f5ff')],
       'hong': [h(x) for x in ('4a1620', '7c2733', 'd9606a', 'ffe6e6')]}
NAVY0, NAVY1, NAVY2, NAVY3 = map(h, ('0e1530', '161f45', '223063', '33488c'))
GD, GM, GL, GH = map(h, ('6b3f12', 'c98a22', 'f3c452', 'fff3b8'))
CREAM, CREAM2 = h('efe3c2'), h('c9b88c')
BUTTONS = {0: ('qiandao', '签到', 'jin'), 4: ('renwu', '任务', 'jin'), 8: ('dating', '大厅', 'hui'),
           10: ('dipi', '地皮', 'chuansong'), 11: ('lingdi', '领地', 'chuansong'), 12: ('zhucheng', '主城', 'chuansong'),
           13: ('ziyuan', '资源', 'chuansong'), 14: ('fumo', '附魔', 'chuansong'),
           19: ('jianta', '尖塔', 'zhandou'), 20: ('shenyuan', '深渊', 'zhandou'), 21: ('xuanshang', '悬赏', 'zhandou'),
           22: ('tujian', '图鉴', 'zhandou'), 23: ('jingji', '竞技', 'zhandou'),
           28: ('choujiang', '抽奖', 'jinrong'), 29: ('shangdian', '商店', 'jinrong'), 30: ('huishou', '回收', 'jinrong'),
           31: ('shiji', '市集', 'jinrong'), 32: ('paimai', '拍卖', 'jinrong'), 33: ('shenqi', '神器', 'jinrong'), 34: ('zhuangxiu', '装修', 'jinrong'),
           37: ('gongjian', '共建', 'gongneng'), 38: ('guan_dipi', '管地皮', 'gongneng'), 39: ('guan_lingdi', '管领地', 'gongneng'),
           40: ('jineng', '技能', 'gongneng'), 41: ('gonghui', '公会', 'gongneng'), 42: ('gonggao', '公告', 'gongneng'), 43: ('yu', '鱼图鉴', 'gongneng'),
           48: ('paihang', '排行', 'jin'), 49: ('', '我的', 'jin'), 50: ('gengxin', '更新', 'hui'), 53: ('guanbi', '关闭', 'hong')}
UP = 12          # 顶上的装饰伸出界面多少（界面像素）
SX = lambda c: (7 + 18 * c) * 2
SY = lambda r: (17 + 18 * r + UP) * 2


def text(im, xy, s, size, color, shade=None, scale=1):
    """不带灰边的点阵字；shade 是右下的影子。"""
    f = face(size)
    m = Image.new('L', (size * len(s) + 2, size + 4))
    d = ImageDraw.Draw(m); d.fontmode = '1'; d.text((0, 0), s, fill=255, font=f)
    m = m.crop((0, m.getbbox()[1], m.width, m.getbbox()[3]))
    if scale > 1: m = m.resize((m.width * scale, m.height * scale), 0)
    for off, c in ((scale, shade), (0, color)):
        if c: im.paste(Image.new('RGBA', m.size, c), (xy[0] + off, xy[1] + off), m)


def plate(d, box, fill, hi, lo, edge):
    x, y, x2, y2 = box
    d.rectangle((x + 1, y, x2 - 1, y2), fill=edge); d.rectangle((x, y + 1, x2, y2 - 1), fill=edge)
    d.rectangle((x + 1, y + 1, x2 - 1, y2 - 1), fill=fill)
    d.line((x + 1, y + 1, x2 - 1, y + 1), fill=hi); d.line((x + 1, y + 1, x + 1, y2 - 1), fill=hi)
    d.line((x + 1, y2 - 1, x2 - 1, y2 - 1), fill=lo); d.line((x2 - 1, y + 1, x2 - 1, y2 - 1), fill=lo)


def button(icon, label, row):
    dark, mid, light, ink = ROW[row]
    im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
    plate(d, (0, 0, 31, 31), mid, light, dark, icons.LINE)
    d.rectangle((2, 20, 29, 29), fill=dark)
    for i in range(6): d.line((2, 2 + i, 29, 2 + i), fill=tuple(int(a + (b - a) * (6 - i) * .05) for a, b in zip(mid, light)))
    if icon:
        c = icons.C(); getattr(icons, icon)(c); im.alpha_composite(c.line(), (3, 1))
    text(im, (16 - len(label) * 5 + (len(label) < 3), 20), label, 10, ink, icons.LINE)
    return im


def sun(d, cx, cy, r):
    import math
    for i in range(16):
        a = math.pi * i / 8; q = r * (2.0 if i % 2 == 0 else 1.55)
        d.polygon([(cx + math.cos(a + s) * r * .95, cy + math.sin(a + s) * r * .95) for s in (-.2, .2)] + [(cx + math.cos(a) * q, cy + math.sin(a) * q)],
                  fill=GL if i % 2 == 0 else GM)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GD); d.ellipse((cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1), fill=GL)
    d.ellipse((cx - r + 3, cy - r + 2, cx + r - 4, cy + r - 5), fill=GH)


def wing(d, cx, cy, s):
    for i, (n, y) in enumerate(((62, -9), (50, -4), (36, 1))):
        pts = [(cx + s * 12, cy + y + 6), (cx + s * n, cy + y - 6), (cx + s * (n - 8), cy + y + 2), (cx + s * 12, cy + y + 12)]
        d.polygon(pts, fill=(GH, GL, GM)[i], outline=GD)


def back():
    im = Image.new('RGBA', (352, (222 + UP) * 2)); d = ImageDraw.Draw(im); T = UP * 2; B = im.height - 1
    # 外框：深蓝底、金边、四角包金
    plate(d, (0, T, 351, B), NAVY1, GH, GM, icons.LINE)
    d.rectangle((2, T + 2, 349, B - 2), outline=GL); d.rectangle((3, T + 3, 348, B - 3), outline=GD); d.rectangle((4, T + 4, 347, B - 4), fill=NAVY1)
    for x, sx in ((4, 1), (347, -1)):
        for y, sy in ((T + 4, 1), (B - 4, -1)):
            for i in range(9): d.line((x, y + sy * i, x + sx * (8 - i), y + sy * i), fill=GL if i % 3 else GD)
    # 标题
    for i in range(26): d.line((12, T + 5 + i, 339, T + 5 + i), fill=tuple(int(a + (b - a) * (1 - i / 26) * .8) for a, b in zip(NAVY1, NAVY3)))
    wing(d, 176, T + 6, -1); wing(d, 176, T + 6, 1); sun(d, 176, T + 6, 11)
    text(im, (18, T + 10), '圣光之城', 12, GH, NAVY0)
    text(im, (334 - 48, T + 10), '生存一区', 12, GH, NAVY0)
    # 第一行：任务横幅
    y = SY(0)
    d.polygon([(SX(1) + 12, y + 3), (SX(7) + 24, y + 3), (SX(8) - 4, y + 18), (SX(7) + 24, y + 33), (SX(1) + 12, y + 33), (SX(1) + 4, y + 18)], fill=GD)
    d.polygon([(SX(1) + 14, y + 5), (SX(7) + 22, y + 5), (SX(8) - 8, y + 18), (SX(7) + 22, y + 31), (SX(1) + 14, y + 31), (SX(1) + 8, y + 18)], fill=GL)
    d.rectangle((SX(1) + 16, y + 6, SX(7) + 20, y + 7), fill=GH); d.rectangle((SX(1) + 16, y + 29, SX(7) + 20, y + 30), fill=GM)
    text(im, (SX(2) - 6, y + 12), '不知道干啥', 12, h('5a2c08'))
    text(im, (SX(5) + 20, y + 12), '先点这里', 12, h('5a2c08'))
    for x, s in ((SX(4) - 12, 1), (SX(5) + 11, -1)): d.polygon([(x, y + 13), (x, y + 23), (x + s * 6, y + 18)], fill=h('c0392b'))
    # 四行分类
    for r, (k, name, tip) in enumerate((('chuansong', '传送', '点了就走'), ('zhandou', '战斗', '死了不掉东西'), ('jinrong', '金融', ''), ('gongneng', '功能', '')), 1):
        dark, mid, light, ink = ROW[k]; y = SY(r)
        plate(d, (SX(0), y + 1, SX(9) - 1, y + 34), tuple(int(a * .55 + b * .45) for a, b in zip(NAVY0, dark)), mid, dark, icons.LINE)
        d.polygon([(SX(0) + 1, y + 2), (SX(1) - 5, y + 2), (SX(1) + 1, y + 18), (SX(1) - 5, y + 33), (SX(0) + 1, y + 33)], fill=mid)
        d.line([(SX(0) + 1, y + 2), (SX(1) - 5, y + 2), (SX(1) + 1, y + 18)], fill=light); d.line((SX(0) + 1, y + 2, SX(0) + 1, y + 33), fill=light)
        text(im, (SX(0) + 5, y + 12), name, 12, ink, icons.LINE)
        if tip: text(im, (SX(6) + 54 - len(tip) * 5, y + 13), tip, 10, light)
    # 最后一行
    y = SY(5)
    d.line((SX(0), y, SX(9) - 1, y), fill=GD)
    text(im, (SX(0) + 10, y + 13), '鼠标放上去看说明', 10, ROW['hui'][2])
    # 问号：黄色那行右边，原来就有赚钱说明
    d.ellipse((SX(8) + 8, SY(3) + 7, SX(8) + 28, SY(3) + 27), fill=GD); d.ellipse((SX(8) + 9, SY(3) + 8, SX(8) + 27, SY(3) + 26), fill=GL)
    text(im, (SX(8) + 15, SY(3) + 12), '?', 12, h('5a2c08'))
    # 背包：米色条给系统写的「物品栏」垫底
    y = (126 + UP) * 2
    d.rectangle((4, y, 347, y + 1), fill=GM); d.rectangle((4, y + 2, 347, y + 22), fill=CREAM); d.rectangle((4, y + 23, 347, y + 24), fill=CREAM2)
    for r in range(4):
        for c in range(9):
            x, y = SX(c), ((139 + 18 * r if r < 3 else 197) + UP) * 2
            d.rectangle((x, y, x + 35, y + 35), fill=NAVY3); d.rectangle((x, y, x + 34, y + 34), fill=NAVY0); d.rectangle((x + 2, y + 2, x + 33, y + 33), fill=NAVY2)
    return im


if __name__ == '__main__':
    im = back().copy()
    for s, b in BUTTONS.items(): im.alpha_composite(button(*b), (SX(s % 9) + 2, SY(s // 9) + 2))
    bg = Image.new('RGBA', im.size, h('6d8a5c')); bg.alpha_composite(im); bg.resize((bg.width * 3, bg.height * 3), 0).crop((0, 0, 1056, 860)).save('/tmp/w/mock.png')
