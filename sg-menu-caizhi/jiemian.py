"""常用二级界面：尖塔电梯、系统商店、回收价目、回收箱、拍卖行、/dh，以及购买、兑换的确认页。
右上角一律不放字（JEI 之类模组的按钮在那里）；会变的标题（分类名、页码）由服务器写在左上角，用玩家自己的字体。"""
import functools, io, sys
from PIL import Image, ImageChops, ImageDraw
import icons, menu, renwu
from menu import ROW, SX, SY, UP, NAVY0, NAVY1, NAVY2, NAVY3, GD, GM, GL, GH, h, plate, text, face
JAR = None
ROW['zi'] = [h(x) for x in ('3b1a63', '6a35a8', 'b67bf2', 'f5e8ff')]


# ---- 小图 ----
@functools.cache
def tex(name):
    for d in ('item', 'block'):
        try: im = Image.open(io.BytesIO(JAR.read('assets/minecraft/textures/%s/%s.png' % (d, name)))).convert('RGBA')
        except KeyError: continue
        im = im.crop((0, 0, im.width, im.width)); return im.resize((16, 16), 0) if im.width != 16 else im
    raise KeyError(name)


def tint(im, c): return ImageChops.multiply(im, Image.new('RGBA', im.size, h(c)))


def cube(top, side, c=None, c2=None):
    """方块画成斜着看的样子，20×19。"""
    t, s = tex(top), tex(side); t = tint(t, c) if c else t; s = tint(s, c2) if c2 else s
    im = Image.new('RGBA', (20, 20))
    for y in range(20):
        for x in range(20):
            u, v = x - 9.5, y - 4.5
            a, b = (u / 10 + v / 5) / 2 + .5, (v / 5 - u / 10) / 2 + .5
            if 0 <= a < 1 and 0 <= b < 1: q, k = t.getpixel((int(a * 16), int(b * 16))), 1.0
            else:
                left = u < 0; f = x / 10 if left else (x - 10) / 10; yy = y - (4.5 + (x + .5) / 2 if left else 9.5 - (x - 9.5) / 2)
                if not (0 <= yy < 10): continue
                q, k = s.getpixel((min(15, int(f * 16)), int(yy / 10 * 16))), .8 if left else .6
            if q[3]: im.putpixel((x, y), tuple(int(z * k) for z in q[:3]) + (q[3],))
    return im


def outline(im, at):
    c = icons.C(); c.im.alpha_composite(im, at); return c.line()


def pic(spec):
    """'块 顶 侧 [顶染色] [侧染色]'、'物 名 [染色]'，或 icons.py 里的名字。"""
    p = spec.split()
    if p[0] == '块': return outline(cube(*p[1:]), (3, 0))
    if p[0] == '物': im = tex(p[1]); return outline(tint(im, p[2]) if len(p) > 2 else im, (5, 2))
    c = icons.C(); getattr(icons, spec)(c); return c.line()


def tile(spec, label, row, on=False):
    dark, mid, light, ink = ROW[row]
    im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
    plate(d, (0, 0, 31, 31), mid, light, dark, icons.LINE); d.rectangle((2, 20, 29, 29), fill=dark)
    for i in range(6): d.line((2, 2 + i, 29, 2 + i), fill=tuple(int(a + (b - a) * (6 - i) * .05) for a, b in zip(mid, light)))
    im.alpha_composite(pic(spec), (3, 1))
    if on:   # 正在看的这一类：白金边
        d.rectangle((0, 0, 31, 31), outline=icons.LINE); d.rectangle((1, 1, 30, 30), outline=GH); d.rectangle((2, 2, 29, 29), outline=GL); d.rectangle((3, 20, 28, 28), fill=GD)
        ink = h('ffffff')
    w = int(face(10).getlength(label)); text(im, ((33 - w) // 2, 20), label, 10, ink, icons.LINE)
    return im


def deng(name, row):
    """/dh 每行最左边的档位牌子。"""
    dark, mid, light, ink = ROW[row]; im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (26, 0), (31, 16), (26, 31), (0, 31)], fill=icons.LINE); d.polygon([(1, 1), (25, 1), (30, 16), (25, 30), (1, 30)], fill=mid)
    d.line([(1, 30), (1, 1), (25, 1), (30, 16)], fill=light); text(im, (2, 10), name, 12, ink, icons.LINE); return im


def shu(n):
    """加减数量：大加减号，右下角留给物品数量的数字；1 个的时候游戏不写数字，这里画上。"""
    dark, mid, light, ink = ROW['gongneng' if n > 0 else 'hong']; im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
    plate(d, (0, 0, 31, 31), mid, light, dark, icons.LINE)
    d.rectangle((5, 9, 17, 12), fill=ink)
    if n > 0: d.rectangle((9, 5, 13, 16), fill=ink)
    if abs(n) == 1: d.rectangle((25, 18, 26, 28), fill=ink); d.rectangle((23, 20, 24, 21), fill=ink); d.rectangle((22, 27, 29, 28), fill=ink)
    return im


# ---- 底图 ----
def frame(rows):
    """外框和标题栏。标题是会变的字，中间的太阳缩小挪到框上面，不压字。"""
    T = UP * 2; B = (18 + rows * 18 + UP) * 2 - 1; im = Image.new('RGBA', (352, B + 1)); d = ImageDraw.Draw(im)   # 只到框为止，下面玩家背包不动
    plate(d, (0, T, 351, B), NAVY1, GH, GM, icons.LINE)
    d.rectangle((2, T + 2, 349, B - 2), outline=GL); d.rectangle((3, T + 3, 348, B - 3), outline=GD); d.rectangle((4, T + 4, 347, B - 4), fill=NAVY1)
    for x, sx in ((4, 1), (347, -1)):
        for y, sy in ((T + 4, 1), (B - 4, -1)):
            for i in range(9): d.line((x, y + sy * i, x + sx * (8 - i), y + sy * i), fill=GL if i % 3 else GD)
    for i in range(26): d.line((12, T + 5 + i, 339, T + 5 + i), fill=tuple(int(a + (b - a) * (1 - i / 26) * .8) for a, b in zip(NAVY1, NAVY3)))
    for s in (-1, 1):
        for i, (n, y) in enumerate(((40, -8), (30, -4))):
            d.polygon([(176 + s * 8, T - 7 + y + 8), (176 + s * n, T - 7 + y), (176 + s * (n - 7), T - 7 + y + 6), (176 + s * 8, T - 7 + y + 13)], fill=(GH, GL)[i], outline=GD)
    menu.sun(d, 176, T - 7, 7)
    return im, d


def band(d, r, row, a=0, b=9):
    """一行按钮的底色条。"""
    dark, mid, light, ink = ROW[row]
    plate(d, (SX(a), SY(r) + 1, SX(b) - 1, SY(r) + 34), tuple(int(p * .55 + q * .45) for p, q in zip(NAVY0, dark)), mid, dark, icons.LINE)


def wells(d, r0, r1, c0=0, c1=9):
    """放东西的格子：比背景深一点的凹槽。底色别太黑，深色物品才看得清。"""
    for r in range(r0, r1):
        for c in range(c0, c1):
            x, y = SX(c), SY(r); d.rectangle((x + 1, y + 1, x + 34, y + 34), fill=h('3a4673')); d.line((x + 1, y + 34, x + 1, y + 1, x + 34, y + 1), fill=NAVY0)
            d.line((x + 2, y + 34, x + 34, y + 34, x + 34, y + 2), fill=h('5b6aa3'))


def line(d, r): d.line((SX(0), SY(r), SX(9) - 1, SY(r)), fill=GD)


def b_ta():
    im, d = frame(4)
    for r, (row, name) in enumerate((('zi', '顶层'), ('zhandou', '高层'), ('gongneng', '低层'))):
        dark, mid, light, ink = ROW[row]; y = SY(r); band(d, r, row)
        d.polygon([(SX(0) + 1, y + 2), (SX(1) - 7, y + 2), (SX(1) - 1, y + 18), (SX(1) - 7, y + 33), (SX(0) + 1, y + 33)], fill=mid)
        d.line([(SX(0) + 1, y + 33), (SX(0) + 1, y + 2), (SX(1) - 7, y + 2), (SX(1) - 1, y + 18)], fill=light); text(im, (SX(0) + 4, y + 12), name, 12, ink, icons.LINE)
    for r, c, s in ((0, 4, '霜寂'), (0, 6, '星陨'), (1, 2, '暗影'), (1, 4, '深渊'), (1, 6, '虚空'), (1, 8, '王座'), (2, 2, '墓园'), (2, 4, '枯骨'), (2, 6, '毒蛛'), (2, 8, '熔火')):
        text(im, (SX(c) + 5, SY(r) + 12), s, 12, ROW[('zi', 'zhandou', 'gongneng')[r]][3], icons.LINE)
    line(d, 3); text(im, (SX(1) + 5, SY(3) + 13), '换装备', 10, ROW['hui'][2]); text(im, (SX(5) + 4, SY(3) + 13), '三小时一次', 10, ROW['hui'][2])
    return im


def b_shangdian(row='jinrong', sub=True):
    im, d = frame(6); band(d, 0, row)
    if sub: band(d, 1, 'hui')
    wells(d, 2, 5); line(d, 5)
    return im


def b_jiamu():
    im = b_shangdian('gongneng', False); d = ImageDraw.Draw(im); y = SY(1)
    plate(d, (SX(0), y + 5, SX(9) - 1, y + 30), NAVY0, NAVY3, NAVY2, icons.LINE); text(im, (SX(0) + 12, y + 13), '点一种东西，再输入要卖多少个', 10, ROW['gongneng'][2])
    return im


def b_huishou(): im, d = frame(6); wells(d, 0, 6); return im


def b_paimai(): im, d = frame(6); band(d, 0, 'jinrong'); wells(d, 1, 5); line(d, 5); return im


def b_duihuan():
    im, d = frame(6); band(d, 0, 'hui'); wells(d, 1, 5); line(d, 5); return im


def b_goumai():
    im, d = frame(3); wells(d, 0, 1, 4, 5); band(d, 1, 'hui'); text(im, (SX(5) + 8, SY(0) + 13), '左减右加，选好数量', 10, ROW['hui'][2]); return im


def b_queren():
    im, d = frame(3); wells(d, 1, 2, 4, 5); return im


BACK = {'ta': b_ta, 'shangdian': b_shangdian, 'jiamu': b_jiamu, 'huishou': b_huishou, 'paimai': b_paimai, 'duihuan': b_duihuan, 'goumai': b_goumai, 'queren': b_queren}

# 拍卖行内页。列表、记录、上架和潜影盒与首页共用 36 格商品区。
def pm_categories():
    im, d = frame(6)
    band(d, 0, 'jinrong')
    band(d, 2, 'hui', 1, 8)
    line(d, 5)
    text(im, (SX(1) + 3, SY(1) + 15), '选择分类查看在售物品', 12, GH, NAVY0)
    return im


def pm_goods(hint):
    im = b_paimai()
    text(im, (SX(0) + 10, SY(0) + 12), hint, 12, GH, icons.LINE)
    return im


def pm_panel(im, d, c, r, rows, label, icon, color):
    """一块跨三列的按钮。底图连着画满格间的缝，原按钮各格用透明玻璃标记。"""
    x, y = SX(c) + 2, SY(r) + 2
    dark, mid, light, ink = ROW[color]
    height = rows * 36 - 4
    plate(d, (x, y, x + 103, y + height - 1), mid, light, dark, icons.LINE)
    if rows == 3:
        d.rectangle((x + 4, y + 4, x + 99, y + 99), outline=light)
        im.alpha_composite(pic(icon).resize((52, 40), Image.Resampling.NEAREST), (x + 26, y + 12))
        d.rectangle((x + 6, y + 59, x + 97, y + 90), fill=dark)
        text(im, (x + 52 - len(label) * 10, y + 64), label, 10, ink, icons.LINE, 2)
    else:
        left = x + (104 - 30 - len(label) * 10) // 2
        im.alpha_composite(pic(icon), (left, y + 6))
        text(im, (left + 30, y + 11), label, 10, ink, icons.LINE)


def pm_confirm(bulk, buy):
    # 同一个多格按钮只注册一次，保留 zAuctionHouse 关窗和返回时的交易状态处理。
    if bulk:
        im = pm_goods('请核对本次购买的物品' if buy else '请核对本次下架的物品')
        d = ImageDraw.Draw(im)
        left, right, row, rows = 1, 5, 5, 1
    else:
        im, d = frame(3)
        wells(d, 1, 2, 4, 5)
        left, right, row, rows = 0, 6, 0, 3
    pm_panel(im, d, left, row, rows, '确认购买' if buy else '确认下架',
             'dagou', 'jin' if buy else 'jinrong')
    pm_panel(im, d, right, row, rows, '返回', 'fanhui', 'gongneng')
    return im


PM_BACK = {
    'pm_leibie': pm_categories,
    'pm_liebiao': lambda: pm_goods('鼠标移到物品上查看操作'),
    'pm_jilu': lambda: pm_goods('点击下方排序切换记录顺序'),
    'pm_shou': lambda: pm_goods('点击背包选物品，再调价上架'),
    'pm_mai': lambda: pm_confirm(False, True),
    'pm_xia': lambda: pm_confirm(False, False),
    'pm_duomai': lambda: pm_confirm(True, True),
    'pm_duoxia': lambda: pm_confirm(True, False),
}
BACK.update(PM_BACK)


# ---- 按钮：标记 -> (小图, 字, 颜色, 会出现在哪些物品上) ----
G = '7fb238'
FLOOR = (('1', 'rotten_flesh'), ('2', 'bone'), ('3', 'spider_eye'), ('4', 'blaze_powder'), ('5', 'pale_oak_sapling'), ('6', 'echo_shard'), ('7', 'ender_eye'), ('8', 'golden_helmet'), ('9', 'blue_ice'), ('10', 'amethyst_shard'))
ONE = {'ta_f' + n: ('块 blue_ice blue_ice' if n == '9' else '物 ' + t, n + 'F', 'gongneng' if int(n) < 5 else 'zhandou' if int(n) < 9 else 'zi', t) for n, t in FLOOR}
ONE.update({
    'ta_boss': ('lieren', 'BOSS', 'hong', 'netherite_sword'), 'ta_duihuan': ('shenqi', '兑换', 'jin', 'netherite_chestplate'),
    'fanhui': ('fanhui', '返回', 'gongneng', 'arrow clock barrier'), 'guanbi': ('guanbi', '关闭', 'hong', 'barrier'),
    'shang': ('zuo', '上一页', 'hui', 'arrow player_head'), 'xia': ('you', '下一页', 'hui', 'arrow player_head'),
    'sousuo': ('fangda', '搜索', 'hui', 'compass spyglass'), 'jiamu': ('huishou', '回收价', 'gongneng', 'hopper'), 'yue': ('qian', '余额', 'jin', 'sunflower gold_ingot'),
    'xiangzi': ('huishouxiang', '回收箱', 'gongneng', 'chest hopper'), 'shangdian': ('shangdian', '商店', 'jinrong', 'emerald'),
    'pm_all': ('xiangzi', '全部', 'jin', 'chest'),
    'pm_wuqi': ('物 diamond_sword', '武器', 'zhandou', 'diamond_sword'),
    'pm_hujia': ('物 diamond_chestplate', '盔甲', 'chuansong', 'diamond_chestplate'),
    'pm_gongju': ('物 diamond_pickaxe', '工具', 'gongneng', 'diamond_pickaxe'),
    'pm_shiyao': ('物 golden_apple', '食药', 'cheng', 'golden_apple'),
    'pm_cailiao': ('物 diamond', '材料', 'chuansong', 'diamond'),
    'pm_shu': ('物 enchanted_book', '附魔书', 'zi', 'enchanted_book'),
    'pm_qita': ('物 bundle', '其他', 'hui', 'chest'),
    'pm_quanxia': ('huishouxiang', '全下架', 'hong', 'chest'),
    'pm_quhui': ('huishouxiang', '全取回', 'jin', 'chest'),
    'pm_quxiao': ('guanbi', '取消', 'hong', 'red_stained_glass_pane'),
    'pm_jian': ('zuo', '降价', 'jinrong', 'player_head'),
    'pm_huobi': ('qian', '货币', 'jin', 'player_head'),
    'pm_jia': ('you', '加价', 'jinrong', 'player_head'),
    'pm_shangjia': ('dagou', '上架', 'gongneng', 'lime_stained_glass_pane'),
    'pm_he': ('xiangzi', '潜影盒', 'zi', 'shulker_box'),
    'pm_kan': ('fangda', '查盒内', 'zi', 'shulker_box'),
    'pm_qian': ('zuo', '上一盒', 'hui', 'arrow'),
    'pm_hou': ('you', '下一盒', 'hui', 'arrow'),
    'pm_kong': ('xiangzi', '暂无', 'hui', 'barrier'),
    'pm_zai': ('guoqi', '加载中', 'hui', 'barrier'),
    'pm_wu': ('shu', '无记录', 'hui', 'barrier'),
    'pm_xuan': ('xiangzi', '待选择', 'hui', 'barrier'),
    'pm_konghe': ('xiangzi', '空盒', 'hui', 'barrier'),
    'pm_fenlei': ('物 chest_minecart', '分类', 'jinrong', 'chest'), 'pm_guoqi': ('guoqi', '过期', 'hui', 'player_head'), 'pm_yigou': ('xiangzi', '已购', 'gongneng', 'player_head'),
    'pm_zaishou': ('paimai', '在售', 'jin', 'player_head'), 'pm_qiugou': ('xuqiu', '求购', 'gongneng', 'emerald'), 'pm_shuoming': ('wenhao', '说明', 'hui', 'bell clock'), 'pm_paixu': ('paixu', '排序', 'hui', 'hopper'),
    'dh_fenjie': ('物 iron_nugget', '分解', 'zhandou', 'grindstone'), 'dh_zhaohui': ('luopan', '找回', 'chuansong', 'recovery_compass'), 'dh_shuoming': ('wenhao', '说明', 'hui', 'book'),
    'dh_baoshi': ('物 amethyst_shard', '宝石', 'zi', 'amethyst_cluster'),
    'queding': ('dagou', '确定', 'gongneng', 'lime_concrete'), 'quxiao': ('guanbi', '返回', 'hong', 'red_concrete'), 'shuliang': ('物 name_tag', '数量', 'jin', 'name_tag')})
# 会有「正在看」状态的页签
TAB = {'dh_wuqi': ('jingji', '武器', 'zhandou', 'netherite_sword'), 'dh_hujia': ('物 diamond_chestplate', '护甲', 'chuansong', 'netherite_chestplate'),
       'dh_daoju': ('物 bundle', '道具', 'jinrong', 'bundle'), 'dh_jineng': ('jineng', '技能', 'gongneng', 'experience_bottle')}
SD = {'farm': ('物 wheat_seeds', '种子', 'gongneng', 'wheat_seeds', {'crop': ('物 wheat', '作物', 'wheat'), 'sapling': ('物 oak_sapling', '树苗', 'oak_sapling'), 'flower': ('物 poppy', '花菇', 'poppy'), 'nether': ('物 nether_wart', '异界', 'nether_wart')}),
      'blocks': ('块 grass_block_top grass_block_side ' + G, '方块', 'jinrong', 'grass_block', {'soil': ('块 grass_block_top grass_block_side ' + G, '泥沙', 'grass_block'), 'ice': ('块 packed_ice packed_ice', '冰雪', 'packed_ice'), 'nether': ('块 soul_soil soul_soil', '异界', 'soul_soil'), 'leaves': ('块 oak_leaves oak_leaves 6aa83a 6aa83a', '树叶', 'oak_leaves'), 'plant': ('物 pink_petals', '花草', 'pink_petals'), 'coral': ('块 fire_coral_block fire_coral_block', '珊瑚', 'fire_coral_block')}),
      'build': ('块 stone_bricks stone_bricks', '石材', 'cheng', 'stone_bricks', {'stone': ('块 stone_bricks stone_bricks', '石砖', 'stone_bricks'), 'deep': ('块 deepslate_bricks deepslate_bricks', '深层', 'deepslate_bricks'), 'sand': ('块 bricks bricks', '砂砖', 'bricks'), 'nether': ('块 polished_blackstone_bricks polished_blackstone_bricks', '异界', 'polished_blackstone_bricks'), 'sea': ('块 prismarine_bricks prismarine_bricks', '海晶', 'prismarine_bricks'), 'light': ('块 ochre_froglight_top ochre_froglight_side', '照明', 'ochre_froglight'), 'metal': ('块 cut_copper cut_copper', '金属', 'cut_copper')}),
      'wood': ('块 oak_planks oak_planks', '木材', 'gongneng', 'oak_planks', {'planks': ('块 oak_planks oak_planks', '木板', 'oak_planks'), 'stripped': ('块 stripped_oak_log_top stripped_oak_log', '原木', 'stripped_oak_log'), 'furniture': ('块 oak_planks bookshelf', '家具', 'bookshelf')}),
      'color': ('块 magenta_glazed_terracotta magenta_glazed_terracotta', '彩色', 'zi', 'magenta_glazed_terracotta', {'wool': ('块 white_wool white_wool', '羊毛', 'white_wool'), 'terracotta': ('块 orange_terracotta orange_terracotta', '陶瓦', 'orange_terracotta'), 'glazed': ('块 light_blue_glazed_terracotta light_blue_glazed_terracotta', '釉陶瓦', 'light_blue_glazed_terracotta'), 'concrete': ('块 lime_concrete lime_concrete', '混凝土', 'lime_concrete'), 'powder': ('块 pink_concrete_powder pink_concrete_powder', '粉末', 'pink_concrete_powder'), 'glass': ('块 cyan_stained_glass cyan_stained_glass', '玻璃', 'cyan_stained_glass'), 'dye': ('物 red_dye', '染料', 'red_dye')}),
      'material': ('物 leather', '材料', 'chuansong', 'leather', {'animal': ('物 leather', '动物', 'leather'), 'mob': ('物 gunpowder', '怪物', 'gunpowder'), 'misc': ('物 book', '杂项', 'book')}),
      'mobs': ('物 cow_spawn_egg', '生物', 'zhandou', 'cow_spawn_egg', {'egg': ('物 cow_spawn_egg', '友好', 'cow_spawn_egg'), 'shengdian': ('物 villager_spawn_egg', '生电', 'villager_spawn_egg')}),
      'tools': ('物 lava_bucket', '功能', 'chuansong', 'lava_bucket', {'tool': ('物 lava_bucket', '物品', 'lava_bucket'), 'perk': ('物 golden_pickaxe', '增益', 'golden_pickaxe')}),
      'redstone': ('物 redstone', '红石', 'hong', 'redstone', {'wire': ('物 repeater', '线路', 'repeater'), 'machine': ('块 piston_top piston_side', '机械', 'piston'), 'rail': ('物 powered_rail', '铁轨', 'powered_rail')})}
HS = {'farm': ('物 wheat', '作物', 'gongneng', 'wheat'), 'animal': ('物 beef', '动物', 'cheng', 'beef'), 'food': ('物 cooked_beef', '熟食', 'jinrong', 'cooked_beef'), 'mineral': ('物 iron_ingot', '矿物', 'chuansong', 'iron_ingot'),
      'stone': ('块 cobblestone cobblestone', '石材', 'hui', 'cobblestone'), 'mob': ('物 rotten_flesh', '掉落', 'zhandou', 'rotten_flesh'), 'loot': ('物 echo_shard', '战利品', 'hong', 'echo_shard')}
for k, (p, n, r, it, subs) in SD.items():
    TAB['sd_' + k] = (p, n, r, it)
    for s, (p2, n2, it2) in subs.items(): TAB['sd_%s_%s' % (k, s)] = (p2, n2, 'hui', it2)
for k, v in HS.items(): TAB['hs_' + k] = v
TIER = {'1': ('猎魔', 'gongneng', 'lime'), '2': ('暗影', 'zi', 'purple'), '3': ('王者', 'chuansong', 'blue'), '6': ('圣光', 'jin', 'yellow')}


def tiles():
    """{标记: (图, 正在看时的图或 None, [物品])}"""
    out = {k: (tile(p, n, r), None, it.split()) for k, (p, n, r, it) in ONE.items()}
    out.update({k: (tile(p, n, r), tile(p, n, r, True), it.split()) for k, (p, n, r, it) in TAB.items()})
    out.update({'dh_d' + k: (deng(n, r), None, [c + '_stained_glass_pane']) for k, (n, r, c) in TIER.items()})
    for n in (1, 8, 64):
        for s in (-1, 1): out['shu_%s%d' % ('jia' if s > 0 else 'jian', n)] = (shu(n * s), None, [('lime' if s > 0 else 'red') + '_stained_glass_pane'])
    return out


if __name__ == '__main__':
    import zipfile
    JAR = zipfile.ZipFile(sys.argv[1]); T = tiles(); L = {}
    L['ta'] = dict(zip((19, 21, 23, 25, 10, 12, 14, 16, 3, 5), ['ta_f%d' % i for i in range(1, 11)])) | {31: 'ta_boss', 29: 'ta_duihuan', 27: 'fanhui', 35: 'guanbi'}
    L['shangdian'] = {i: 'sd_' + k for i, k in enumerate(SD)} | {10 + i: 'sd_color_' + k for i, k in enumerate(SD['color'][4])} | {46: 'sousuo', 47: 'jiamu', 49: 'yue', 51: 'xiangzi', 52: 'fanhui', 53: 'xia'}
    L['jiamu'] = {1 + i: 'hs_' + k for i, k in enumerate(HS)} | {45: 'shang', 47: 'xiangzi', 49: 'yue', 51: 'shangdian', 53: 'xia'}
    L['paimai'] = {4: 'pm_fenlei', 45: 'pm_guoqi', 46: 'pm_yigou', 47: 'sousuo', 48: 'shang', 49: 'pm_shuoming', 50: 'xia', 51: 'pm_qiugou', 52: 'pm_paixu', 53: 'pm_zaishou'}
    L['duihuan'] = {1: 'dh_wuqi', 3: 'dh_hujia', 5: 'dh_daoju', 7: 'dh_jineng', 9: 'dh_d1', 18: 'dh_d2', 27: 'dh_d3', 36: 'dh_d6', 45: 'dh_fenjie', 47: 'dh_baoshi', 49: 'dh_shuoming', 52: 'dh_zhaohui', 53: 'guanbi'}
    L['goumai'] = {10: 'shu_jian64', 11: 'shu_jian8', 12: 'shu_jian1', 13: 'shuliang', 14: 'shu_jia1', 15: 'shu_jia8', 16: 'shu_jia64', 21: 'queding', 23: 'quxiao'}
    L['queren'] = {11: 'queding', 15: 'quxiao'}; L['huishou'] = {}
    sheet = Image.new('RGBA', (4 * 360, 2 * 280), h('6d8a5c'))
    for i, k in enumerate(L):
        im = BACK[k]()
        for s, t in L[k].items(): im.alpha_composite(T[t][1 if t in ('sd_color', 'sd_color_wool', 'hs_farm', 'dh_wuqi') else 0], (SX(s % 9) + 2, SY(s // 9) + 2))
        sheet.alpha_composite(im, (i % 4 * 360, i // 4 * 280))
    sheet.resize((sheet.width * 2, sheet.height * 2), 0).save('/tmp/w/mock2.png')
