# 材质包

生存一区进服时提示下载的那个包：主菜单和各种界面、圣光武器和工具、掉落物、宝石的专属外观。不装也能玩，看到的是原版样子。

## 这里有什么

| 文件 | 是什么 |
|---|---|
| `shengguang-caizhi-14.zip` | **线上正在用的包**（2027-01-01 起，多了抽奖的樱花武器和特效）。编号最大的就是最新的 |
| `底包-武器掉落物宝石.zip` | 只有武器、掉落物、宝石的半成品，合成总包时用。也由脚本做出来，不用手改 |
| `chubao.py` | 重新出包的脚本 |
| `预览/` | 效果图（主菜单那张是加「桃源生活」之前截的） |

主菜单：

![主菜单](预览/主菜单.png)

武器和工具：

![武器和工具](预览/武器和工具.png)

樱花武器：

![樱花武器](预览/樱花武器.png)

掉落物：

![掉落物](预览/掉落物.png)

各种界面：

![图鉴、天赋、共建等](预览/界面-图鉴天赋共建等.png)

## 想自己用

把 zip 放进 `.minecraft/resourcepacks/`，在游戏的「资源包」里打开。只在自己单人世界里看不出变化：只有服务器发的、带标记或名字对得上的物品才会换样子。

## 怎么改图

图不是一张张画的图片，是 Python 脚本画出来的，不要直接改 zip 里的东西，下次出包会被盖掉。

| 想改什么 | 改哪里 |
|---|---|
| 武器、工具 | `sg-rpg/caizhi/art.py`、`make.py` |
| 抽奖的樱花武器、花弧、大樱花 | `sg-rpg/caizhi/yinghua.py`、`make.py` |
| 掉落物、镶嵌宝石 | `sg-rpg/caizhi/loot.py`（`ICONS`、`GEMS`） |
| 主菜单 | `sg-menu-caizhi/menu.py` |
| 任务总览 / 任务里面每一级 | `sg-menu-caizhi/renwu.py` / `renwuli.py` |
| 商店、回收、尖塔电梯、拍卖行、/dh | `sg-menu-caizhi/jiemian.py` |
| 签到、抽奖、地皮、领地、公会 | `sg-menu-caizhi/guanli.py` |
| 求购、图鉴、称号、天赋、共建、深渊等 | `sg-menu-caizhi/changyong.py` |
| 远航商队、茶馆、来客、小伙伴 | `sg-menu-caizhi/shenghuo.py` |
| 小图标 | `sg-menu-caizhi/icons.py` |

每个界面的细节看 [sg-menu-caizhi/README.md](../sg-menu-caizhi/README.md)。

**按钮和物品靠名字或标记认图。** 在插件或菜单里改了按钮名字、按钮的物品种类、掉落物名字，要同时改图再出新包，不然那一格变回原版样子（功能不受影响）。

## 先看效果

画法和配色照 [设计规范](../docs/设计规范-材质包界面.md)。不开游戏就能看：`python sg-menu-caizhi/yulan.py`，用法写在文件开头。

## 怎么出新包（正式编号只由 Claude 出）

```bash
pip install pillow
python 材质包/chubao.py test    # 先确认现在的源码能原样做出最新的包
# 改图
python 材质包/chubao.py 15      # 编号比现在最大的多 1
```

第一次会从 Mojang 官方下载原版客户端（约 40 MB），放在 `材质包/.cache`，不进仓库。出完包把新 zip、底包和改过的脚本一起提交，旧编号的 zip 可以删。

`test` 在 Python 3、Pillow 13.0.0 上核对过，做出来的和线上的包一个字节都不差。Pillow 版本不同时压缩结果可能不一样，`test` 会报不一样，图本身没问题。

## 怎么上线（Claude 做）

放进这个文件夹**不会**自动发给玩家。玩家是从服主的 Gitee 公开仓库下载的：

1. 新 zip 传到 Gitee，**用新文件名**，不要盖掉旧的：重启前服务器还在发旧包。
2. 改生存一区 `server.properties` 里的 `resource-pack`（文件名）和 `resource-pack-sha1`（脚本最后印出来的那串），改前备份。
3. 服主重启生存一区后生效。

## 素材来源

- 图都是脚本画的。有几处以原版客户端的贴图为底稿改（例如弩的拉弦、长矛手持），包里没有和原版一模一样的贴图。
- 菜单上的字用 Fusion Pixel（缝合像素字体，OFL 许可）画成图，字体文件在 `sg-menu-caizhi/font`，不在材质包里。
