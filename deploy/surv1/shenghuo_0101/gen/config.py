"""生成 SG-Shenghuo 的 config.yml。用法：config.py <线上 heads.yml> <输出>。数值都在这里改。"""
import re, sys
H = {}
for l in open(sys.argv[1], encoding="utf-8"):
    m = re.search(r'"([^"|]+)\|([0-9a-f]+)"', l)
    if m: H.setdefault(m[1], m[2])
head = lambda n, show=None: f"'head {H[n]} {show or n}'"
q = lambda s: "'" + s.replace("'", "''") + "'"
ls = lambda a: "[" + ", ".join(q(x) for x in a) + "]"
o = []
w = o.append
w("""# SG-Shenghuo 桃源生活：远航商队、茶馆牌桌、桃源来客、小伙伴。改完用 /sgshenghuo reload 生效。
# 玩家的进度在 data.yml，不要手改。东西的价钱读 SG-Shop 的 recycle.yml，回收价改了这里跟着变。

world: zhucheng
modules: {fleet: true, teahouse: true, guests: true, pets: true}   # 关掉一样不影响别的

# ---------- 同一类东西 ----------
# 商队的货、客人要的东西、升级材料都按类算，同类的都收。good: 开头是优质作物，dish:* 是随便什么桃源的菜
groups:""")
LOGS = [a + b for a in ("", "STRIPPED_") for b in ("OAK_LOG", "SPRUCE_LOG", "BIRCH_LOG", "JUNGLE_LOG", "ACACIA_LOG", "DARK_OAK_LOG", "MANGROVE_LOG", "CHERRY_LOG", "PALE_OAK_LOG", "POPLAR_LOG", "CRIMSON_STEM", "WARPED_STEM")]
WOOL = [c + "_WOOL" for c in "WHITE ORANGE MAGENTA LIGHT_BLUE YELLOW LIME PINK GRAY LIGHT_GRAY CYAN PURPLE BLUE BROWN GREEN RED BLACK".split()]
GOOD = ["good:" + x for x in ("WHEAT", "CARROT", "POTATO", "BEETROOT", "COCOA_BEANS", "NETHER_WART")]
FLOWER = "PINK_PETALS WILDFLOWERS DANDELION POPPY BLUE_ORCHID ALLIUM AZURE_BLUET RED_TULIP ORANGE_TULIP WHITE_TULIP PINK_TULIP OXEYE_DAISY CORNFLOWER LILY_OF_THE_VALLEY TORCHFLOWER CLOSED_EYEBLOSSOM OPEN_EYEBLOSSOM SUNFLOWER LILAC ROSE_BUSH PEONY".split()
G = {
 "crop": ("庄稼", "WHEAT", ["小麦、胡萝卜、马铃薯、甜菜根", "干草块也收"], "WHEAT HAY_BLOCK CARROT POTATO BEETROOT".split()),
 "garden": ("瓜果", "PUMPKIN", ["南瓜、西瓜、甘蔗、可可豆、仙人掌", "浆果、蘑菇、苹果、地狱疣"], "PUMPKIN CARVED_PUMPKIN MELON SUGAR_CANE COCOA_BEANS CACTUS SWEET_BERRIES GLOW_BERRIES RED_MUSHROOM BROWN_MUSHROOM APPLE NETHER_WART".split()),
 "good": ("优质作物", "GOLDEN_CARROT", ["亲手收成熟庄稼有机会掉"], GOOD),
 "honey": ("蜂蜜和蜜脾", "HONEY_BOTTLE", ["蜂蜜瓶、蜂蜜块、蜜脾、蜜脾块"], "HONEY_BOTTLE HONEY_BLOCK HONEYCOMB HONEYCOMB_BLOCK".split()),
 "log": ("原木", "OAK_LOG", ["哪种树的都收，去皮的、菌柄也收"], LOGS),
 "fish": ("鲜鱼", "COD", ["鳕鱼、鲑鱼、热带鱼、河豚，生熟都收", "图鉴里的那些稀有鱼不收"], "COD SALMON TROPICAL_FISH PUFFERFISH COOKED_COD COOKED_SALMON".split()),
 "meat": ("肉", "BEEF", ["牛、猪、羊、兔、鸡，生熟都收"], "BEEF PORKCHOP MUTTON RABBIT CHICKEN COOKED_BEEF COOKED_PORKCHOP COOKED_MUTTON COOKED_RABBIT COOKED_CHICKEN".split()),
 "food": ("熟食", "BREAD", ["烤肉、烤鱼、面包、烤马铃薯、曲奇", "南瓜派、蛋糕、各种汤"], "COOKED_BEEF COOKED_PORKCHOP COOKED_MUTTON COOKED_RABBIT COOKED_CHICKEN COOKED_COD COOKED_SALMON BREAD BAKED_POTATO COOKIE PUMPKIN_PIE CAKE BEETROOT_SOUP RABBIT_STEW MUSHROOM_STEW".split()),
 "wool": ("羊毛和皮革", "WHITE_WOOL", ["羊毛什么颜色都收", "皮革、兔子皮也收"], WOOL + ["LEATHER", "RABBIT_HIDE"]),
 "metal": ("金属", "IRON_INGOT", ["铁、铜、金，锭和块都收"], "IRON_INGOT IRON_BLOCK COPPER_INGOT COPPER_BLOCK GOLD_INGOT GOLD_BLOCK".split()),
 "gem": ("矿产", "REDSTONE", ["煤炭、木炭、红石、青金石、石英", "紫水晶、荧石、绿宝石、钻石，成块的也收"], "COAL COAL_BLOCK CHARCOAL REDSTONE REDSTONE_BLOCK LAPIS_LAZULI LAPIS_BLOCK QUARTZ QUARTZ_BLOCK AMETHYST_SHARD AMETHYST_BLOCK GLOWSTONE_DUST GLOWSTONE EMERALD EMERALD_BLOCK DIAMOND DIAMOND_BLOCK".split()),
 "stone": ("石料", "STONE", ["圆石、石头、石砖、深板岩、花岗岩", "闪长岩、安山岩、凝灰岩、砂岩、黏土块"], "COBBLESTONE STONE STONE_BRICKS SMOOTH_STONE MOSSY_COBBLESTONE MOSSY_STONE_BRICKS COBBLED_DEEPSLATE DEEPSLATE POLISHED_DEEPSLATE DEEPSLATE_BRICKS DEEPSLATE_TILES GRANITE DIORITE ANDESITE POLISHED_GRANITE POLISHED_DIORITE POLISHED_ANDESITE TUFF POLISHED_TUFF TUFF_BRICKS CALCITE BLACKSTONE POLISHED_BLACKSTONE BASALT SANDSTONE RED_SANDSTONE SMOOTH_SANDSTONE CUT_SANDSTONE CLAY".split()),
 "sea": ("海货", "PRISMARINE_SHARD", ["海带、墨囊、海晶碎片和砂粒", "海泡菜、鹦鹉螺壳、海龟鳞甲"], "KELP DRIED_KELP DRIED_KELP_BLOCK INK_SAC GLOW_INK_SAC PRISMARINE_SHARD PRISMARINE_CRYSTALS SEA_PICKLE NAUTILUS_SHELL TURTLE_SCUTE".split()),
 "mob": ("怪物材料", "GUNPOWDER", ["骨头、线、蜘蛛眼、火药、腐肉", "史莱姆球、烈焰棒、岩浆膏、幻翼膜"], "BONE BONE_BLOCK STRING SPIDER_EYE GUNPOWDER ROTTEN_FLESH SLIME_BALL SLIME_BLOCK BLAZE_ROD MAGMA_CREAM PHANTOM_MEMBRANE".split()),
 "flower": ("花", "PEONY", ["小花、大花、粉红色花簇、野花丛都收"], FLOWER),
 "coal": ("煤炭或木炭", "COAL", [], ["COAL", "CHARCOAL"]),
 "iron": ("铁锭", "IRON_INGOT", [], ["IRON_INGOT"]),
 "copper": ("铜锭", "COPPER_INGOT", [], ["COPPER_INGOT"]),
 "string": ("线", "STRING", [], ["STRING"]),
 "woolonly": ("羊毛", "WHITE_WOOL", ["什么颜色都收"], WOOL),
 "dish": ("桃源的菜", "RABBIT_STEW", ["在食肆做的菜，哪道都行"], ["dish:*"]),
 "crew": ("船员口粮", "BREAD", ["面包、熟肉、熟鱼、烤马铃薯，哪种都行"], "BREAD COOKED_BEEF COOKED_PORKCHOP COOKED_MUTTON COOKED_RABBIT COOKED_CHICKEN COOKED_COD COOKED_SALMON BAKED_POTATO".split()),
}
for k, (n, i, t, it) in G.items(): w(f"  {k}: {{name: {n}, icon: {i}, text: {ls(t)}, items: {ls(it)}}}")
w("""
# recycle.yml 里没有的东西，在这里补价钱（只用来算货值和茶钱）
prices: {}

# ---------- 远航商队 ----------
fleet:
  need: matou                   # SG-Taoyuan 里这座楼盖好、自己交够材料才能用；空着就不限制
  not-built: '&3[商队] &7渔港码头还没盖好，盖好了商船才能下水。输入 &a/gongjian &7看看还缺什么。'
  not-enough: '&3[商队] &c你还没给渔港码头交够材料。&f输入 &a/gongjian &f点渔港码头补交，交够就能用。'
  least: 0.3                    # 至少装到三成才能出海
  bonus: 0.05                   # 带回来的比货值多这么多，船每升一级再多 0.02
  # 从 1 级升 2 级、2 级升 3 级……
  upgrades:
    - {money: 5000, items: ['log 128', 'iron 64']}
    - {money: 15000, items: ['log 256', 'woolonly 64', 'iron 128']}
    - {money: 40000, items: ['log 512', 'copper 256', 'string 128']}
    - {money: 100000, items: ['log 1024', 'iron 512', 'woolonly 256']}
  # minutes 来回多久；hold 各级能装的货值；loot 写「材质 定价 一次最多几个」，定价低于回收价的会自动不给；
  # relics 写「编号|名字|图标|故事」，正好 8 件，编号上线后不能改
  routes:""")
R = [
 ("jinhai", "&b近海", "COD", 120, 1, [150, 200, 260, 330, 400], "crop garden fish meat log stone wool metal".split(), None,
  ["沿着海岸跑一圈，", "带回海货和常见的花草。"],
  "KELP 0.8 32;SEA_PICKLE 1 16;INK_SAC 1 16;GLOW_INK_SAC 2 12;CLAY 1 32;LILY_PAD 1 16;PRISMARINE_SHARD 2 16;PRISMARINE_CRYSTALS 2 16;TUBE_CORAL 2.5 6;BRAIN_CORAL 2.5 6;BUBBLE_CORAL 2.5 6;FIRE_CORAL 2.5 6;HORN_CORAL 2.5 6;PINK_PETALS 1.5 16;LANTERN 2 8;NAUTILUS_SHELL 27 1;SUGAR_CANE 1 24", 0.35, 4, [],
  "近海舵手", [
   ("beike", "会响的贝壳", "NAUTILUS_SHELL", "贴在耳边，能听见涨潮的声音"), ("piaoliuping", "漂流瓶", "GLASS_BOTTLE", "里面的信只写了四个字：你也好啊"),
   ("yuwang", "百结渔网", "COBWEB", "老渔夫补了三十年，没有一处破洞"), ("tonglun", "铜舵轮", "COMPASS", "从沉船里捞上来的，擦一擦还很亮"),
   ("haizhu", "一颗小海珠", "SNOWBALL", "不值钱，但是圆得很认真"), ("zhangzu", "干海星", "HORN_CORAL_FAN", "五个角，一个都没少"),
   ("lanyin", "蓝印花布", "BLUE_WOOL", "岛上的人用海水染的，怎么洗都不褪色"), ("taodeng", "渔火陶灯", "LANTERN", "夜里挂在船头，鱼会跟着走")],
  ["今天风平浪静，船员在甲板上打了一下午瞌睡。", "一群海豚跟着船跑了十里地。", "路过一座小岛，岛上只有一只羊，它看了我们很久。", "撞上一片大雾，靠敲钟才没跟别的船撞上。", "钓上来一只靴子，还是新的，可惜只有一只。", "收网的时候多了一条大鱼，大家当晚喝了鱼汤。", "傍晚的海是橘子色的。", "船头落了只海鸥，赶都赶不走，干脆给它起了名字。"]),
 ("nanyang", "&a南洋", "COCOA_BEANS", 480, 2, [400, 400, 600, 850, 1100], "crop garden good honey fish log wool metal gem stone food".split(), None,
  ["一直往南，去雨林和珊瑚海。", "带回热带的花木、海晶石料，", "每趟另有一张技能经验券·小。"],
  "COCOA_BEANS 1.6 24;JUNGLE_SAPLING 4 8;MANGROVE_PROPAGULE 5 8;SPORE_BLOSSOM 10 4;BIG_DRIPLEAF 4 8;SMALL_DRIPLEAF 4 8;FLOWERING_AZALEA 5 8;MOSS_BLOCK 1.5 32;TUBE_CORAL_BLOCK 4 16;BRAIN_CORAL_BLOCK 4 16;FIRE_CORAL_BLOCK 4 16;PEARLESCENT_FROGLIGHT 8 12;VERDANT_FROGLIGHT 8 12;OCHRE_FROGLIGHT 8 12;SEA_LANTERN 18 8;PRISMARINE_BRICKS 15 16;DARK_PRISMARINE 15 16;NAUTILUS_SHELL 27 2;HONEY_BLOCK 26 2;BAMBOO 0.3 64", 0.4, 4, ["dh giveticket {player} xiao 1"],
  "南洋船长", [
   ("yingwu", "彩羽扇", "FEATHER", "七种颜色的羽毛，扇起来有股果子香"), ("yeke", "椰壳碗", "BOWL", "当地人喝椰汁都用它，摔不坏"),
   ("muou", "笑脸木偶", "ARMOR_STAND", "不管怎么摆，它都在看着你笑"), ("xiangliao", "一小盒香料", "BROWN_DYE", "打开盖子，整条船都打了喷嚏"),
   ("gudong", "手鼓", "NOTE_BLOCK", "拍三下，岛上的人就会跟着跳舞"), ("luojia", "大法螺", "GOAT_HORN", "吹响它，十里外都能听见"),
   ("canglu", "藏宝图的一角", "MAP", "只剩一角，上面写着：不在这里"), ("baoshi", "猫眼石", "ENDER_EYE", "转到哪边，它都盯着你")],
  ["雨林里的猴子偷走了船长的帽子，第二天又还了回来。", "珊瑚海清得能看见船的影子落在海底。", "集市上用一桶鱼换了一筐不认识的果子，甜的。", "夜里海面会发光，船开过去像踩着星星。", "遇上一场大雨，接满了所有的水桶。", "岛上的小孩教大家编草环，船员人手一个。", "有人把鹦鹉带上了船，它学会了骂人，又被送回去了。", "沙滩上看见一只海龟下蛋，大家绕着走。"]),
 ("yuanyang", "&d远洋", "SPYGLASS", 1440, 3, [900, 900, 900, 1700, 2600], "good honey fish meat log wool metal gem sea mob food".split(), ("crew", 32),
  ["去地图边上都没画的地方。", "带回末地、下界和冰原的稀罕东西，", "每趟另有一张技能经验券·中。"],
  "QUARTZ_BLOCK 10 16;AMETHYST_BLOCK 10 16;CRYING_OBSIDIAN 16 8;END_ROD 6 16;CHORUS_FLOWER 20 2;SHULKER_SHELL 60 1;BLUE_ICE 30 8;GLOWSTONE 10 16;SPONGE 120 1;HEART_OF_THE_SEA 80 1;ECHO_SHARD 220 1;PALE_OAK_SAPLING 6 6;GOLDEN_APPLE 20 2;EXPERIENCE_BOTTLE 12 8;MYCELIUM 60 2;PURPUR_BLOCK 2 32;GILDED_BLACKSTONE 16 8;LAPIS_LAZULI 2 32", 0.5, 3, ["dh giveticket {player} zhong 1"],
  "远洋船王", [
   ("xingpan", "古星盘", "CLOCK", "上面的星星，和我们头顶的不太一样"), ("bingxin", "不化的冰", "BLUE_ICE", "揣在怀里三天了，还是凉的"),
   ("longlin", "一片大鳞", "PHANTOM_MEMBRANE", "说是龙的，卖的人自己也不太信"), ("yuetu", "月光石", "AMETHYST_SHARD", "只有晚上才亮，亮度跟着月亮走"),
   ("heijing", "黑镜子", "TINTED_GLASS", "照不出人，只照得出身后的海"), ("guqin", "断弦的琴", "JUKEBOX", "没有弦，可船员都说夜里听见过它响"),
   ("shengxiang", "沉默的石像", "CHISELED_DEEPSLATE", "谁也说不清它刻的是谁"), ("zhongzi", "世界尽头的种子", "TORCHFLOWER_SEEDS", "种下去会长出什么？卖家说：看你")],
  ["第九天看见一座会动的岛，靠近才发现是条鲸鱼。", "路过世界的边，船长往外扔了一枚金币，没听见响。", "冰山从船边漂过，里面冻着一艘更老的船。", "极光亮了一整夜，没有人舍得去睡。", "碰上一支鬼船，双方互相挥了挥手。", "海图在这里是空白的，船员自己画上了一只猫。", "风停了五天，大家把能讲的故事都讲完了。", "有颗流星落在船头前面，水花溅了一甲板。"]),
]
TT = {"jinhai": "haijin", "nanyang": "nanyang", "yuanyang": "yuanyang"}
for id, name, icon, mins, lv, hold, cargo, crew, text, loot, ch, sure, cmds, title, relics, logs in R:
    w(f"    {id}:\n      name: {q(name)}\n      icon: {icon}\n      minutes: {mins}\n      level: {lv}\n      hold: {hold}\n      cargo: [{', '.join(cargo)}]")
    if crew: w(f"      crew: {crew[0]}\n      crew-amount: {crew[1]}")
    w(f"      text: {ls(text)}\n      loot: {ls(loot.split(';'))}\n      relic-chance: {ch}\n      relic-sure: {sure}            # 连着这么多趟没有新的，这一趟一定有")
    w(f"      commands: {ls(cmds)}\n      title-name: {q('&b&l[' + title + ']')}\n      title-commands: ['sgtitle give {{player}} {TT[id]}']")
    w("      relics:"); [w("        - " + q("|".join(r))) for r in relics]
    w("      logs:"); [w("        - " + q(l)) for l in logs]
w("""
# ---------- 茶馆 ----------
teahouse:
  door: '-41.5 66 -16.5 180'
  area: ['zhucheng -51 62 -31 -33 75 -13']     # 只有在这里面才能开新的牌桌：世界 x1 y1 z1 x2 y2 z2
  # 六个桌位的中心，点「开一桌」会站到最近的空桌位上（别的地方四人麻将摆不下）
  tables: ['-37.5 66 -21.5', '-41.5 66 -21.5', '-45.5 66 -21.5', '-37.5 66 -25.5', '-41.5 66 -25.5', '-45.5 66 -25.5']
  about:
    - '在主城祠堂西边，随时开着，不花钱。'
    - '麻将、斗地主、象棋、围棋、五子棋、'
    - '飞行棋、大富翁等二十多种。'
    - '只图一乐，不赌金币。'
  help:
    - '&f① 到茶馆里，走到地上深色的桌位旁'
    - '&f② 点「开一桌」，会站到空桌位上，选玩什么'
    - '&f③ 朋友在同一个菜单里加入你的桌'
    - '&f④ 都点准备就开始；人不够可以加机器人'
    - '&f⑤ 牌和棋子都在桌上，对着它点'
    - ''
    - '&7一共六个桌位，都有人就等一会儿。'
    - '&7中途走开，位子留两分钟。'
    - '&7桌子空半小时会自动收走。'

# ---------- 桃源来客 ----------
guests:
  arrive-minutes: [5, 45, 120]  # 每天在线满几分钟各来一位，凌晨 0 点重新算
  max-waiting: 5                # 最多几位在等，满了就先不来
  love: 20                      # 招待一次加多少交情
  hearts: [40, 100, 200, 320, 480]   # 每颗心要多少交情
  tea-rate: 1.5                 # 茶钱 = 东西的回收价 × 这个数
  tea-min: 30
  tea-max: 400
  # asks 写「类 数量」，第一条是新人见到头一位客人时要的；letters 和 gifts 各 5 条，一颗心一条；house 是交情满了住进主城的位置
  # items 写「材质 数量」或「head 贴图编号 名字」
  list:""")
ticket = lambda k, n: (f"&b技能经验券·{'小' if k == 'xiao' else '中'} ×{n}", [f"dh giveticket {{player}} {k} {n}"])
def sp(k, n): return (f"&6食谱「{n}」", [f"mm items give -s {{player}} SG_ShiPu_{k} 1"])
gem = ("&d自选宝石袋 ×1", ["dh givegem {player} zixuan 1"])
def g5(food, hd, hname, last, book=None):
    a = [(food[0], [], food[1]), (ticket("xiao", 2)[0], ticket("xiao", 2)[1], []), (f"&f摆件「{hname}」", [], [head(hd, hname)]), (book or ticket("zhong", 1)) + ([],), (gem[0] + "&f、" + f"&f摆件「{last[1]}」", gem[1], [head(last[0], last[1])])]
    return a
P = [
 ("atao", "&d阿桃", "farmer", "plains", "PINK_TULIP", "山下种桃子的姑娘，走到哪儿都提着篮子", "crop 16;crop 64;garden 32;flower 16;good 8", "10.5 65 -25.5 90",
  ["路过你家，闻着好香，就进来了。", "你家的地种得真好，我能学学吗？", "走累了，能歇会儿吗？"], ["太好啦，回去给你捎桃子！", "你真好，我记住这个地方了。", "这下今晚有着落了，谢谢你。"],
  ["上回的粮食都吃完啦，颗颗都香。给你捎了点蜂蜜。", "我给地里的桃树都起了名字，有一棵跟你同名，长得最快。", "今年第一篮桃子，挑最大的给你。别舍不得吃。", "阿婆教我的菜谱，她说只能传给会种地的人。我看你就行。", "我想好了，就搬来桃花源，离你家近一点。以后常来吃桃。"],
  g5(("&f蜂蜜瓶 ×8", ["'HONEY_BOTTLE 8'"]), "桃子", "一篮新桃", ("花束", "阿桃扎的花"), sp("LuoSong", "罗宋汤"))),
 ("yuweng", "&b老渔翁", "fisherman", "swamp", "FISHING_ROD", "一辈子都在水边，说话慢，钓鱼更慢", "fish 16;fish 32;string 24;sea 24;crew 8", "33.5 65 -35.5 90",
  ["水边的风凉，来你家避避。", "今天一条都没上钩，唉。", "你家离水近不近？"], ["好，好。鱼不急，人也不急。", "这够我钓三天的了。", "你是个懂鱼的人。"],
  ["昨天那条跑了。今天这条没跑，给你。", "钓鱼的诀窍就一个字：等。你已经会了一半。", "这个小鱼缸跟了我二十年，你替我养着。", "船上煮鱼就照这个方子，别放太多盐。", "老了，不跑远了。就在桃花源的桥头钓，你来，我给你留个位子。"],
  g5(("&f热带鱼桶 ×1、&f鹦鹉螺壳 ×1", ["'TROPICAL_FISH_BUCKET 1'", "'NAUTILUS_SHELL 1'"]), "鱼缸", "老渔翁的鱼缸", ("一桶鱼", "满满一桶鱼"), sp("YuFu", "渔夫杂鱼锅"))),
 ("lushu", "&6木匠鲁叔", "toolsmith", "taiga", "CRAFTING_TABLE", "什么都能用木头做出来，除了安静", "log 32;log 64;iron 16;string 16;honey 4", "-10.5 65 -31.5 0",
  ["你家这根梁，啧，位置真准。", "借个地方歇歇，斧子沉。", "这门是你自己装的？不错。"], ["好料！一看就是亲手砍的。", "成，回头给你打个小玩意儿。", "够我忙活一阵了。"],
  ["剩了些好木料，丢了可惜，你拿去用。", "我在你家门口量了量尺寸，别担心，就是手痒。", "打了个小木箱，接缝你看，一根钉子都没用。", "这手艺本来不外传，你就当是捡到的。", "我那铺子搬来桃花源了，以后你家缺个门缺个窗，喊一声就到。"],
  g5(("&f樱花原木 ×32", ["'CHERRY_LOG 32'"]), "木箱", "鲁叔的木箱", ("鸟屋", "鲁叔做的鸟屋"))),
 ("huapo", "&d花婆婆", "shepherd", "savanna", "PEONY", "满头白发，衣襟上总别着一朵花", "flower 16;flower 32;honey 6;garden 24;wool 16", "13.5 65 25.5 180",
  ["好孩子，你家有花吗？", "我闻到花香，就慢慢走过来了。", "让婆婆坐一坐，不用倒茶。"], ["真香。你闻闻。", "婆婆没什么好给的，给你个笑脸。", "这颜色正好，做件衣裳。"],
  ["花种子你收着，撒在窗根底下，明年就开。", "昨天梦见一片花海，醒来想起你家。", "这盆我养了三年，送你。记得浇水，也记得晒太阳。", "年轻时候的手艺，写给你，别让它跟着我走了。", "婆婆在桃花源找了间向阳的屋子，门口种满花，你路过就进来坐。"],
  g5(("&f樱花树苗 ×4、&f牡丹 ×8", ["'CHERRY_SAPLING 4'", "'PEONY 8'"]), "盆栽", "婆婆的盆栽", ("玫瑰花束", "婆婆的花束"), sp("ChangShou", "桃源长寿面"))),
 ("xiaoshi", "&7石匠小石", "mason", "desert", "STONECUTTER", "不爱说话，口袋里总装着几块石头", "stone 64;stone 128;coal 32;copper 32;food 8", "52.5 65 -11.5 90",
  ["……你家的墙，好看。", "我能摸摸这块石头吗？", "……打扰了。"], ["……谢谢。很好的石头。", "我会用好它的。", "……下次我带石头来给你看。"],
  ["这些是我自己磨的。不太平，别嫌弃。", "我给每块石头都编了号。你家那块是一号。", "刻了个罐子。有一点歪。我觉得歪得挺好。", "师父说话最多的时候，是教我这个。写给你。", "……我搬来桃花源了。你要是来，我就多说两句。"],
  g5(("&f石英块 ×32", ["'QUARTZ_BLOCK 32'"]), "陶罐", "有点歪的陶罐", ("水晶球", "小石磨的水晶球"))),
 ("pangshen", "&6掌勺胖婶", "butcher", "plains", "SMOKER", "嗓门大，锅也大，见谁都觉得瘦", "meat 16;meat 32;good 8;food 12;crop 64", "-0.5 65 50.5 180",
  ["哎哟，瞧你瘦的！吃饭没？", "婶子来看看你家灶台。", "快，搭把手，锅里还炖着呢！"], ["好肉！今晚给你留一碗。", "这就对了嘛，做饭要舍得放料。", "成了，等着闻香味儿吧！"],
  ["自家烤的面包，多拿几个，别跟婶子客气！", "昨天那锅炖肉，街坊四邻都来了，碗都不够用。", "这口小锅给你，一个人吃饭也别凑合。", "铁锅炖鱼的方子，婶子的看家本事，就传你一个！", "婶子在桃花源支了口大锅，你啥时候来，啥时候有热的。"],
  g5(("&f面包 ×16、&f熟牛排 ×16", ["'BREAD 16'", "'COOKED_BEEF 16'"]), "一锅汤", "胖婶的小锅", ("蒸笼" if "蒸笼" in H else "饺子", "婶子包的饺子"), sp("TieGuo", "铁锅炖鱼"))),
 ("langzhong", "&a陈郎中", "cleric", "jungle", "BREWING_STAND", "背着药箱到处走，随手都能认出三种草", "garden 32;honey 6;mob 24;flower 16;sea 16", "-26.5 65 38.5 -90",
  ["气色不错，最近睡得好？", "采药路过，讨杯水喝。", "你家门口那丛草，是药。"], ["够了够了，能配好几副。", "多谢，改天给你把把脉。", "这个正缺，来得巧。"],
  ["两瓶治跌打的药水，希望你用不上。", "山里有种花夜里才开，我守了三晚，值得。", "药罐子送你一个，当花瓶也行，别说是我说的。", "医书抄了几页给你，字丑，方子是真的。", "桃花源的医院缺个人，我就留下了。你没病也可以来坐。"],
  g5(("&f金苹果 ×2", ["'GOLDEN_APPLE 2'"]), "红茶壶", "郎中的药壶", ("一摞书", "郎中抄的医书"))),
 ("afu", "&e货郎阿福", "cartographer", "snow", "BUNDLE", "挑着担子走南闯北，什么新鲜事都知道", "metal 24;gem 24;wool 24;food 12;mob 32", "11.5 65 -59.5 90",
  ["新鲜玩意儿！啊，你家不买，那我讨口水。", "打东边来，鞋都走破了。", "跟你说个事儿，你可别往外传。"], ["爽快！下回给你留好东西。", "这趟没白跑。", "行，这人情我记账上了。"],
  ["南边来的海晶灯，人家要价可高了，我说是给朋友的。", "上个月走到一个地方，那儿的人用石头打招呼。真事儿。", "这只招财猫给你，我摆了它以后，腿脚都快了。", "走了这么多路，攒下点心得，都在这张券里了。", "担子放下了，在桃花源开了个小铺。外面的新鲜事，以后坐着讲给你听。"],
  g5(("&f海晶灯 ×8", ["'SEA_LANTERN 8'"]), "招财猫", "阿福的招财猫", ("宝箱", "阿福的百宝箱"))),
]
for id, name, job, typ, icon, about, asks, house, hello, thanks, letters, gifts in P:
    w(f"    {id}:\n      name: {q(name)}\n      job: {job}\n      type: {typ}\n      icon: {icon}\n      about: {q(about)}\n      house: '{house}'\n      asks: {ls(asks.split(';'))}")
    w(f"      hello: {ls(hello)}\n      thanks: {ls(thanks)}\n      letters:"); [w("        - " + q(l)) for l in letters]
    w("      gifts:")
    for t, c, i in gifts: w(f"        - {{text: {q(t)}, commands: {ls(c)}, items: [{', '.join(i)}]}}")
w("""
# ---------- 小伙伴 ----------
pets:
  max-level: 30
  xp-per-level: 300             # 从 n 级升下一级要 300 × n 点技能经验
  other-skill: 0.25             # 练的不是它拿手的技能，只算这么多
  speed: 1.4
  starters: [huli, tuzi, qiuyu] # 第一只从这里面白选一只
  disabled-worlds: [shuaguai, shenyuan]
  disabled-regions: ['zhucheng 969 -31 1031 31']   # 演武场
  skill-names: {farming: 种植, mining: 采矿, excavation: 挖掘, fishing: 钓鱼, foraging: 伐木, agility: 敏捷}
  # 做这些事会遇到：chance 每次的机会，sure 做到这么多次还没遇到就一定来
  ways:
    crop: {chance: 0.0005, sure: 3000}
    fish: {chance: 0.01, sure: 150}
    ore: {chance: 0.001, sure: 1500}
    dig: {chance: 0.0004, sure: 4000}
    voyage: {chance: 0.15, sure: 10}
    guest: {chance: 0.1, sure: 12}
  # perk 帮什么忙，每级 each：MINE 挖得快 CROP 庄稼多掉一份 FISH 等鱼快 WALK 走得快 FALL 多高摔不疼（格）SWIM 憋气 LUCK 幸运 EXP 原版经验
  list:""")
Q = [
 ("huli", "小狐狸", "FOX", "SWEET_BERRIES", "farming", "CROP", 0.0033, "&a亲手收成熟庄稼，{n} 机会多掉一份", "第一只可以选它，或者亲手收成熟庄稼时遇到", "crop", "趁你收庄稼，偷偷把最红的浆果叼走"),
 ("tuzi", "小兔子", "RABBIT", "CARROT", "agility", "WALK", 0.0025, "&a走路快 {n}", "第一只可以选它，或者招待桃源来客以后遇到", "guest", "跑得比你快，又总在前面等你"),
 ("qiuyu", "小犰狳", "ARMADILLO", "ARMADILLO_SCUTE", "mining,excavation", "MINE", 0.004, "&a挖东西快 {n}", "第一只可以选它，或者挖矿石时遇到", "ore", "遇事先缩成一团，再想办法"),
 ("meixi", "小美西螈", "AXOLOTL", "AXOLOTL_BUCKET", "fishing", "FISH", 0.004, "&a钓鱼等的时间短 {n}", "钓鱼的时候遇到", "fish", "对着水面笑了一天，不知道在笑什么"),
 ("haigui", "小海龟", "TURTLE", "TURTLE_SCUTE", "fishing", "SWIM", 0.1, "&a憋气，相当于水下呼吸 {n} 级", "钓鱼的时候遇到", "fish", "很慢，但从来没有迷过路"),
 ("mifeng", "小蜜蜂", "BEE", "HONEYCOMB", "farming,foraging", "CROP", 0.005, "&a亲手收成熟庄稼，{n} 机会多掉一份", "亲手收成熟庄稼的时候遇到", "crop", "把每朵花都问候一遍才肯走"),
 ("shanyang", "小山羊", "GOAT", "GOAT_HORN", "mining", "FALL", 0.15, "&a再高 {n} 格跳下来也不疼", "挖矿石的时候遇到，精准采集挖的不算", "ore", "没有它上不去的地方，下来就不一定了"),
 ("xiutan", "小嗅探兽", "SNIFFER", "SNIFFER_EGG", "excavation", "EXP", 0.005, "&a捡到的经验球多 {n}", "挖泥土、沙子、沙砾、黏土的时候遇到", "dig", "鼻子贴着地，一路闻到你家"),
 ("yueling", "小悦灵", "ALLAY", "AMETHYST_SHARD", "foraging,mining", "LUCK", 0.03, "&a幸运 +{n}，钓鱼和开宝箱更好一点", "远航商队靠岸收货的时候遇到，渔港码头盖好才有商队", "voyage", "藏在货箱里跟着船来的，哼着歌"),
 ("mao", "小猫", "CAT", "COD", "agility", "WALK", 0.0035, "&a走路快 {n}", "招待桃源来客以后遇到", "guest", "客人走了，它没走"),
]
for id, n, t, ic, sk, pk, e, tx, fr, way, st in Q:
    w(f"    {id}: {{name: {n}, type: {t}, icon: {ic}, skills: [{sk.replace(',', ', ')}], perk: {pk}, each: {e}, perk-text: {q(tx)}, from: {q(fr)}, way: {way or chr(39)*2}, story: {q(st)}}}")
w("""
# 界面专属外观：图在材质包 shengguang-caizhi-12 起；没装包的玩家看到的还是原来的样子。false = 关掉
gui:
  look: true""")
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
