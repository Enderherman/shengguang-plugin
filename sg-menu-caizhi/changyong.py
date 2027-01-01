"""其它常用界面：求购、野外图鉴、鱼类图鉴和鱼王榜、怪物图鉴、悬赏板、称号、天赋、宝石、共建、深渊之塔、装修、公告栏、排行榜。
标记和 guanli.py 一样按按钮名字认；同一种东西要分状态的（「锁」「亮」「领奖」）由插件用 Look.mark 直接指定。"""
from PIL import Image, ImageDraw
import icons, menu
from guanli import B, I, ge, pai, pian, tag
from jiemian import band, frame, line, tile, wells
from menu import GD, GL, NAVY0, NAVY2, NAVY3, ROW, SX, SY, h, plate, text
from renwuli import note


def w1(d, *slots):
    for s in slots: wells(d, s // 9, s // 9 + 1, s % 9, s % 9 + 1)


def box(d, r0, r1, c0=0, c1=9): plate(d, (SX(c0), SY(r0) + 1, SX(c1) - 1, SY(r1) - 2), NAVY2, NAVY3, NAVY0, icons.LINE)


def tujian(rows, foot=True):
    def f():
        im, d = frame(rows); n = rows - foot
        for r in range(n): band(d, r, 'jin', 0, 1)
        wells(d, 0, n, 1, 9)
        if foot: line(d, n)
        return im
    return f


def qg_queren():
    im, d = frame(6); plate(d, (SX(4) - 8, SY(2) - 8, SX(5) + 7, SY(3) + 7), NAVY2, GL, GD, icons.LINE); w1(d, 22); note(im, 0, 0, '确定不收了吗', 'jin')
    note(im, 4, 2, '剩下的货款退给你', 'hui', dx=12); line(d, 5); return im


def xs():
    im, d = frame(4); band(d, 0, 'jin'); note(im, 0, 0, '打完点一下领奖', 'jin'); note(im, 0, 5, '打怪自动算进度', 'jin', dx=12); box(d, 1, 3); w1(d, 11, 13, 15, 20, 24)
    band(d, 3, 'zi', 3, 6); w1(d, 31); text(im, (SX(3) + 6, SY(3) + 13), '每周', 10, ROW['zi'][2]); return im


def ch(rows):
    def f(): im, d = frame(rows); band(d, 0, 'jin'); note(im, 0, 0, '点名牌戴上，带锁的还没拿到', 'jin'); wells(d, 1, rows - 1); line(d, rows - 1); return im
    return f


def lt(): im, d = frame(3); note(im, 0, 0, '点一下，开或者关', 'jin'); band(d, 1, 'chuansong'); line(d, 2); return im


def tf():
    im, d = frame(6); band(d, 0, 'jin'); note(im, 0, 5, '点一下加 1 点', 'jin', dx=10); note(im, 0, 0, '灰的还没点', 'jin')
    for r, c in ((1, 'zhandou'), (2, 'cheng'), (3, 'chuansong'), (4, 'gongneng')): band(d, r, c)
    line(d, 5); return im


def bs():
    im, d = frame(6); band(d, 0, 'jin'); band(d, 1, 'zi'); w1(d, 11, 12, 13, 14, 15); note(im, 2, 0, '上面点装备镶宝石，下面点宝石合成', 'hui')
    for r in (3, 4): band(d, r, 'jinrong', 0, 1); wells(d, r, r + 1, 1, 8)
    line(d, 5); return im


def bs_xiang():
    im, d = frame(6); band(d, 0, 'jin'); w1(d, 4); band(d, 1, 'zi'); note(im, 1, 0, '宝石孔', 'zi'); note(im, 1, 6, '点了能拆', 'zi', dx=14); note(im, 2, 0, '点背包里的宝石，镶上去不要钱', 'hui')
    wells(d, 3, 5); line(d, 5); return im


def bs_xuan(): im, d = frame(3); band(d, 1, 'zi'); wells(d, 1, 2, 1, 8); line(d, 2); return im


def jq(): im, d = frame(4); note(im, 0, 0, '左键用一张，按住 Shift 左键全用完', 'gongneng'); wells(d, 1, 3, 1, 8); line(d, 3); return im


def gj(gong=True):
    im, d = frame(6); band(d, 0, 'jin'); note(im, 0, 0, '大家一起盖房子', 'jin'); note(im, 0, 5, '盖好多一样玩法', 'jin', dx=12); band(d, 1, 'gongneng'); note(im, 2, 0, '上面是房子，亮着的点了就进去', 'hui'); band(d, 3, 'cheng') if gong else note(im, 3, 0, '现在没有在盖的，开工会全服通知', 'hui'); line(d, 5); return im


def gj_bu(): im, d = frame(5); band(d, 0, 'jin'); note(im, 1, 0, '点包裹，把背包里对得上的交进去', 'hui'); band(d, 2, 'cheng'); line(d, 4); return im


def gj_chu():
    im, d = frame(6); band(d, 0, 'jin'); box(d, 1, 4); w1(d, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19, 20, 23, 24, 27, 28, 29)
    plate(d, (SX(4) - 3, SY(3) - 2, SX(8) + 2, SY(4) + 1), NAVY2, GL, GD, icons.LINE); wells(d, 3, 4, 4, 8); band(d, 4, 'gongneng'); line(d, 5); return im


def gj_jiu(): im, d = frame(5); band(d, 0, 'jin'); box(d, 1, 2); w1(d, 10, 11, 12, 14, 15, 16); note(im, 2, 0, '鼠标放上去看怎么酿，下面是要搭的设备', 'hui'); band(d, 3, 'cheng'); w1(d, 29, 31, 33); line(d, 4); return im


def gj_nong():
    im, d = frame(5); band(d, 0, 'jin'); note(im, 0, 0, '自己动手收才算', 'jin')
    for r in (1, 2, 3):
        for c in (0, 5): band(d, r, 'gongneng', c, c + 1); wells(d, r, r + 1, c + 1, c + 4)
    line(d, 4); return im


def gj_wu(): im, d = frame(6); band(d, 0, 'jin'); note(im, 0, 0, '亮的有人捐过了', 'jin'); wells(d, 1, 5); line(d, 5); return im


def sy():
    im, d = frame(6); note(im, 0, 0, '每清一层自己选路，死了不掉东西', 'zi'); band(d, 1, 'zi')
    plate(d, (SX(4) - 8, SY(1) - 6, SX(5) + 7, SY(2) + 5), ROW['zi'][0], GL, GD, icons.LINE)
    band(d, 3, 'hui'); band(d, 4, 'hui'); tag(im, d, 3, '准备', 'chuansong'); tag(im, d, 4, '看看', 'hui'); line(d, 5); return im


def sy_zt():
    im, d = frame(6); wells(d, 0, 3); plate(d, (SX(0) - 1, SY(3) - 1, SX(9), SY(5)), NAVY2, GL, GD, icons.LINE); wells(d, 3, 5); return im


def sy_xuan(rows):
    def f(): im, d = frame(rows); note(im, 0, 0, '挑一个，点了就定', 'zi'); [band(d, r, 'zi') for r in range(1, rows - 1)]; line(d, rows - 1); return im
    return f


def sy_tf(): im, d = frame(6); note(im, 0, 0, '右下角的数字是等级，发光的满级了', 'zi'); box(d, 1, 4); w1(d, 10, 12, 14, 16, 19, 21, 23, 25, 28, 30, 32, 34); line(d, 5); return im


def sy_ge(): im, d = frame(6); note(im, 0, 0, '点一下，用碎片换', 'zi'); wells(d, 1, 5, 1, 8); line(d, 5); return im


def sy_zf():
    im, d = frame(6)
    for r, c in enumerate(('hong', 'jin', 'cheng', 'chuansong', 'zi', 'hui')): band(d, r, c, 1, 2)
    wells(d, 0, 6, 2, 7); plate(d, (SX(8) - 3, SY(0) - 2, SX(9) + 1, SY(6) + 1), NAVY2, GL, GD, icons.LINE); wells(d, 0, 6, 8, 9)
    for i, s in enumerate('两派融合'): text(im, (SX(7) + 11, SY(1) + 10 + i * 26), s, 12, ROW['jin'][2], icons.LINE)
    return im


def sy_bang(): im, d = frame(6); note(im, 1, 2, '鼠标放上去看名次', 'jin', dx=10); band(d, 2, 'jin'); line(d, 5); return im


def sy_dui(): im, d = frame(6); note(im, 0, 0, '最多四个人一起爬', 'gongneng'); band(d, 1, 'gongneng'); w1(d, 10, 12, 14, 16); note(im, 2, 0, '点下面的人，请他进队', 'hui'); wells(d, 3, 5); line(d, 5); return im


def zj():
    im, d = frame(6); band(d, 0, 'gongneng'); box(d, 1, 3); note(im, 2, 5, '点了就摆好', 'hui', dx=10); band(d, 3, 'chuansong'); note(im, 3, 6, '先选部位', 'chuansong', dx=10)
    band(d, 4, 'jinrong', 0, 3); band(d, 4, 'zi', 4, 5); band(d, 4, 'cheng', 6, 9); note(im, 5, 0, '左键加，右键减', 'hui'); line(d, 5); return im


def gg(zu=False):
    im, d = frame(6); wells(d, 0, 4, 1, 7); box(d, 0, 4, 7, 9)
    for i, (s, c) in enumerate((('绿的', 'jin'), ('点了租', 'hui'), ('红的', 'jin'), ('有人了', 'hui')) if zu else (('左键', 'jin'), ('去他的店', 'hui'), ('右键', 'jin'), ('看详情', 'hui'))): text(im, (SX(7) + 8, SY(0) + 14 + i * 30), s, 12 if c == 'jin' else 10, ROW[c][2])
    note(im, 4, 0, '一共二十四块，每人能租一块', 'hui'); line(d, 5); return im


def gg_wo(): im, d = frame(3); w1(d, 4); band(d, 1, 'hui'); line(d, 2); return im


def paihang(): im, d = frame(3); note(im, 0, 0, '看看谁最厉害', 'jin'); band(d, 1, 'jin'); line(d, 2); return im


BACK = {'yw': tujian(5, False), 'tj': tujian(6), 'qg_queren': qg_queren, 'xs': xs, **{'ch_%d' % n: ch(n) for n in (3, 4, 5, 6)}, 'lt': lt, 'tf': tf, 'bs': bs, 'bs_xiang': bs_xiang, 'bs_xuan': bs_xuan, 'jq': jq,
        'gj': gj, 'gj_xian': lambda: gj(False), 'gj_bu': gj_bu, 'gj_chu': gj_chu, 'gj_jiu': gj_jiu, 'gj_nong': gj_nong, 'gj_wu': gj_wu, 'sy': sy, 'sy_zt': sy_zt, 'sy_xuan3': sy_xuan(3), 'sy_xuan4': sy_xuan(4), 'sy_tf': sy_tf, 'sy_ge': sy_ge, 'sy_zf': sy_zf,
        'sy_bang': sy_bang, 'sy_dui': sy_dui, 'zj': zj, 'gg': gg, 'gg_zu': lambda: gg(True), 'gg_wo': gg_wo, 'paihang': paihang}

_T = [
    # 求购
    ('writable_book', '我的求购', 'shu', '我的', 'jinrong'), ('chest', '返回全部求购', 'fanhui', '看全部', 'gongneng'), ('oak_sign', '怎么发布求购', 'wenhao', '怎么发', 'hui'), ('ender_chest', '领取收购到的货', 'xiangzi', '领货', 'jin'), ('barrel', '领取收购到的货', 'xiangzi', '没有货', 'hui'),
    ('red_concrete', '取消求购并退款', 'guanbi', '不收了', 'hong'), ('arrow', '返回，不取消', 'fanhui', '返回', 'gongneng'),
    # 图鉴
    *[(it, k, s, n, r) for k, s, n, r in (('野外遗迹', B('mossy_stone_bricks'), '遗迹', 'jinrong'), ('地面精英', 'lieren', '地面', 'gongneng'), ('地下精英', 'ziyuan', '地下', 'hui'), ('异界精英', 'xiajie', '异界', 'zhandou'), ('遗迹旧物', I('clock_00'), '旧物', 'zi')) for it in ('book', 'enchanted_book')],
    ('water_bucket', '河流湖泊', I('water_bucket'), '河湖', 'chuansong'), ('prismarine_shard', '大海', I('prismarine_shard'), '大海', 'chuansong'), ('lily_pad', '沼泽丛林', I('lily_pad', '5fb23a'), '沼泽', 'gongneng'), ('snow_block', '雪地', B('snow'), '雪地', 'hui'), ('glow_berries', '地下溶洞', I('glow_berries'), '溶洞', 'cheng'),
    ('book', '怎么玩', 'wenhao', '怎么玩', 'hui'), ('nautilus_shell', '全部集齐', I('nautilus_shell'), '全集齐', 'jin'), ('heart_of_the_sea', '谁的鱼王最多', 'paihang', '鱼王榜', 'jin'), ('book', '看我的图鉴', 'yu', '图鉴', 'chuansong'),
    # 悬赏板
    ('oak_sign', '刷怪悬赏板', 'wenhao', '说明', 'hui'), ('paper', '在打', 'lieren', '在打', 'zhandou'), ('chest', '领奖', 'xiangzi', '领奖', 'jin'), ('lime_stained_glass_pane', '领过', 'dagou', '领过了', 'gongneng'),
    # 称号
    ('barrier', '不使用称号', 'guanbi', '不戴', 'hong'), ('book', '当前称号', I('name_tag'), '现在', 'jin'), ('writable_book', '聊天显示设置', 'gonggao', '聊天', 'chuansong'), ('oak_door', '关闭', 'guanbi', '关闭', 'hong'), ('arrow', '返回我的称号', 'fanhui', '返回', 'gongneng'), ('writable_book', '别人看到的样子', I('spyglass'), '样子', 'jin'),
    *[(it, k + s, p, n + s, r) for it, k, p, n in (('shield', '公会名称', 'gonghui', '公会'), ('golden_sword', '军衔等级', I('golden_sword'), '军衔'), ('poppy', '已婚/未婚', I('poppy'), '婚姻')) for s, r in (('开', 'gongneng'), ('关', 'hui'))],
    # 天赋
    ('nether_star', '还能点', 'xing', '点数', 'jin'), ('sunflower', '洗点', 'huishou', '洗点', 'jinrong'), ('red_dye', '再点一次就洗点', 'huishou', '再点', 'hong'),
    ('diamond_sword', '剑', I('diamond_sword'), '剑', 'zhandou'), ('mace', '重兵', I('mace'), '重兵', 'cheng'), ('shield', '盾', I('iron_chestplate'), '盾', 'chuansong'), ('crossbow', '弓弩', I('crossbow_standby'), '弓弩', 'gongneng'),
    *[(it, k, s, k, r if it != 'gray_dye' else 'hui') for m, k, s, r in (('iron_sword', '利刃', I('iron_sword'), 'zhandou'), ('blaze_powder', '连斩', I('blaze_powder'), 'zhandou'), ('feather', '横扫', I('feather'), 'zhandou'), ('iron_axe', '重击', I('iron_axe'), 'cheng'), ('anvil', '破甲', I('iron_nugget'), 'cheng'), ('iron_boots', '站稳', I('iron_boots'), 'cheng'),
      ('iron_chestplate', '坚盾', I('iron_chestplate'), 'chuansong'), ('golden_sword', '反击', I('golden_sword'), 'chuansong'), ('glistering_melon_slice', '喘息', I('glistering_melon_slice'), 'chuansong'), ('bow', '劲弦', I('bow'), 'gongneng'), ('spyglass', '远射', I('spyglass'), 'gongneng'), ('arrow', '穿透', I('arrow'), 'gongneng')) for it in (m, 'gray_dye')],
    # 宝石、找回神器
    ('anvil', '镶嵌', 'wenhao', '说明', 'hui'), ('smithing_table', '合成二级', I('amethyst_shard'), '合二级', 'jinrong'), ('smithing_table', '合成三级', I('amethyst_shard'), '合三级', 'zi'), ('arrow', '返回兑换', 'fanhui', '返回', 'gongneng'), ('arrow', '返回宝石台', 'fanhui', '返回', 'gongneng'), ('book', '宝石从哪来', 'wenhao', '哪里来', 'hui'),
    ('gray_dye', '主手武器', I('iron_sword'), '没武器', 'hui'), ('gray_dye', '头盔', I('iron_helmet'), '没有', 'hui'), ('gray_dye', '胸甲', I('iron_chestplate'), '没有', 'hui'), ('gray_dye', '护腿', I('iron_leggings'), '没有', 'hui'), ('gray_dye', '战靴', I('iron_boots'), '没有', 'hui'),
    ('light_gray_stained_glass_pane', '空的宝石孔', I('amethyst_shard'), '空孔', 'hui'), ('paper', '背包里没有能镶在这件上的宝石', 'wenhao', '没宝石', 'hui'), ('barrier', '你名下没有神器', 'wenhao', '没有', 'hui'),
    # 共建
    ('cherry_sapling', '共建桃花源', I('cherry_sapling'), '共建', 'jin'), ('cherry_sapling', '返回共建桃花源', 'fanhui', '返回', 'gongneng'), ('orange_stained_glass_pane', '交材料', 'huishouxiang', '交材料', 'cheng'), ('gold_ingot', '交材料有什么奖励', 'qian', '奖励', 'jinrong'),
    *[x for m, k, s, n in (('smoker', '桃源食肆', B('smoker_top', 'smoker_front'), '食肆'), ('brewing_stand', '桃源酒坊', I('brewing_stand'), '酒坊'), ('fishing_rod', '渔港码头', 'yu', '码头'), ('amethyst_cluster', '珍宝阁', I('amethyst_shard'), '珍宝阁'), ('water_bucket', '桃源温泉', I('water_bucket'), '温泉'), ('flower_pot', '桃源茶馆', 'paizhuo', '茶馆'))
      for x in ((m, k, s, n, 'gongneng'), (m, k + '补交', s, '要补交', 'jinrong'), ('gray_dye', k + '没盖', s, '没盖', 'hui'))],
    ('campfire', '桃源食肆', I('campfire'), '食肆', 'jin'), ('wheat', '农书', 'nongshu', '农书', 'gongneng'), ('writable_book', '农书', 'nongshu', '农书', 'jin'), ('firework_rocket', '本月主题', I('firework_rocket'), '本月', 'zi'), ('brewing_stand', '酒坊酒单', I('brewing_stand'), '酒单', 'cheng'), ('writable_book', '今日订单', 'xuanshang', '订单', 'jinrong'),
    ('golden_hoe', '本周最重', 'paihang', '最重', 'jinrong'), ('amethyst_cluster', '万物图鉴', 'tujian', '图鉴', 'jin'), ('chest', '捐出背包里的', 'huishouxiang', '捐出去', 'jinrong'), ('hopper', '背包里没有还缺的东西', 'huishouxiang', '没有捐', 'hui'), ('spyglass', '看全部', 'fangda', '看全部', 'hui'), ('spyglass', '只看还缺的', 'fangda', '看缺的', 'hui'),
    # 深渊之塔
    ('book', '怎么玩', 'wenhao', '怎么玩', 'hui'), ('ender_eye', '进入深渊之塔', 'shenyuan', '出发', 'jin'), ('gold_ingot', '奖励', 'xiangzi', '奖励', 'jinrong'), ('ladder', '起点', 'jianta', '起点', 'chuansong'), ('player_head', '队伍', 'gonghui', '队伍', 'gongneng'), ('nether_star', '天赋', 'xing', '天赋', 'zi'), ('ender_chest', '碎片宝库', 'xiangzi', '宝库', 'zi'),
    ('enchanted_book', '祝福图鉴', 'shu', '祝福', 'chuansong'), ('golden_sword', '每周排行榜', 'paihang', '排行', 'jin'), ('totem_of_undying', '遗物图鉴', I('totem_of_undying'), '遗物', 'jinrong'), ('paper', '我的纪录', 'jindu', '纪录', 'hui'), ('arrow', '返回总菜单', 'fanhui', '返回', 'gongneng'), ('amethyst_shard', '流派', 'jineng', '流派', 'zi'), ('gold_nugget', '塔币', 'qian', '塔币', 'jin'),
    ('oak_door', '离开深渊之塔', I('oak_door'), '离开', 'hong'), ('oak_door', '退出队伍', I('oak_door'), '退队', 'hong'), ('quartz', '换一批', 'huishou', '换一批', 'gongneng'), ('gray_dye', '换一批', 'huishou', '没次数', 'hui'), ('book', '碎片从哪来', 'wenhao', '哪里来', 'hui'),
    ('golden_helmet', '单人榜', I('golden_helmet'), '单人', 'jin'), ('golden_chestplate', '组队榜', 'gonghui', '组队', 'jinrong'), ('clock', '上周', 'shiji', '上周', 'hui'), ('gray_dye', '空位', 'gonghui', '空位', 'hui'),
    # 装修
    ('cake', '吃喝', I('cake'), '吃喝', 'jinrong'), ('apple', '蔬果', I('apple'), '蔬果', 'gongneng'), ('bookshelf', '家具摆设', B('oak_planks', 'bookshelf'), '家具', 'cheng'), ('lantern', '灯和花草', I('lantern'), '灯花草', 'jin'), ('cat_spawn_egg', '小动物', I('cat_spawn_egg'), '动物', 'zhandou'), ('firework_rocket', '节日', I('firework_rocket'), '节日', 'zi'),
    ('gold_ingot', '我的金币', 'qian', '余额', 'jin'), ('bricks', '跑步铺地', B('bricks'), '铺地', 'cheng'),
    ('map', '复制姿势', 'shu', '复制', 'chuansong'), ('filled_map', '粘贴姿势', 'shu', '粘贴', 'jin'), ('clock', '转身', 'huishou', '转身', 'zi'), ('red_carpet', '东西挪', 'you', '东西', 'cheng'), ('blue_carpet', '南北挪', 'paixu', '南北', 'cheng'), ('ladder', '上下挪', 'jianta', '上下', 'cheng'), ('oak_sign', '怎么换装备', 'wenhao', '换装备', 'hui'),
    ('red_dye', '前后抬', 'paixu', '前后', 'jinrong'), ('lime_dye', '左右转', 'huishou', '左右', 'jinrong'), ('blue_dye', '侧着歪', 'you', '侧歪', 'jinrong'),
    *[(it, k + s, p, k + s, r) for it, k, p in (('stick', '手臂', I('stick')), ('smooth_stone_slab', '底座', B('smooth_stone', 'smooth_stone_slab_side')), ('spyglass', '身体', I('spyglass')), ('egg', '小号', I('egg')), ('slime_ball', '浮空', I('slime_ball'))) for s, r in (('开', 'gongneng'), ('关', 'hui'))],
    *[(it, k + s, p, n, r) for it, k, p, n in (('player_head', '头', I('iron_helmet'), '头'), ('leather_chestplate', '身体', I('iron_chestplate'), '身体'), ('iron_sword', '右手', I('iron_sword'), '右手'), ('shield', '左手', I('stick'), '左手'), ('iron_leggings', '右腿', I('iron_leggings'), '右腿'), ('iron_boots', '左腿', I('iron_boots'), '左腿')) for s, r in (('', 'hui'), ('正调', 'jin'))],
    *[(it, k, p, n, 'hui') for it, k, p, n in (('armor_stand', '原来的样子', I('armor_stand'), '原样'), ('iron_chestplate', '立正', I('iron_chestplate'), '立正'), ('leather_boots', '走路', I('leather_boots', 'a06540'), '走路'), ('sugar', '奔跑', I('sugar'), '奔跑'), ('feather', '挥手', I('feather'), '挥手'), ('diamond_sword', '举剑', I('diamond_sword'), '举剑'), ('stone_sword', '持剑备战', I('stone_sword'), '备战'),
      ('bow', '拉弓', I('bow'), '拉弓'), ('golden_helmet', '敬礼', I('golden_helmet'), '敬礼'), ('compass', '指路', 'luopan', '指路'), ('bowl', '端盘子', I('bowl'), '端盘'), ('oak_stairs', '坐着', B('oak_planks'), '坐着'), ('jukebox', '跳舞', B('jukebox_top', 'jukebox_side'), '跳舞'), ('book', '低头沉思', 'shu', '沉思'))],
    # 公告栏
    ('writable_book', '我的告示牌', 'shu', '我的', 'jinrong'), ('book', '怎么用', 'wenhao', '怎么用', 'hui'), ('lime_dye', '只看营业中', 'fangda', '营业的', 'gongneng'), ('gray_dye', '只看营业中', 'fangda', '看全部', 'hui'), ('compass', '传送点', 'luopan', '传送点', 'chuansong'), ('barrier', '取消', 'guanbi', '取消', 'hong'), ('red_concrete', '取消', 'guanbi', '取消', 'hong'), ('lime_concrete', '确认租下', 'dagou', '租下', 'gongneng'),
    ('clock', '续租', I('clock_00'), '续租', 'jin'), ('oak_sign', '改字', I('oak_sign'), '改字', 'jinrong'), ('compass', '重设传送点', 'luopan', '设传送', 'chuansong'), ('lime_dye', '自动续租', 'dagou', '自动开', 'gongneng'), ('gray_dye', '自动续租', 'guanbi', '自动关', 'hui'), ('red_dye', '打烊中（点一下开张）', 'guanbi', '打烊中', 'hong'), ('lime_dye', '营业中（点一下打烊）', 'dagou', '营业中', 'gongneng'),
    ('ender_pearl', '传到我的店', I('ender_pearl'), '去店里', 'chuansong'), ('tnt', '退租', B('tnt_top', 'tnt_side'), '退租', 'hong'),
    # 排行榜（zMenu）
    ('gold_block', '金币排行', 'qian', '金币', 'jinrong'), ('diamond', '军衔排行', I('diamond'), '军衔', 'chuansong'), ('experience_bottle', '技能排行', 'jineng', '技能', 'gongneng'), ('white_banner', '公会排行', 'gonghui', '公会', 'zi')]


def suo(body='59648c', edge='7d88b0', hi='8b98cc'):
    im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 4, 21, 18), 4, outline=icons.LINE, width=5); d.rounded_rectangle((11, 5, 20, 18), 4, outline=h(edge), width=3)
    d.rectangle((6, 14, 25, 28), fill=icons.LINE); d.rectangle((7, 15, 24, 27), fill=h(body)); d.rectangle((7, 15, 24, 15), fill=h(hi)); d.rectangle((14, 18, 17, 24), fill=icons.LINE); return im


def tiles():
    out = [(it, k, tile(s, n, r)) for it, k, s, n, r in {x[:2]: x for x in _T}.values()]
    for f in range(1, 11):
        for it, r in (('bookshelf', 'hui'), ('gold_block', 'jin')): out.append((it, '%dF' % f, tile('jianta', '%dF' % f, r)))
    for it, r in (('bookshelf', 'zhandou'), ('gold_block', 'jin')): out.append((it, '首领', tile('lieren', '首领', r)))
    out += [('paper', '锁', suo()), ('lime_dye', '亮', pai('dagou', 'gongneng', (3, 6))), ('wither_rose', '侵蚀', pai(I('wither_rose'), 'jinrong')),
            ('gray_stained_glass_pane', '空位', pian('空位', None)), ('light_gray_stained_glass_pane', '空位', pian('不看', False)), ('lime_stained_glass_pane', '可租', pian('可租', True)), ('red_stained_glass_pane', '有主', pian('有主', False)), ('red_stained_glass_pane', '停业', pian('停业', False))]
    return out
