# 生存一区主菜单外观（设计中，没有部署）

- icons.py 小图，menu.py 底图和按钮，make.py 合进现有材质包（用法见文件开头）。
- caidan_yulan.py：测试用，从 12-29 的 caidan.yml 推出现在的排布，生成旧版、新版两份 zMenu 菜单。真要上线，得从线上当时的 caidan.yml 改。
- client.py 下载客户端，launch.sh、shot.sh 在云端开真客户端截图（要 Xvfb、mesa、xdotool；必须 SDL_VIDEO_FORCE_EGL=1，不然起不来）。
- font/：Fusion Pixel（缝合像素字体，OFL 许可）10px、12px，只用来画图，不进材质包。

## 任务总界面（/renwu 第一层，2027-01-01）
- 图在 `renwu.py`，标题和标记由 SG-Quest 1.8.3 的 `Look.java` 写（config `gui.look: true` 才开）；点进去的界面不带标记。
- 标记两个：`sg:rw_<按钮>` 和 `sg:rw_<状态>`（ling 有奖励、wan 做完、suo 没解锁、kai 正在比赛）。
- quests.yml / config.yml / daily.yml 里换了图标物品，或加了章节、入口、全城委托，要在 `make.py` 的 HOST、`renwu.py` 的 BUTTONS 补上再出包，不然那一格是原版物品样子。
- `make.py` 的输入要用只含武器的包（现在是 设计/圣光外观-1231/武器包-含玄铁重盾.zip，或 sg-rpg/caizhi 现做），不要拿已经加过菜单的包再跑。

## 常用二级界面（2027-01-01，材质包 -7）
- 图在 `jiemian.py`（单独跑出预览图）。尖塔电梯、拍卖行是 zMenu 菜单文件，标记由部署包 `deploy/surv1/erji_waiguan_0101/gai.py` 加在线上文件上；系统商店、回收（SG-Shop 1.3.8）和 /dh（SG-RPG 1.17.1）的标记由 `shared/look` 的 `Look.java` 写，config 的 `gui.look: true` 才开。
- 会变的标题（分类名、页码）由服务器写在底图左上角；右上角不放字，那里有 JEI 的按钮。
- shop.yml、recycle.yml 换了分类图标或加了分类，要在 `jiemian.py` 的 SD、HS 补上再出包，不然那一格是原版物品样子。

## 签到、抽奖、地皮、领地、公会（2027-01-01，材质包 -8）
- 图在 `guanli.py`。标记是 `sg:gl:<按钮名字的第一段>`，由 `shared/look` 的 `Look.auto` 在界面打开前统一写上（SG-Sign 1.0.3、SG-Choujiang 1.2.2、SG-Lingdi 1.5.1、SG-Guild 1.3.3，config 的 `gui.look: true` 才开）；公会菜单是 zMenu，标记由 `deploy/surv1/erji_waiguan2_0101/gai.py` 加。
- **改了按钮名字的第一段或物品种类，要在 `guanli.py` 的 `_T`、`_G`、`_E` 同步再出包**，不然那一格是原版物品样子（能点，只是不好看）。
