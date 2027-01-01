# SG-Guaji 1.0.0

独立小程序（不是插件）：让 `accounts.txt` 里的账号从代理登录、在大厅 `/login`，再去指定的区挂着。

- 协议库 MCProtocolLib 26.3；服务器升到 26.4 时要换对应版本重编。
- 构建：`mvn package`，产物 `target/SG-Guaji-1.0.0.jar`，不依赖别的模块。
- 控制台：`list`、`off 名字`、`on 名字`、`stop`。本人要上号先 `off`，代理不许同名重复登录。
- 26.3 每发一次位置要跟一个 ClientTickEnd，不然会被当成异常移动踢掉；完全不发位置会被当成飞行踢掉。
- 登录失败 3 次就停，不再试。
- 放在用户本机 `D:\data\claude\shengguang\guaji`，经局域网连小主机的代理。用户定不标「挂机」，所以 after-join 留空，不发 /afk。
