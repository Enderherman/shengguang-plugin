# 菜单和界面的材质包源码

成品、预览图和出包命令在 [材质包/](../材质包/README.md)，一般直接跑 `python 材质包/chubao.py`，不用单独跑 make.py。这里按批次记每个界面的图在哪、标记怎么写。

## 主菜单

- icons.py 小图，menu.py 底图和按钮，make.py 合进现有材质包（用法见文件开头）。
- caidan_yulan.py：测试用，从 12-29 的 caidan.yml 推出现在的排布，生成旧版、新版两份 zMenu 菜单。真要上线，得从线上当时的 caidan.yml 改。
- client.py 下载客户端，launch.sh、shot.sh 在云端开真客户端截图（要 Xvfb、mesa、xdotool；必须 SDL_VIDEO_FORCE_EGL=1，不然起不来）。
- font/：Fusion Pixel（缝合像素字体，OFL 许可）10px、12px，只用来画图，不进材质包。

## 任务总界面（/renwu 第一层，2027-01-01）
- 图在 `renwu.py`，标题和标记由 SG-Quest 1.8.3 的 `Look.java` 写（config `gui.look: true` 才开）；点进去的界面不带标记。
- 标记两个：`sg:rw_<按钮>` 和 `sg:rw_<状态>`（ling 有奖励、wan 做完、suo 没解锁、kai 正在比赛）。
- quests.yml / config.yml / daily.yml 里换了图标物品，或加了章节、入口、全城委托，要在 `make.py` 的 HOST、`renwu.py` 的 BUTTONS 补上再出包，不然那一格是原版物品样子。
- `make.py` 的输入要用只含武器的包（`材质包/底包-武器掉落物宝石.zip`），不要拿已经加过菜单的包再跑。

## 常用二级界面（2027-01-01，材质包 -7）
- 图在 `jiemian.py`（单独跑出预览图）。尖塔电梯、拍卖行是 zMenu 菜单文件，标记由部署包 `deploy/surv1/erji_waiguan_0101/gai.py` 加在线上文件上；系统商店、回收（SG-Shop 1.3.8）和 /dh（SG-RPG 1.17.1）的标记由 `shared/look` 的 `Look.java` 写，config 的 `gui.look: true` 才开。
- 会变的标题（分类名、页码）由服务器写在底图左上角；右上角不放字，那里有 JEI 的按钮。
- shop.yml、recycle.yml 换了分类图标或加了分类，要在 `jiemian.py` 的 SD、HS 补上再出包，不然那一格是原版物品样子。

## 签到、抽奖、地皮、领地、公会（2027-01-01，材质包 -8）
- 图在 `guanli.py`。标记是 `sg:gl:<按钮名字的第一段>`，由 `shared/look` 的 `Look.auto` 在界面打开前统一写上（SG-Sign 1.0.3、SG-Choujiang 1.2.2、SG-Lingdi 1.5.1、SG-Guild 1.3.3，config 的 `gui.look: true` 才开）；公会菜单是 zMenu，标记由 `deploy/surv1/erji_waiguan2_0101/gai.py` 加。
- **改了按钮名字的第一段或物品种类，要在 `guanli.py` 的 `_T`、`_G`、`_E` 同步再出包**，不然那一格是原版物品样子（能点，只是不好看）。

## 第三批（材质包 -10，2027-01-01）

- `renwuli.py`：任务里面每一级。任务图标还是原版物品，在做、能领奖、做完、没解锁靠后面的底色（字体 `sg:ge`，画在标题里），加任务不用出新包。
- `changyong.py`：求购、野外图鉴、鱼类图鉴和鱼王榜、怪物图鉴、悬赏板、称号、天赋、宝石台、找回神器、技能经验券、共建（补交、食肆、酒坊、农书、万物图鉴）、深渊之塔、装修、公告栏、排行榜。
- 插件里三步：标题 `Look.title(原标题, "底图名")`，要分状态的按钮 `Look.mark(物品, "名字")`，打开前 `Look.auto(p, inv)`。config.yml 的 `gui.look: true` 才开。
- 同一种物品、同一个名字只能有一张图，重了 make.py 会停下报出来。同名但不想换图的（技能券里的「钓鱼」）用 `Look.mark(it, "原样")`。
- 底包是 `材质包/底包-武器掉落物宝石.zip`（sg-rpg/caizhi 出的，含 56 种掉落物图标）。掉落物按物品名字认，在我们的标记外层没认出来时才生效，两边不打架。

## 桃源生活（第四批，shenghuo.py）
- 主菜单 37 号格「桃源生活」（sg:cd_taoyuan）点进 zMenu 的 taoyuan.yml；旧的 sg:cd_gongjian 还留在包里。
- SG-Shenghuo 的界面：标题底图名是 shangdui、zhuanghuo、hanghairizhi、fengwu、chaguan、laike、zhaodai、jiaoqing、huoban、huoban_xuan。
- 客人按名字认；小伙伴能改名，按 config 里的编号认（huli，正带着的是 huli带）。加客人、加小伙伴、改航线名要同时出新包。
- 任务活动行的入口是 SG-Quest config.yml 的 gui.links，标记 sg:rw_link_<名字>，图在 renwu.py 和 make.py 的 HOST。

## 生存一区拍卖行内页

- `jiemian.py` 的 `PM_BACK`、`pm_*` 和首页共用现有图标、翻页、返回。确认页用连续底图配透明玻璃，保留整组点击格。商品上不加标记。
- [转换、核对和出预览](../deploy/surv1/paimai_0101/README.md)。目录里的 `preview.py` 调用 `yulan.py`，示例标题和商品不进材质包。
