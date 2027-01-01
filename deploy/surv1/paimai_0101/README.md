# 生存一区 · 拍卖行内页

只改生存一区的 12 个菜单。输入为 **zAuctionHouse 原目录的副本**，包含 inventories 和 patterns。不会写回输入。不要把生成的菜单、服主的原文件或测试包提交到仓库。

## 离线复核

在仓库根目录运行，下面的路径换成测试副本和一个不存在的输出目录。首次安装依赖用 `python -m pip install Pillow ruamel.yaml`。本次用 [zAuctionHouse 4.0.1.6 自带的样例](https://github.com/GroupeZ-dev/zAuctionHouse/tree/4.0.1.6/src/main/resources) 核对过，拿到线上副本后需再跑一遍。

```bash
python deploy/surv1/paimai_0101/gai.py /副本/plugins/zAuctionHouse
python deploy/surv1/paimai_0101/gai.py /副本/plugins/zAuctionHouse /新目录
python deploy/surv1/paimai_0101/preview.py
```

第一条只检查。第二条在全部通过后才生成 `/新目录/inventories/`。脚本会重排部分 YAML 注释和缩进。核对 12 个标题、80 个标记，文件名、按钮键、格子、类型、物品或模板不符时先查实际差异。预览用示例物品和中文标题，真实标题取自输入并保留动态占位符。

测试合成请确认工作区底包没有待提交修改。以下测试编号仅作本地检查，完成后清理。

```bash
python 材质包/chubao.py 99
python deploy/surv1/paimai_0101/check.py /副本/plugins/zAuctionHouse 材质包/shengguang-caizhi-99.zip
rm 材质包/shengguang-caizhi-99.zip
git restore -- 材质包/底包-武器掉落物宝石.zip
```

检查脚本逐项比对原按钮、条件、动作及模板，检查材质标记和翻译键，并在临时目录测试重复转换及最后一页格子错位。不能用它替代真服测试。

## 请 Claude 实测

- 材质包开启、关闭和叠加字体包，分别看 854×480 和 1920×1080。标题靠左、右上不挡 JEI，背包仍为原版。附魔书按设计规范关紫光，核对无包显示。
- 分类切换，列表首页、中间页和末页，空状态，记录加载和左右键排序。公用模板只复制到各页，检查管理员页面照旧。
- 上架选物、移除、调价、切币和取消。在售的「全下架」沿用原来的全部取回，测试背包满的情况。检查第 2 页返回与翻页分开工作。
- 确认页分别点左右所有格子。用测试物品查购买、下架、连续点击、取消和关窗后商品状态。原多格按钮只注册一次，透明玻璃露出底图上跨格的大按钮。单件与整批各用一套画法。
- 普通商品不显示查盒按钮。单盒、多盒、空盒检查内容、序号和上一盒/下一盒。第 4 格由上游 ShulkerInfoButton 优先显示真实容器，预览为配置里的备用图标。商品和容器内容本身不加标记。
- **未改 options.yml**。27 格设置页引用第 49 格的返回按钮，请确认当前是否能返回。首页、搜索和管理员页不在本批。

先不上线。等服主看过真客户端效果点头，由 Claude 出正式包并按仓库流程备份、部署。

## 上线（Claude）

2027-01-01 云端用真服务端（Paper 26.3、zAuctionHouse 4.0.1.6）和真客户端测过：买、卖、下架、翻页、查盒内、成批确认，开关材质包，1280×960 和 854×480。没测：记录很多时的翻页、背包满时全部取回、多个潜影盒之间的上一盒和下一盒。设置页的返回按钮在第 49 格，页面只有 27 格，本来就显示不出来，这次没动。

`python -X utf8 apply.py <surv1 目录>` 只检查，加 `--write <备份目录>` 才写。
