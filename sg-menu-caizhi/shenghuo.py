"""桃源生活：二级菜单（zMenu 的 taoyuan.yml）和 SG-Shenghuo 的界面。标记和 changyong.py 一样按按钮名字认。"""
import icons
from changyong import box, w1
from guanli import B, I
from jiemian import band, frame, line, tile, wells
from menu import GD, GL, NAVY2, ROW, SX, SY, h, plate, text
from renwuli import note


def taoyuan():
    im, d = frame(3); note(im, 0, 0, '种田赚钱之外，换个玩法', 'gongneng'); band(d, 1, 'gongneng'); text(im, (SX(0) + 5, SY(1) + 12), '桃源', 12, ROW['gongneng'][3], icons.LINE)
    text(im, (SX(6) + 12, SY(1) + 13), '鼠标放上去看说明', 10, ROW['gongneng'][2]); line(d, 2); return im


def kuang(d, r, c, c2=None): plate(d, (SX(c) - 6, SY(r) - 6, SX(c2 or c + 1) + 5, SY(r + 1) + 5), NAVY2, GL, GD, icons.LINE); wells(d, r, r + 1, c, c2 or c + 1)


def hai(im, d, r0, r1):
    """一片海：上面浅，越往下越深，几道浪。"""
    plate(d, (SX(0), SY(r0) + 1, SX(9) - 1, SY(r1) - 2), h('1d4f86'), h('5fb2f2'), h('14305e'), icons.LINE); y0, y1 = SY(r0) + 3, SY(r1) - 4
    for y in range(y0, y1): d.line((SX(0) + 2, y, SX(9) - 3, y), fill=tuple(int(a + (b - a) * (y - y0) / (y1 - y0)) for a, b in zip(h('2a6ba8'), h('15355f'))))
    for i in range(3):
        for x in range(SX(0) + 8 + i * 14, SX(9) - 24, 44): yy = y0 + 20 + i * 30; d.line([(x, yy), (x + 4, yy - 2), (x + 8, yy), (x + 12, yy - 2), (x + 16, yy)], fill=h('4b93d1'))


def shangdui():
    im, d = frame(6); band(d, 0, 'jin'); note(im, 0, 0, '下线了船也在走', 'jin'); note(im, 0, 5, '一次跑一趟', 'jin', dx=12); hai(im, d, 1, 4)
    for c in (2, 4, 6): kuang(d, 2, c)
    band(d, 4, 'gongneng'); line(d, 5); return im


def zhuanghuo():
    im, d = frame(6); band(d, 0, 'jin'); note(im, 0, 0, '同类的货都收', 'jin'); note(im, 0, 5, '至少装两类才能满', 'jin', dx=12); wells(d, 1, 3, 1, 8)
    note(im, 3, 0, '左键装一组，右键能装多少装多少', 'hui'); band(d, 4, 'cheng'); line(d, 5); return im


def rizhi(): im, d = frame(6); note(im, 0, 0, '最近十四趟，鼠标放上去看', 'jin'); wells(d, 1, 3, 1, 8); line(d, 5); return im


def fengwu():
    im, d = frame(6); note(im, 0, 0, '带锁的还没带回来', 'jin')
    for r, c in ((1, 'chuansong'), (2, 'gongneng'), (3, 'zi')): band(d, r, c, 0, 1); wells(d, r, r + 1, 1, 9)
    note(im, 4, 0, '一条航线八件，集齐送称号', 'hui'); line(d, 5); return im


def chaguan():
    im, d = frame(6); band(d, 0, 'jin'); note(im, 0, 0, '不花钱，不赌金币', 'jin'); note(im, 0, 5, '人不够加机器人', 'jin', dx=12); note(im, 1, 0, '先去茶馆，再开一桌', 'hui'); band(d, 2, 'jinrong'); note(im, 3, 0, '打到一半走开了，点下面回去', 'hui'); band(d, 4, 'gongneng'); line(d, 5); return im


def laike():
    im, d = frame(6); band(d, 0, 'jin'); note(im, 0, 0, '客人不会自己走', 'jin'); note(im, 0, 5, '招待了涨交情', 'jin', dx=12); note(im, 1, 0, '在等你的客人，点一下招待', 'hui'); kuang(d, 2, 2, 7); band(d, 4, 'gongneng'); line(d, 5); return im


def zhaodai():
    im, d = frame(6); band(d, 0, 'jin'); w1(d, 4); note(im, 1, 0, '客人想要', 'hui'); kuang(d, 2, 4); note(im, 3, 0, '在自己的领地或地皮里才能招待', 'hui'); band(d, 4, 'gongneng', 0, 5); band(d, 4, 'hui', 5, 9); line(d, 5); return im


def jiaoqing():
    im, d = frame(6); note(im, 0, 0, '满一颗心有一封来信和礼物', 'jin'); box(d, 1, 2); box(d, 3, 4); w1(d, 10, 12, 14, 16, 28, 30, 32, 34); note(im, 4, 0, '五颗心满了，就搬进主城住下', 'hui'); line(d, 5); return im


def huoban():
    im, d = frame(6); band(d, 0, 'jin'); note(im, 0, 0, '同时只能带一只', 'jin'); note(im, 0, 5, '练技能它就升级', 'jin', dx=12); kuang(d, 1, 4); text(im, (SX(2) + 10, SY(1) + 13), '正带着', 10, ROW['cheng'][2])
    note(im, 2, 0, '点一下换着带，带锁的还没遇到', 'hui'); wells(d, 3, 5, 1, 8); line(d, 5); return im


def huoban_xuan():
    im, d = frame(6); band(d, 0, 'jin'); note(im, 0, 0, '第一只白送', 'jin'); note(im, 0, 5, '别的以后能遇到', 'jin', dx=12); note(im, 1, 0, '挑一只带走', 'hui'); band(d, 2, 'cheng')
    for c in (2, 4, 6): kuang(d, 2, c)
    line(d, 5); return im


BACK = {'taoyuan': taoyuan, 'shangdui': shangdui, 'zhuanghuo': zhuanghuo, 'hanghairizhi': rizhi, 'fengwu': fengwu, 'chaguan': chaguan, 'laike': laike, 'zhaodai': zhaodai, 'jiaoqing': jiaoqing, 'huoban': huoban, 'huoban_xuan': huoban_xuan}
_T = [
    ('oak_chest_boat', '我的商船', 'chuan', '商船', 'jin'), ('cod', '近海', I('cod'), '近海', 'chuansong'), ('cocoa_beans', '南洋', I('cocoa_beans'), '南洋', 'gongneng'), ('spyglass', '远洋', I('spyglass'), '远洋', 'zi'),
    ('bell', '靠岸了，点击收货', 'xiangzi', '收货', 'jin'), ('clock', '正在航行', 'chuan', '航行中', 'chuansong'), ('chest', '船上还有东西', 'xiangzi', '搬货', 'jin'), ('anvil', '升级商船', 'xing', '升级', 'jinrong'), ('writable_book', '航海日志', 'shu', '日志', 'chuansong'), ('spyglass', '异乡风物', 'tujian', '风物', 'zi'),
    ('barrel', '货舱', 'xiangzi', '货舱', 'jinrong'), ('oak_boat', '出海', 'chuan', '出海', 'chuansong'), ('paper', '还没出过海', 'wenhao', '还没有', 'hui'),
    ('oak_door', '去茶馆', I('oak_door'), '去茶馆', 'chuansong'), ('cherry_pressure_plate', '开一桌', 'paizhuo', '开一桌', 'jin'), ('compass', '回到我的牌桌', 'luopan', '回牌桌', 'hui'),
    ('pink_bed', '桃源来客', 'keren', '来客', 'jin'), ('clock', '现在没有客人', 'wenhao', '没客人', 'hui'), ('book', '交情簿', 'shu', '交情', 'zhandou'), ('writable_book', '来信', 'gonggao', '来信', 'chuansong'), ('cake', '招待', I('cake'), '招待', 'jin'), ('oak_door', '送客', I('oak_door'), '送客', 'hui'),
    ('turtle_egg', '小伙伴', 'huoban', '小伙伴', 'jin'), ('turtle_egg', '挑一只带走', 'huoban', '挑一只', 'jin'), ('barrier', '现在没带小伙伴', 'wenhao', '没带', 'hui'), ('ender_eye', '让它出来', I('ender_eye'), '出来', 'gongneng'), ('ender_eye', '让它先躲起来', I('ender_eye'), '躲起来', 'hui'),
    ('oak_boat', '远航商队', 'chuan', '商队', 'chuansong'), ('bowl', '茶馆牌桌', 'paizhuo', '茶馆', 'jinrong'), ('villager_spawn_egg', '桃源来客', 'keren', '来客', 'gongneng'), ('bone', '小伙伴', 'huoban', '小伙伴', 'cheng')]


# 客人按名字认；小伙伴能改名，按编号认，「带」是正带着的那只
_K = [('pink_tulip', '阿桃', I('pink_tulip'), '阿桃', 'zhandou'), ('fishing_rod', '老渔翁', I('fishing_rod'), '渔翁', 'chuansong'), ('crafting_table', '木匠鲁叔', B('crafting_table_top', 'crafting_table_front'), '鲁叔', 'cheng'), ('peony', '花婆婆', I('peony_top'), '花婆婆', 'zi'),
      ('stonecutter', '石匠小石', I('iron_pickaxe'), '小石', 'hui'), ('smoker', '掌勺胖婶', B('smoker_top', 'smoker_front'), '胖婶', 'jinrong'), ('brewing_stand', '陈郎中', I('brewing_stand'), '郎中', 'gongneng'), ('bundle', '货郎阿福', I('bundle'), '阿福', 'jin')]
_P = [('sweet_berries', 'huli', 'fox', '狐狸'), ('carrot', 'tuzi', 'rabbit', '兔子'), ('armadillo_scute', 'qiuyu', 'armadillo', '犰狳'), ('axolotl_bucket', 'meixi', 'axolotl', '美西螈'), ('turtle_scute', 'haigui', 'turtle', '海龟'),
      ('honeycomb', 'mifeng', 'bee', '蜜蜂'), ('goat_horn', 'shanyang', 'goat', '山羊'), ('sniffer_egg', 'xiutan', 'sniffer', '嗅探兽'), ('amethyst_shard', 'yueling', 'allay', '悦灵'), ('cod', 'mao', 'cat', '小猫')]


def tiles():
    return [(it, k, tile(s, n, r)) for it, k, s, n, r in _T] + [(it, k, tile(s, n, r)) for it, k, s, n, r in _K] + [(it, k + e, tile(I(m + '_spawn_egg'), n, r)) for it, k, m, n in _P for e, r in (('', 'gongneng'), ('带', 'jin'))]
