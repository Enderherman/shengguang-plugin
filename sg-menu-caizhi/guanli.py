"""签到、抽奖、地皮管理、领地管理、公会界面。
这些界面按钮很多、又是插件现拼的，标记直接用按钮名字：sg:gl:<名字第一段>（Look.java 的 auto）。
改了按钮名字或图标物品，要在这里跟着改再出包，不然那一格是原版物品样子（能点，只是不好看）。"""
from PIL import Image, ImageDraw
import icons, jiemian, menu
from jiemian import band, frame, line, pic, tile, wells
from menu import GD, GL, NAVY0, NAVY2, NAVY3, ROW, SX, SY, h, plate, text


def tag(im, d, r, name, row):
    """一行最左边那格的牌子。"""
    dark, mid, light, ink = ROW[row]; y = SY(r)
    d.polygon([(SX(0) + 1, y + 2), (SX(1) - 7, y + 2), (SX(1) - 1, y + 18), (SX(1) - 7, y + 33), (SX(0) + 1, y + 33)], fill=mid)
    d.line([(SX(0) + 1, y + 33), (SX(0) + 1, y + 2), (SX(1) - 7, y + 2), (SX(1) - 1, y + 18)], fill=light); text(im, (SX(0) + 4, y + 12), name, 12, ink, icons.LINE)


def lie():
    im, d = frame(5); band(d, 0, 'jin'); band(d, 1, 'gongneng'); band(d, 2, 'chuansong'); band(d, 3, 'hui')
    wells(d, 1, 3, 1, 8); tag(im, d, 1, '我的', 'gongneng'); tag(im, d, 2, '受邀', 'chuansong'); line(d, 4); return im


def kuai():
    im, d = frame(5); band(d, 0, 'jin')
    for r, n, c in ((1, '管理', 'chuansong'), (2, '设置', 'hui'), (3, '慎点', 'hong')): band(d, r, c); tag(im, d, r, n, c)
    wells(d, 0, 1, 4, 5); line(d, 4); return im


def kaiguan():
    im, d = frame(6); band(d, 0, 'jin')
    for r in (1, 3): plate(d, (SX(0), SY(r) + 1, SX(9) - 1, SY(r + 2) - 2), tuple(int(p * .5 + q * .5) for p, q in zip(NAVY0, NAVY2)), NAVY3, NAVY0, icons.LINE)
    line(d, 5); return im


def ge(rows, col='jin'):
    def f():
        im, d = frame(rows); band(d, 0, col); wells(d, 1, rows - 1, 1, 8); line(d, rows - 1); return im
    return f


def hebing():
    im, d = frame(5); band(d, 0, 'jin'); wells(d, 1, 4, 3, 6); line(d, 4)
    text(im, (SX(6) + 8, SY(2) + 8), '绿的能合并', 10, ROW['gongneng'][2]); text(im, (SX(6) + 8, SY(2) + 21), '点一下就合', 10, ROW['hui'][2]); return im


def queren(): im, d = frame(3); band(d, 1, 'hui'); wells(d, 0, 1, 4, 5); line(d, 2); return im


def keren(): im, d = frame(3); wells(d, 1, 2, 1, 8); line(d, 2); return im


def qiandao():
    im, d = frame(6); band(d, 0, 'jin'); text(im, (SX(0) + 12, SY(0) + 13), '每天来点一下，断了就从第一天重新算', 10, ROW['jin'][2])
    plate(d, (SX(1) - 4, SY(1) - 2, SX(7) + 3, SY(6) - 1), NAVY2, NAVY3, NAVY0, icons.LINE); wells(d, 1, 6, 1, 7); return im


def choujiang():
    im, d = frame(5); band(d, 0, 'jin'); wells(d, 0, 1, 4, 5); text(im, (SX(1) + 2, SY(0) + 13), '这一期的头奖', 10, ROW['jin'][2]); text(im, (SX(5) + 10, SY(0) + 13), '里面都有什么', 10, ROW['jin'][2])
    for c, n, row in ((2, '抽一次', 'jinrong'), (4, '抽奖券', 'gongneng'), (6, '抽十次', 'jinrong')):
        dark, mid, light, ink = ROW[row]
        plate(d, (SX(c) - 16, SY(1) + 8, SX(c + 1) + 15, SY(4) - 8), tuple(int(p * .45 + q * .55) for p, q in zip(NAVY0, dark)), mid, dark, icons.LINE)
        d.line((SX(c) - 14, SY(1) + 10, SX(c + 1) + 13, SY(1) + 10), fill=light); text(im, (SX(c) - 1, SY(3) + 7), n, 12, ink, icons.LINE)
    line(d, 4); return im


def jieguo():
    im, d = frame(4); plate(d, (SX(2) - 6, SY(1) - 6, SX(7) + 5, SY(3) + 5), NAVY2, GL, GD, icons.LINE); wells(d, 1, 3, 2, 7); text(im, (SX(2) - 2, SY(0) + 11), '已经放进背包了，一个个翻开看', 10, ROW['jin'][2]); return im


def qingdan(): im, d = frame(6); wells(d, 0, 5); line(d, 5); return im


def gonghui():
    im, d = frame(5); band(d, 0, 'jin'); band(d, 1, 'chuansong'); wells(d, 1, 2, 1, 8); band(d, 2, 'hui'); line(d, 4); return im


def gonghuicaidan():
    im, d = frame(5); band(d, 0, 'jin')
    for r, n, c in ((1, '日常', 'chuansong'), (2, '成员', 'gongneng'), (3, '更多', 'cheng')): band(d, r, c); tag(im, d, r, n, c)
    line(d, 4); return im


BACK = {'gonghui': gonghuicaidan, 'gl_lie': lie, 'gl_kuai': kuai, 'gl_kaiguan': kaiguan, 'gl_ren': ge(6), 'gl_xuan': ge(5), 'gl_hebing': hebing, 'gl_queren': queren, 'gl_keren': keren,
        'qiandao': qiandao, 'choujiang': choujiang, 'jieguo': jieguo, 'qingdan': qingdan, 'gh_xiao': gonghui}


def pai(spec, row, at=(1, 3)):
    """不写字的牌子：右下角留给物品数量。"""
    dark, mid, light, ink = ROW[row]; im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im); plate(d, (0, 0, 31, 31), mid, light, dark, icons.LINE); im.alpha_composite(pic(spec), at); return im


def pian(label, on):
    """开关下面那块：绿的开，红的关。"""
    dark, mid, light, ink = ROW['hui' if on is None else 'gongneng' if on else 'hong']; im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
    plate(d, (0, 1, 31, 18), mid, light, dark, icons.LINE); w = int(menu.face(10).getlength(label)); text(im, ((33 - w) // 2, 5), label, 10, ink, icons.LINE)
    d.polygon([(15, 21), (9, 27), (22, 27)], fill=ROW['hui'][1]); return im


B = lambda t, s=None, *c: ' '.join(('块', t, s or t) + c)
I = lambda t, *c: ' '.join(('物', t) + c)
# 图标物品 名字第一段 | 小图 | 牌子上的字 | 颜色
_T = [
    ('barrier', '关闭', 'guanbi', '关闭', 'hong'), ('arrow', '返回', 'fanhui', '返回', 'gongneng'), ('arrow', '上一页', 'zuo', '上一页', 'hui'), ('arrow', '下一页', 'you', '下一页', 'hui'), ('oak_door', '返回', 'fanhui', '返回', 'gongneng'),
    ('paper', '确认一下', 'wenhao', '看说明', 'hui'), ('lime_concrete', '确定', 'dagou', '确定', 'gongneng'), ('red_concrete', '算了', 'guanbi', '算了', 'hong'), ('oak_sign', '打名字', I('name_tag'), '打名字', 'jinrong'),
    ('light_gray_dye', '里面没有外人', 'dagou', '没人', 'gongneng'),
    # 地皮、领地第一页
    ('filled_map', '我的地皮', 'dituzi', '地皮', 'jin'), ('filled_map', '我的领地', 'dituzi', '领地', 'jin'), ('wooden_shovel', '领一块新地皮', I('wooden_shovel'), '领新的', 'jinrong'), ('golden_shovel', '领脚下这块', I('golden_shovel'), '领这块', 'jinrong'),
    ('wooden_hoe', '圈一块新领地', I('wooden_hoe'), '圈新的', 'jinrong'), ('light_gray_dye', '还没有人让你一起建', 'wenhao', '还没有', 'hui'), ('light_gray_dye', '还没有人信任你', 'wenhao', '还没有', 'hui'),
    ('compass', '脚下是谁的地皮', 'luopan', '脚下', 'chuansong'), ('compass', '脚下是谁的领地', 'luopan', '脚下', 'chuansong'), ('ender_eye', '随机参观', I('ender_eye'), '参观', 'zi'), ('nether_star', '给脚下的地皮打分', 'xing', '打分', 'jin'),
    ('gold_block', '建筑评选排行', 'paihang', '排行', 'jin'), ('bricks', '去建筑世界', B('bricks'), '去建筑', 'gongneng'), ('feather', '飞行开关', I('feather'), '飞行', 'chuansong'), ('book', '全部地皮指令', 'shu', '指令', 'hui'),
    ('gold_ingot', '多买一块领地', 'qian', '加名额', 'jin'), ('gold_block', '领地名额', 'qian', '名额', 'jin'), ('grass_block', '去领地世界', 'grass', '去圈地', 'gongneng'), ('barrier', '清空木锄选区', I('wooden_hoe'), '清选区', 'hong'),
    # 单块
    ('ender_pearl', '传送过去', I('ender_pearl'), '传送', 'chuansong'), ('red_bed', '把传送点设在脚下', 'fangzi', '设传送', 'chuansong'), ('player_head', '一起建的人', 'gonghui', '成员', 'jinrong'), ('player_head', '成员', 'gonghui', '成员', 'jinrong'),
    ('iron_bars', '黑名单', I('iron_bars'), '黑名单', 'hong'), ('oak_door', '外人能做什么', I('oak_door'), '外人', 'gongneng'), ('oak_sapling', '环境设置', I('oak_sapling'), '环境', 'gongneng'), ('leather_boots', '请外人离开', I('leather_boots', 'a06540'), '请走', 'zhandou'),
    ('leather_boots', '请人离开', I('leather_boots', 'a06540'), '请走', 'zhandou'), ('spyglass', '显示边界', 'bianjie', '边界', 'chuansong'), ('name_tag', '给地皮起名', I('name_tag'), '起名', 'jinrong'), ('name_tag', '改名', I('name_tag'), '改名', 'jinrong'),
    ('writable_book', '进门大字', 'gonggao', '大字', 'hui'), ('oak_sign', '进来时的提示', I('oak_sign'), '进提示', 'hui'), ('oak_hanging_sign', '离开时的提示', I('oak_hanging_sign'), '出提示', 'hui'), ('book', '地皮简介', 'shu', '简介', 'hui'),
    ('jukebox', '背景音乐', B('jukebox_top', 'jukebox_side'), '音乐', 'zi'), ('cherry_sapling', '改群系', I('cherry_sapling'), '群系', 'zi'), ('slime_ball', '合并地皮', I('slime_ball'), '合并', 'gongneng'), ('comparator', '全部权限', I('comparator'), '全部', 'hui'),
    ('bundle', '送给别人', I('bundle'), '送人', 'zhandou'), ('tnt', '清空地皮', B('tnt_top', 'tnt_side'), '清空', 'hong'), ('lava_bucket', '放弃地皮', I('lava_bucket'), '放弃', 'hong'), ('tnt', '删除领地', B('tnt_top', 'tnt_side'), '删除', 'hong'),
    # 人
    ('book', '黑名单', 'shu', '说明', 'hui'), ('book', '两种身份', 'shu', '说明', 'hui'), ('book', '成员能做什么', 'shu', '说明', 'hui'), ('red_dye', '拉黑一个人', I('iron_bars'), '拉黑', 'hong'), ('lime_dye', '加信任', 'gonghui', '加信任', 'gongneng'),
    ('yellow_dye', '加帮手', 'gonghui', '加帮手', 'jinrong'), ('lime_dye', '加成员', 'gonghui', '加成员', 'gongneng'), ('barrier', '不放音乐', 'guanbi', '不放', 'hong'), ('grass_block', '你站的这块', B('grass_block_top', 'grass_block_side', '7fb238'), '这块', 'jin'),
    ('iron_door', '一键：谢绝参观', I('iron_door'), '谢绝', 'hong'), ('oak_door', '一键：可以参观', I('oak_door'), '参观', 'jinrong'), ('emerald', '一键：开店模式', 'shangdian', '开店', 'gongneng'), ('clock', '时间', I('clock_00'), '时间', 'jinrong'), ('sunflower', '天气', I('sunflower_front'), '天气', 'chuansong'),
    # 签到
    ('clock', '我的签到', 'jindu', '我的', 'hui'), ('emerald', '点击签到', 'qiandao', '签到', 'jin'), ('lime_dye', '今天已签到', 'dagou', '已签', 'gongneng'),
    # 抽奖
    ('paper', '抽奖券', 'choujiang', '券', 'gongneng'), ('book', '全部奖品和概率', 'shu', '奖品', 'hui'), ('leather_boots', '我的外观', I('leather_chestplate', 'c060d0'), '外观', 'zi'), ('chest', '往期柜', 'xiangzi', '往期', 'jinrong'),
    ('writable_book', '我的抽奖记录', 'shiji', '记录', 'chuansong'), ('hopper', '领奖品', 'huishouxiang', '领奖', 'gongneng'), ('arrow', '回去接着抽', 'fanhui', '接着抽', 'gongneng'), ('gray_stained_glass_pane', '？？？', 'wenhao', '没翻开', 'zi'),
    # 公会
    ('beacon', '公会增益', 'xing', '增益', 'jin'), ('white_banner', '本会', 'gonghui', '本会', 'chuansong'), ('emerald', '公会排行', 'paihang', '排行', 'jin'), ('ender_pearl', '回公会地', 'fangzi', '回家', 'chuansong'), ('bell', '公会签到', 'qiandao', '签到', 'jin'),
    ('gold_ingot', '捐献金币', 'qian', '捐钱', 'jinrong'), ('paper', '公会聊天', 'gonggao', '聊天', 'hui'), ('filled_map', '公会地信息', 'dituzi', '地图', 'hui'), ('grass_block', '买地', B('grass_block_top', 'grass_block_side', '7fb238'), '买地', 'gongneng'), ('red_bed', '设置传送点', 'fangzi', '设传送', 'chuansong'),
    ('player_head', '邀请成员', 'gonghui', '拉人', 'gongneng'), ('lime_dye', '接受邀请', 'dagou', '接受', 'gongneng'), ('red_dye', '拒绝邀请', 'guanbi', '拒绝', 'hong'), ('beacon', '升级公会', 'xing', '升级', 'jin'), ('oak_sign', '修改公告', I('oak_sign'), '公告', 'hui'), ('iron_sword', '友伤开关', 'jingji', '友伤', 'zhandou'),
    ('bricks', '成员建造开关', B('bricks'), '建造', 'cheng'), ('writable_book', '创建公会', 'flag_', '创建', 'jin'), ('bookshelf', '公会列表', 'shu', '列表', 'hui'), ('golden_helmet', '调整职位', I('golden_helmet'), '职位', 'jinrong'), ('leather_boots', '踢出成员', I('leather_boots', 'a06540'), '踢人', 'zhandou'),
    ('name_tag', '公会改名', I('name_tag'), '改名', 'jinrong'), ('oak_door', '退出公会', I('oak_door'), '退出', 'hong'), ('book', '全部指令', 'shu', '指令', 'hui'), ('lodestone', '开放', 'luopan', '开放', 'chuansong'), ('spyglass', '去别的公会参观', I('spyglass'), '参观', 'zi'), ('arrow', '返回菜单', 'fanhui', '返回', 'gongneng'), ('clock', '本周公会目标', 'xuanshang', '周目标', 'chuansong'), ('clock', '本周目标', 'xuanshang', '周目标', 'jin'), ('cake', '公会宴', I('cake'), '公会宴', 'zi'), ('golden_sword', '公会对抗周', 'jingji', '对抗', 'zhandou')]
# 开关：外人能做什么（蓝）、环境（绿），地皮和领地共用
_G = [('leather_boots', '走进来', I('leather_boots', 'a06540'), '进来'), ('ender_pearl', '传送进来', I('ender_pearl'), '传送'), ('oak_door', '开门按按钮', I('oak_door'), '开门'), ('chest', '开箱子', 'xiangzi', '开箱'), ('bricks', '放置和破坏', B('bricks'), '拆建'),
      ('emerald', '和村民交易', I('emerald'), '交易'), ('wheat', '收庄稼', I('wheat'), '收菜'), ('wheat', '喂动物剪羊毛', I('wheat'), '喂动物'), ('porkchop', '打动物', I('porkchop'), '打动物'), ('iron_sword', '打怪物', 'jingji', '打怪'), ('shears', '剪羊毛', I('shears'), '剪羊毛'),
      ('lead', '用拴绳', I('lead'), '拴绳'), ('saddle', '骑乘', I('saddle'), '骑马'), ('hopper', '捡东西', I('hopper'), '捡东西'), ('minecart', '拆船和矿车', I('minecart'), '拆车船'), ('minecart', '坐船和矿车', I('minecart'), '坐车船'), ('lectern', '看讲台上的书', 'shu', '看书'), ('fishing_rod', '钓鱼', 'yu', '钓鱼')]
_E = [('zombie_head', '自然刷怪', I('rotten_flesh'), '刷怪'), ('cow_spawn_egg', '自然刷动物', I('cow_spawn_egg'), '刷动物'), ('spawner', '刷怪笼出怪', B('spawner'), '刷怪笼'), ('enderman_spawn_egg', '怪物搞破坏', I('enderman_spawn_egg'), '搞破坏'), ('creeper_head', '苦力怕炸方块', I('gunpowder'), '苦力怕'),
      ('phantom_membrane', '刷幻翼', I('phantom_membrane'), '幻翼'), ('farmland', '踩坏耕地', B('farmland_moist', 'dirt'), '踩耕地'), ('oak_leaves', '树叶掉落', B('oak_leaves', None, '6aa83a', '6aa83a'), '树叶'), ('ice', '水结冰', B('ice'), '结冰'), ('packed_ice', '冰融化', B('packed_ice'), '化冰'),
      ('bone_meal', '植物生长', I('bone_meal'), '生长'), ('vine', '草和藤蔓蔓延', I('vine', '6aa83a'), '蔓延'), ('flint_and_steel', '火会蔓延', I('flint_and_steel'), '着火'), ('oak_sign', '进出提示', I('oak_sign'), '提示'), ('wheat_seeds', '庄稼生长', I('wheat_seeds'), '庄稼'), ('iron_hoe', '村民种地', I('iron_hoe'), '村民种'),
      ('grass_block', '草方块蔓延', 'grass', '长草'), ('vine', '藤蔓蔓延', I('vine', '6aa83a'), '藤蔓'), ('farmland', '耕地变干', B('farmland', 'dirt'), '变干'), ('snowball', '积雪', I('snowball'), '积雪'), ('snow_block', '雪融化', B('snow'), '化雪'), ('oxidized_copper', '铜块生锈', B('oxidized_copper'), '生锈'),
      ('fire_coral', '珊瑚干枯', I('fire_coral'), '珊瑚'), ('redstone', '红石', I('redstone'), '红石'), ('oak_sign', '进门大字', I('oak_sign'), '大字'), ('bell', '有人来提醒我', 'gonggao', '提醒')]


def tiles():
    """[(物品, 名字第一段, 图)]"""
    out = [(it, k, tile(s, n, r)) for it, k, s, n, r in _T + [x + ('chuansong',) for x in _G] + [x + ('gongneng',) for x in _E]]
    for n, on in (('允许', 1), ('不允许', 0), ('开', 1), ('关', 0)): out.append((('lime' if on else 'red') + '_stained_glass_pane', n, pian(n, on)))
    for n, w in (('北边', '北'), ('南边', '南'), ('东边', '东'), ('西边', '西')):
        for c, r, i in (('lime', 'gongneng', 'dagou'), ('red', 'hong', 'guanbi'), ('light_gray', 'hui', 'dagou')): out.append((c + '_concrete', n, tile(i, n, r)))
    for it, s, r in (('lime_stained_glass_pane', 'dagou', 'gongneng'), ('chest', 'qiandao', 'jin'), ('diamond', 'xiangzi', 'zi'), ('paper', 'qian', 'hui')): out.append((it, '第', pai(s, r)))   # 签到的每一天，数字是物品数量
    for n in ('还没有外观', '这是第一期，柜子还是空的', '还没有抽过', '还没有公会'): out.append(('barrier', n, tile('wenhao', '还没有', 'hui')))
    out += [('gold_nugget', '抽', pai('choujiang', 'jinrong', (3, 6))), ('gold_block', '抽', pai('choujiang', 'jin'))]
    for n in '12345':
        for it, r in (('lime_dye', 'gongneng'), ('yellow_dye', 'jin'), ('gray_dye', 'hui')): out.append((it, n, tile('gonghui', n + '级', r)))
    return out
