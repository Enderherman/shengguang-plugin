"""生存任务总界面（SG-Quest 的 /renwu 第一层）的底图和按钮。格子以线上为准：每行从左边第一格起挨着放。"""
from PIL import Image, ImageDraw
import icons, menu
from menu import ROW, SX, SY, UP, NAVY0, NAVY1, NAVY3, GD, GM, GL, GH, h, plate, text, sun, wing, button
ROWS = (('chuansong', '主线', '从左到右', '按顺序做'), ('jinrong', '支线', '不分先后', '想做就做'), ('gongneng', '委托', '每天每周换新的', '做完换金币'), ('cheng', '活动', '', ''))
ROW['cheng'] = [h(x) for x in ('5e2a10', 'a54f1c', 'ff9f55', 'fff0df')]
# 标记 -> (预览用的格子, 小图, 字, 颜色)
BUTTONS = {'jindu': (0, 'jindu', '进度', 'hui'), 'biaoti': (4, 'renwu', '任务', 'jin'), 'bangzhu': (8, 'wenhao', '怎么做', 'hui'),
           'ch_anjia': (10, 'anjia', '安家', 'chuansong'), 'ch_dixia': (11, 'ziyuan', '地下', 'chuansong'), 'ch_xiajie': (12, 'xiajie', '下界', 'chuansong'),
           'ch_modi': (13, 'modi', '终末', 'chuansong'), 'ch_shouhu': (14, 'shouhu', '守护者', 'chuansong'),
           'ch_tanxian': (19, 'luopan', '探险家', 'jinrong'), 'ch_tianyuan': (20, 'tianyuan', '田园', 'jinrong'), 'ch_lieren': (21, 'lieren', '猎魔人', 'jinrong'),
           'ch_jineng': (22, 'jineng', '绝技', 'jinrong'), 'ch_mingshi': (23, 'mingshi', '名士', 'jinrong'),
           'daily': (28, 'qiandao', '每日', 'gongneng'), 'city': (29, 'zhucheng', '全城', 'gongneng'), 'weekly': (30, 'xiangzi', '每周', 'gongneng'),
           'bounty': (37, 'yuanzheng', '远征', 'cheng'), 'contest': (38, 'pingxuan', '评选', 'cheng'), 'link_yewai': (39, 'yunshi', '奇遇', 'cheng'),
           'fishing': (40, 'yu', '钓鱼', 'cheng'), 'link_nongshu': (41, 'nongshu', '农书', 'cheng'), 'treasure': (42, 'cangbao', '藏宝图', 'cheng'), 'link_shangdui': (43, 'chuan', '商队', 'cheng'), 'link_laike': (44, 'keren', '来客', 'cheng'),
           'menu': (45, 'fanhui', '返回', 'gongneng'), 'all': (49, 'lingqu0', '领取', 'hui'), 'close': (53, 'guanbi', '关闭', 'hong')}


def but(k):
    return button(*BUTTONS[k][1:])


def locked(k):
    """没解锁：整块变灰暗，中间一把锁。"""
    im = but(k); g = im.convert('L')
    im = Image.merge('RGBA', [g.point(lambda v, a=a, b=b: int(a + v * b)) for a, b in ((14, .36), (18, .38), (32, .46))] + [im.getchannel('A')])
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 2, 20, 12), 3, outline=icons.LINE, width=4); d.rounded_rectangle((13, 3, 19, 12), 3, outline=icons.S3, width=2)
    d.rectangle((9, 8, 23, 19), fill=icons.LINE); d.rectangle((10, 9, 22, 18), fill=icons.G2); d.rectangle((10, 9, 22, 9), fill=icons.G4); d.rectangle((10, 18, 22, 18), fill=icons.G1)
    d.rectangle((15, 12, 17, 13), fill=icons.LINE); d.rectangle((16, 13, 16, 15), fill=icons.LINE)
    return im


def badge(state):
    """右上角的角标：ling 红底感叹号（有奖励能领），wan 绿勾（做完了），kai 绿底「开」（正在比赛）。"""
    im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
    fill, hi = {'ling': (icons.R1, icons.R2), 'wan': (icons.E1, icons.E2), 'kai': (icons.E1, icons.E2)}[state]
    d.ellipse((17, 0, 31, 14), fill=icons.LINE); d.ellipse((18, 1, 30, 13), fill=icons.W3); d.ellipse((19, 2, 29, 12), fill=fill); d.arc((19, 2, 29, 12), 190, 290, fill=hi)
    if state == 'ling': d.rectangle((23, 4, 25, 8), fill=icons.W3); d.rectangle((23, 10, 25, 11), fill=icons.W3)
    elif state == 'wan': d.line([(21, 7), (23, 9), (27, 5)], fill=icons.W3, width=2)
    else: d.polygon([(22, 4), (22, 10), (28, 7)], fill=icons.W3)
    return im


def claim():
    """有奖励能领时的「一键领取」：换成金色，打开的箱子。"""
    im = button('lingqu', '可领', 'jin'); im.alpha_composite(badge('ling')); return im


def back():
    im = Image.new('RGBA', (352, (222 + UP) * 2)); d = ImageDraw.Draw(im); T = UP * 2; B = (126 + UP) * 2 - 1
    plate(d, (0, T, 351, B), NAVY1, GH, GM, icons.LINE)
    d.rectangle((2, T + 2, 349, B - 2), outline=GL); d.rectangle((3, T + 3, 348, B - 3), outline=GD); d.rectangle((4, T + 4, 347, B - 4), fill=NAVY1)
    for x, sx in ((4, 1), (347, -1)):
        for y, sy in ((T + 4, 1), (B - 4, -1)):
            for i in range(9): d.line((x, y + sy * i, x + sx * (8 - i), y + sy * i), fill=GL if i % 3 else GD)
    for i in range(26): d.line((12, T + 5 + i, 339, T + 5 + i), fill=tuple(int(a + (b - a) * (1 - i / 26) * .8) for a, b in zip(NAVY1, NAVY3)))
    wing(d, 176, T + 6, -1); wing(d, 176, T + 6, 1); sun(d, 176, T + 6, 11)
    text(im, (18, T + 10), '圣光之城·生存任务', 12, GH, NAVY0)   # 右上角别放字：装了 JEI 之类模组的人，那里有按钮会挡住
    # 第一行：怎么看这一页
    y = SY(0); d.rectangle((SX(1) + 2, y + 5, SX(8) - 4, y + 30), fill=NAVY0, outline=GD)
    dot = badge('ling').crop((17, 0, 32, 15)); im.alpha_composite(dot, (SX(1) + 9, y + 10)); text(im, (SX(1) + 28, y + 13), '有奖励能领', 10, h('ffc9bd'))
    dot = badge('wan').crop((17, 0, 32, 15)); im.alpha_composite(dot, (SX(5) + 9, y + 10)); text(im, (SX(5) + 28, y + 13), '全部做完了', 10, h('cdf7b0'))
    for r, (k, name, a, b) in enumerate(ROWS, 1):
        dark, mid, light, ink = ROW[k]; y = SY(r)
        plate(d, (SX(0), y + 1, SX(9) - 1, y + 34), tuple(int(p * .55 + q * .45) for p, q in zip(NAVY0, dark)), mid, dark, icons.LINE)
        d.polygon([(SX(0) + 1, y + 2), (SX(1) - 5, y + 2), (SX(1) + 1, y + 18), (SX(1) - 5, y + 33), (SX(0) + 1, y + 33)], fill=mid)
        d.line([(SX(0) + 1, y + 2), (SX(1) - 5, y + 2), (SX(1) + 1, y + 18)], fill=light); d.line((SX(0) + 1, y + 2, SX(0) + 1, y + 33), fill=light)
        text(im, (SX(0) + 5, y + 12), name, 12, ink, icons.LINE)
        x = SX(8) + 30
        if r == 1: d.rectangle((SX(1) + 20, y + 16, SX(5) + 20, y + 19), fill=GL)   # 主线几章之间连起来
        if r == 3: text(im, (x - 130, y + 13), a + '，' + b, 10, light)
        elif a: text(im, (x - 40, y + 6), a, 10, light); text(im, (x - 40, y + 19), b, 10, light)
    y = SY(5); d.line((SX(0), y, SX(9) - 1, y), fill=GD)
    text(im, (SX(1) + 10, y + 13), '点开看要做什么', 10, ROW['hui'][2]); text(im, (SX(5) + 10, y + 13), '点它奖励一起领', 10, ROW['hui'][2])
    return im


if __name__ == '__main__':
    im = back()
    st = {'ch_anjia': 'wan', 'ch_dixia': 'ling', 'ch_modi': 'suo', 'ch_shouhu': 'suo', 'ch_mingshi': 'suo', 'daily': 'ling', 'fishing': 'kai', 'city': 'wan'}
    for k, b in BUTTONS.items():
        s = st.get(k); t = locked(k) if s == 'suo' else claim() if k == 'all' else but(k)
        if s and s != 'suo': t.alpha_composite(badge(s))
        im.alpha_composite(t, (SX(b[0] % 9) + 2, SY(b[0] // 9) + 2))
    bg = Image.new('RGBA', im.size, h('6d8a5c')); bg.alpha_composite(im); bg.resize((bg.width * 3, bg.height * 3), 0).crop((0, 0, 1056, 860)).save('/tmp/w/mock.png')
