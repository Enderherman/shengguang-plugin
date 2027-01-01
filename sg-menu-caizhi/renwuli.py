"""任务里面的每一级：章节、每日和每周委托、远征悬赏、地皮评选、钓鱼大赛、藏宝图、新手页（SG-Quest 的 Look.dress）。
任务图标还是原版物品，做没做完靠后面那块底色（PLATES，画在标题里），所以加任务、换任务图标不用出新包。
固定按钮和 guanli.py 一样按名字第一段认，标记 sg:gl:<名字>。"""
from PIL import Image, ImageDraw
import icons, jiemian, menu, renwu
from guanli import B, I, pai, tag
from jiemian import band, frame, line, tile, wells
from menu import GD, GL, NAVY0, NAVY2, NAVY3, ROW, SX, SY, h, plate, text

# 底色：能领奖 / 做完了 / 正在做 / 没解锁
COL = {'ling': ('7a4a08', 'e0a02a', 'ffe79a'), 'wan': ('1f5a2c', '3f9a4c', '8fe08a'), 'zuo': ('2b4a8f', '3f6fc4', '8fc0ff'), 'suo': ('151a30', '232a47', '39426a')}
WORD = {'ling': ('领奖', 'fff3b8'), 'wan': ('做完', 'd8ffcf'), 'zuo': ('在做', 'dcebff')}


def plates():
    """[(状态, 字不字, 图)]：格子大小 18×18（两倍 36×36），按标题里的顺序。"""
    out = []
    for s in ('ling', 'wan', 'zuo', 'suo'):
        a, b, c = COL[s]; im = Image.new('RGBA', (36, 36)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 35, 35), fill=icons.LINE); d.rectangle((1, 1, 34, 34), fill=h(c)); d.rectangle((3, 3, 32, 32), fill=h(a))
        for i in range(12): d.line((3, 32 - i, 32, 32 - i), fill=tuple(int(p + (q - p) * (12 - i) / 12) for p, q in zip(h(a), h(b))))
        out.append(im)
    for s in ('ling', 'wan', 'zuo'):
        a, b, c = COL[s]; im = Image.new('RGBA', (36, 36)); d = ImageDraw.Draw(im)
        d.polygon([(18, 2), (13, 7), (23, 7)], fill=h(c)); plate(d, (1, 7, 34, 23), h(b), h(c), h(a), icons.LINE); text(im, (8, 10), WORD[s][0], 10, h(WORD[s][1]), icons.LINE); out.append(im)
    return out


def note(im, r, c, s, col='hui', dy=13, dx=8): text(im, (SX(c) + dx, SY(r) + dy), s, 10, ROW[col][2])


def chip(im, x, y, s, word):
    a, b, c = COL[s]; d = ImageDraw.Draw(im); d.rectangle((x, y, x + 13, y + 13), fill=icons.LINE); d.rectangle((x + 1, y + 1, x + 12, y + 12), fill=h(c)); d.rectangle((x + 3, y + 3, x + 10, y + 10), fill=h(b)); text(im, (x + 18, y + 2), word, 10, h(c if s != 'suo' else '9aa6d8'))


def zhang():
    im, d = frame(6); band(d, 0, 'jin'); wells(d, 1, 5, 1, 8); line(d, 5)
    for c, s, w in ((1, 'zuo', '在做'), (2.55, 'ling', '能领奖'), (5, 'wan', '做完了'), (6.55, 'suo', '没解锁')): chip(im, int(SX(0) + 36 * c) + 4, SY(0) + 11, s, w)
    return im


def weituo(day):
    im, d = frame(5); band(d, 0, 'jin')
    plate(d, (SX(0), SY(1) - 1, SX(9) - 1, SY(3) - 6), NAVY2, NAVY3, NAVY0, icons.LINE)
    note(im, 0, 0, '做完点一下领奖', 'jin'); note(im, 0, 5, '不想做，右键换一个', 'jin', dx=6)
    if day: band(d, 3, 'gongneng')
    else: note(im, 3, 2, '每周一换新，奖励比每日多', 'hui')
    line(d, 4); return im


def yuanzheng():
    im, d = frame(3); note(im, 0, 0, '去资源世界完成', 'jin'); note(im, 0, 5, '前三名拿大奖', 'jin', dx=12); band(d, 1, 'cheng'); line(d, 2); return im


def pingxuan():
    im, d = frame(6); band(d, 0, 'jin'); band(d, 1, 'zi'); band(d, 2, 'zi'); band(d, 3, 'hui'); band(d, 4, 'gongneng')
    wells(d, 1, 2, 3, 6); wells(d, 2, 3, 1, 8); wells(d, 3, 4, 3, 6); tag(im, d, 1, '本周', 'zi'); tag(im, d, 3, '上周', 'hui'); tag(im, d, 4, '参加', 'gongneng')
    note(im, 1, 6, '点一下去看', 'zi'); line(d, 5); return im


def diaoyu():
    im, d = frame(3); note(im, 0, 0, '每晚 8 点到 10 点', 'chuansong'); note(im, 0, 5, '比谁的鱼最大', 'chuansong', dx=12); band(d, 1, 'chuansong'); line(d, 2); return im


def cangbao():
    im, d = frame(5); band(d, 0, 'jin')
    plate(d, (SX(3) - 6, SY(1) - 1, SX(6) + 5, SY(4) - 2), NAVY2, GL, GD, icons.LINE)
    for r, c in ((1, 4), (2, 3), (2, 4), (2, 5), (3, 4)): wells(d, r, r + 1, c, c + 1)
    note(im, 1, 0, '四张残片', 'jin'); note(im, 3, 0, '拼成一张图', 'jin'); note(im, 1, 6, '多的能换', 'hui', dx=14); line(d, 4); return im


def xinshou():
    im, d = frame(5); band(d, 0, 'gongneng'); note(im, 0, 0, '不用一次看完', 'gongneng'); note(im, 0, 5, '跟着中间那格做就行', 'gongneng', dx=6)
    band(d, 1, 'jin'); note(im, 1, 3, '先做', 'jin', dx=6); text(im, (SX(5) + 2, SY(1) + 13), '点它', 10, ROW['jin'][2]); wells(d, 1, 2, 4, 5)
    plate(d, (SX(0), SY(2) + 1, SX(9) - 1, SY(4) - 2), NAVY2, NAVY3, NAVY0, icons.LINE)
    line(d, 4); return im


BACK = {'rz_zhang': zhang, 'rz_meiri': lambda: weituo(True), 'rz_meizhou': lambda: weituo(False), 'rz_yuanzheng': yuanzheng, 'rz_pingxuan': pingxuan, 'rz_diaoyu': diaoyu, 'rz_cangbao': cangbao, 'rz_xinshou': xinshou}

_T = [
    ('book', '本章进度', 'jindu', '进度', 'hui'), ('chest', '章节奖励', 'xiangzi', '奖励', 'jin'), ('arrow', '返回任务总览', 'fanhui', '返回', 'gongneng'), ('arrow', '返回任务菜单', 'fanhui', '返回', 'gongneng'), ('arrow', '返回主菜单', 'fanhui', '返回', 'gongneng'), ('arrow', '打开主菜单', 'fanhui', '主菜单', 'gongneng'),
    ('clock', '今天的委托', 'wenhao', '说明', 'hui'), ('chest_minecart', '这周的大单', 'wenhao', '说明', 'hui'), ('chest_minecart', '看每周大单', 'xiangzi', '看每周', 'chuansong'), ('clock', '看每日委托', 'qiandao', '看每日', 'chuansong'),
    ('ender_chest', '幸运箱', I('ender_eye'), '幸运箱', 'zi'), ('chest', '幸运箱', 'dagou', '开过了', 'hui'), ('campfire', '连续天数', I('campfire'), '连续', 'cheng'),
    ('clock', '本期远征悬赏', 'wenhao', '说明', 'hui'),
    ('bricks', '每周地皮评选', 'pingxuan', '评选', 'jin'), ('compass', '开始逛', 'luopan', '开始逛', 'jin'), ('gold_ingot', '我的打分奖励', 'qian', '奖励', 'jinrong'), ('painting', '本周主题', I('painting'), '主题', 'zi'), ('painting', '本周没有主题', I('painting'), '没主题', 'hui'),
    ('grass_block', '我的地皮', 'fangzi', '我的', 'gongneng'), ('nether_star', '规则', 'shu', '规则', 'hui'), ('lime_dye', '走进地皮弹打分条', 'dagou', '提醒开', 'gongneng'), ('gray_dye', '走进地皮弹打分条', 'guanbi', '提醒关', 'hui'),
    ('gold_block', '第', 'paihang', '第一', 'jin'), ('iron_block', '第', 'paihang', '第二', 'hui'), ('copper_block', '第', 'paihang', '第三', 'cheng'), ('bricks', '第', 'fangzi', '上榜', 'zi'), ('glass', '第', 'wenhao', '空着', 'hui'), ('glass', '上周第', 'wenhao', '没有', 'hui'),
    ('fishing_rod', '钓鱼大赛', 'yu', '大赛', 'chuansong'), ('tropical_fish', '本场排行', 'paihang', '本场', 'jin'), ('gold_ingot', '上一场前三', 'paihang', '上一场', 'hui'), ('book', '计分规则', 'shu', '规则', 'hui'),
    *[x for s in '东南西北' for x in (('globe_banner_pattern', '残片' + s, 'dituzi', s + ' 有', 'jin'), ('gray_dye', '残片' + s, 'wenhao', s + ' 缺', 'hui'))], ('filled_map', '拼成藏宝图', 'cangbao', '点我拼', 'jin'), ('map', '还拼不起来', 'dituzi', '还缺', 'hui'), ('hopper', '多余的换缺的', 'paixu', '换残片', 'gongneng'),
    ('knowledge_book', '怎么玩', 'wenhao', '怎么玩', 'hui'), ('golden_shovel', '寻宝榜', 'paihang', '寻宝榜', 'jinrong'),
    ('knowledge_book', '新手上路', 'shu', '新手', 'gongneng'), ('writable_book', '接着做生存任务', 'renwu', '任务', 'jin'), ('compass', '常用操作', 'luopan', '操作', 'hui'), ('oak_door', '盖个家', 'dipi', '盖家', 'gongneng'), ('diamond_pickaxe', '挖矿探险', 'ziyuan', '挖矿', 'chuansong'),
    ('iron_sword', '打怪爬塔', 'jianta', '爬塔', 'zhandou'), ('gold_ingot', '赚钱买东西', 'qian', '赚钱', 'jinrong'), ('fishing_rod', '钓鱼种地', 'yu', '钓鱼', 'chuansong'), ('clock', '每天上线做什么', 'qiandao', '每天', 'jin'),
    ('lime_dye', '新手引导', 'dagou', '引导开', 'gongneng'), ('gray_dye', '新手引导', 'guanbi', '引导关', 'hui')]


def tiles():
    out = [(it, k, tile(s, n, r)) for it, k, s, n, r in _T]
    im = pai('wenhao', 'hui', (3, 6)); im.paste((0, 0, 0, 0), (0, 0, 32, 32)); d = ImageDraw.Draw(im)   # 没解锁的任务：一把锁
    d.rounded_rectangle((10, 4, 21, 18), 4, outline=icons.LINE, width=5); d.rounded_rectangle((11, 5, 20, 18), 4, outline=h('7d88b0'), width=3)
    d.rectangle((6, 14, 25, 28), fill=icons.LINE); d.rectangle((7, 15, 24, 27), fill=h('59648c')); d.rectangle((7, 15, 24, 15), fill=h('8b98cc')); d.rectangle((14, 18, 17, 24), fill=icons.LINE)
    return out + [('gray_dye', '锁', im)]
