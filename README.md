# 圣光之城 · 自写插件

Minecraft 服务器「圣光之城」的自写插件、部署脚本、材质包源码，以及给第三方插件打的补丁。

圣光之城是一个中文老服的复刻：玩家从一个代理进来，在大厅登录，再选区。每个区是一个独立的服务端，有自己的金币和存档。能用现成插件的地方用现成的，没有合适的就在这里自己写。

- 服务端 Paper 26.3，Java 25，离线登录（正版、盗版都能进）。
- 40 个自写模块，每个功能一个插件，单独编译、单独更新。
- 在线人数约 10 人，重点维护的是**生存一区**。

## 先看哪份

| 想知道什么 | 看这里 |
|---|---|
| 每个插件现在是几版、哪个区装了、哪里还没更新 | [版本.md](版本.md) |
| 怎么改代码、怎么提交、有哪些规矩（**写代码前必读，AI 也读这份**） | [AGENTS.md](AGENTS.md) |
| 各服怎么连、数据存哪、插件之间谁依赖谁 | [docs/架构.md](docs/架构.md) |
| 某个插件做什么、代码从哪个类看起 | [docs/插件详解.md](docs/插件详解.md) |
| 以前踩过的坑 | [docs/踩过的坑.md](docs/踩过的坑.md) |
| 装了哪些第三方插件、哪些被我们改过 | [docs/第三方插件.md](docs/第三方插件.md) |
| 界面外观怎么画、配色和规矩 | [docs/设计规范-材质包界面.md](docs/设计规范-材质包界面.md) |
| 派给 GPT 的任务 | [docs/任务书/](docs/任务书/) |
| 材质包：成品、预览图、怎么改图和出包 | [材质包/](材质包/README.md) |
| 每个版本改了什么 | [update.md](update.md) |

## 各服

| 目录名 | 服务端 | 内容 | 状态 |
|---|---|---|---|
| velocity | Velocity | 代理，玩家从这里进 | 运行中 |
| lobby | Paper 26.3 | 登录大厅，选区 | 运行中 |
| surv1 | Paper 26.3 | **生存一区**：资源、建筑、领地、公会世界，主城「桃花源」 | 运行中，主要在更新 |
| sky1 | Paper 26.3 | 空岛一区（BentoBox + BSkyBlock） | 运行中 |
| acid1 | Paper 26.3 | 酸岛一区（BentoBox + AcidIsland） | 2026-12-30 起停开 |
| mini1 | Paper 26.3 | 小游戏服：跑酷、台球 | 运行中 |

## 插件一览

版本号看 [版本.md](版本.md)。每个插件的细节看 [docs/插件详解.md](docs/插件详解.md)。

**各区通用**：SG-Hub（菜单物品、大厅保护、进服标题）· SG-Chat（聊天）· SG-Title（称号）· SG-Rank（军衔）· SG-Log（控制台日志）· SG-Jei（JEI 配方）· SG-ChunkFix（救活卡死区块）· SG-Yinliang（调小音量）

**代理**：SG-Skin（离线玩家皮肤）· SG-Ping（服务器列表人数）

**经济和日常**：SG-Shop（系统商店、回收、飞行）· SG-Qiugou（求购）· SG-Sign（签到）· SG-Quest（任务、委托、评选、钓鱼大赛）· SG-Choujiang（抽奖）· SG-Gengxin（更新日志）

**打怪和装备**：SG-RPG（兑换装备、神器、宝石、天赋、世界 BOSS）· SG-PvE（杀戮尖塔）· SG-Abyss（深渊之塔）· SG-Yewai（资源世界野外事件）

**公会、土地、生活**：SG-Guild（公会）· SG-Lingdi（领地和地皮面板）· SG-Visit（参观地皮）· SG-Board（告示亭）· SG-Taoyuan（共建桃花源、做菜、酿酒）· SG-Shenghuo（远航商队、茶馆、来客、小伙伴）· SG-Yu（钓鱼图鉴）· SG-Zhuangxiu（装修、铺地）· SG-Carry（抱生物）

**只给某个区**：SG-Surv（生存：随机传送、演武场、资源世界重置）· SG-Island、SG-Respawn（空岛类）· SG-IceWater（打冰留水、电梯等）· SG-Thirst（酸岛口渴）· SG-Mini（跑酷台球）

**工具**：SG-ResTool（控制台建领地）· SG-Stall（记录主线程卡顿）· SG-Network（后端网络监控、分世界发送视距）· SG-Jiaren（在线名单，配合 FakePresence）· SG-Guaji（独立小程序，账号挂机）

## 项目结构

```
├─ 版本.md               每个插件的源码版本和各区线上版本（脚本生成）
├─ 线上版本.json         各区线上装了什么，上线后手工改
├─ AGENTS.md             开发规矩，人和 AI 都看
├─ update.md             更新日志（按插件分节）
├─ docs/                 架构、插件详解、踩过的坑、第三方插件
├─ sg-*/                 一个目录一个插件
│   ├─ build.gradle.kts      版本号和依赖
│   └─ src/main/
│       ├─ java/pw/mc1800/sg/<名字>/   代码
│       └─ resources/                  plugin.yml、默认配置
├─ sg-common/            公共库：数据库连接池、建表升级、文案、经济接口。打进用到它的插件
├─ shared/yaml/          yml 存档的安全读写（SafeYaml）
├─ shared/look/          界面专属外观（Look），配合材质包
├─ stubs/                Residence、zAuctionHouse 的编译用空壳，不会打进插件
├─ 材质包/               线上正在用的材质包、预览图、出包脚本
├─ sg-menu-caizhi/       材质包源码：菜单和界面的图（Python）
├─ sg-rpg/caizhi/        材质包源码：武器、掉落物、宝石的图（Python）
├─ patches/              给第三方插件打的补丁
├─ deploy/               每次上线的部署包：新 jar、配置改动脚本、说明
├─ tools/banben.py       生成 版本.md
├─ build.gradle.kts      所有模块共用的编译设置
├─ settings.gradle.kts   模块列表，加新插件要加一行
└─ gradle.properties     Paper 和依赖的版本
```

`sg-ping` 和 `sg-guaji` 是 Maven 工程，不在 Gradle 里。

## 编译

需要 JDK 25。第一次要联网下载依赖。

```bash
./gradlew build                 # 全部，带单元测试（Windows 用 gradlew.bat）
./gradlew :sg-shop:build        # 只编一个
mvn -f sg-ping/pom.xml package  # 两个 Maven 工程
mvn -f sg-guaji/pom.xml package
```

成品在 `sg-*/build/libs/`（Maven 的在 `target/`）。遇到 `429 Too Many Requests` 是 Maven 中央仓库限流，等一会儿重跑就行。

怎么测试、打部署包、上线，看 [AGENTS.md](AGENTS.md)。

## 别放进仓库

密码（数据库、RCON、登录账号）、线上完整配置、玩家数据、付费插件的 jar。示例配置里的密码写 `CHANGE_ME`。
