# SG-Guaji 1.0.0

独立小程序（不是插件）：让 `accounts.txt` 里的账号从代理登录、在大厅 `/login`，再去指定的区挂着。

- 协议库 MCProtocolLib 26.3；服务器升到 26.4 时要换对应版本重编。
- 构建：`mvn package`，产物 `target/SG-Guaji-1.0.0.jar`，不依赖别的模块。
- 控制台：`list`、`off 名字`、`on 名字`、`stop`。本人要上号先 `off`，代理不许同名重复登录。
- 26.3 每发一次位置要跟一个 ClientTickEnd，不然会被当成异常移动踢掉；完全不发位置会被当成飞行踢掉。
- 登录失败 3 次就停，不再试。
- 名单上的「挂机」：TAB 的 `groups.yml` 把 `tabsuffix`、`tagsuffix` 设成 `%essentials_afk%`，`config.yml` 的 `placeholder-output-replacements` 把 `yes` 换成 ` &7[挂机]`、`no` 换成空；要装 PlaceholderAPI 的 Essentials 扩展。
