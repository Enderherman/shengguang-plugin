"""在线上原文件上加标记。只加外观，格子、说明、点了做什么都不动。"""
import re
PANES = {
    'up': ('previous', 'PREVIOUS', 48, 'eyJ0ZXh0dXJlcyI6eyJTS0lOIjp7InVybCI6Imh0dHA6Ly90ZXh0dXJlcy5taW5lY3JhZnQubmV0L3RleHR1cmUvNjllYTFkODYyNDdmNGFmMzUxZWQxODY2YmNhNmEzMDQwYTA2YzY4MTc3Yzc4ZTQyMzE2YTEwOThlNjBmYjdkMyJ9fX0=', '上一页', 'shang'),
    'down': ('next', 'NEXT', 50, 'eyJ0ZXh0dXJlcyI6eyJTS0lOIjp7InVybCI6Imh0dHA6Ly90ZXh0dXJlcy5taW5lY3JhZnQubmV0L3RleHR1cmUvODI3MWE0NzEwNDQ5NWUzNTdjM2U4ZTgwZjUxMWE5ZjEwMmIwNzAwY2E5Yjg4ZTg4Yjc5NWQzM2ZmMjAxMDVlYiJ9fX0=', '下一页', 'xia')}


def marks(text, by, skip=()):
    """每个 item: 下面加 custom-model-data；by：物品名 -> 标记。返回加了几处。"""
    out, key, n = [], None, 0
    for l in text.split('\n'):
        out.append(l)
        m = re.match(r'  ([\w-]+):\s*$', l)
        if m: key = m[1]
        m = re.match(r'(\s+)(item|loading-item):\s*$', l)
        if m and key not in skip:
            i = m[1] + '  '; n += 1
            out += [i + 'components:', i + '  custom-model-data:', i + '    strings: ["sg:jm_%s"]' % by[key]]
    return '\n'.join(out), n


def title(name, plain, text): return """name: "<lang_or:sg.%s:'%s':'<white><font:sg:%s><lang:sg.%s.tu></font></white><#fff3b8>%s'>\"""" % (name, plain, name, name, text)


def one(s, a, b):
    if s.count(a) != 1: raise ValueError('找不到（或不止一处）：' + a[:60])
    return s.replace(a, b)


def ta(s):
    by = {'background': 'kong', 'old': 'ta_boss', 'duihuan': 'ta_duihuan', 'back': 'fanhui', 'close': 'guanbi', **{'f%d' % i: 'ta_f%d' % i for i in range(1, 11)}}
    s, n = marks(s, by)
    if n != 15: raise ValueError('ta.yml 按钮数不对 %d' % n)
    return one(s, 'name: "&8杀戮尖塔 · 电梯"\n', title('ta', '杀戮尖塔 · 电梯', '杀戮尖塔 · 电梯') + '\n')


def paimai(s):
    by = {'categories': 'pm_fenlei', 'expired-items': 'pm_guoqi', 'purchased-items': 'pm_yigou', 'qiugou': 'pm_qiugou', 'selling-items': 'pm_zaishou', 'search': 'sousuo', 'refresh': 'pm_shuoming', 'change-sort': 'pm_paixu'}
    s, n = marks(s, by, ('display-items',))
    if n != 13: raise ValueError('auction.yml 按钮数不对 %d' % n)
    s = one(s, '  qiugou:\n    slot: 51\n', '  qiugou:\n    is-permanent: true   # 第 2 页起也要有\n    slot: 51\n')
    t = '%zauctionhouse_category_name% (%page%/%max-page%)'
    s = one(s, 'name: "' + t + '"\n', title('paimai', t, t) + '\n')
    s = one(s, "patterns:\n  # Adds decorative glass pane borders (top and bottom rows)\n  - 'zauctionhouse-decoration'\n  # Adds pagination buttons (previous/next page)\n  - 'zauctionhouse-pagination'\n",
            "# 边框和翻页原来用的是公用的 pattern，为了加外观标记搬到下面 items 里（别的拍卖页面还用公用的）\npatterns: []\n")
    M = lambda i, k: '%scomponents:\n%s  custom-model-data:\n%s    strings: ["sg:jm_%s"]\n' % (i, i, i, k)
    kong = lambda i: i + 'item:\n' + M(i + '  ', 'kong') + i + '  material: LIGHT_BLUE_STAINED_GLASS_PANE\n' + i + '  name: "<white>"\n'
    add = "  decoration:\n    is-permanent: true\n    slots:\n      - '0-8'\n      - '45-53'\n" + kong('    ')
    for key, typ, slot, url, name, k in PANES.values():
        add += '  %s:\n    type: %s\n    is-permanent: true\n    slot: %d\n    item:\n%s      url: "%s"\n      name: "#ffd36b<bold>%s"\n      lore:\n        - "#fff2b3翻到%s。"\n        - ""\n        - "#8c8c8c• #ffd36b点击#fff2b3打开"\n    else:\n%s' % (key, typ, slot, M('      ', k), url, name, name, kong('      '))
    return one(s, '\nitems:\n', '\nitems:\n' + add)


def shop(s):
    return one(s, '  shop-title: "&8系统商店 &7» &0{category}"\n', '  shop-title: "&8系统商店 &7» &0{category}"\n  # 专属外观，要配合服务器材质包；没装包的玩家看到的还是原来的样子。false = 关掉\n  look: true\n')


def rpg(s):
    if re.search(r'^gui:', s, re.M): raise ValueError('SG-RPG config.yml 已经有 gui 段')
    return s.rstrip('\n') + '\n\n# ---------- 界面外观 ----------\n# /dh 的专属外观，要配合服务器材质包；没装包的玩家看到的还是原来的样子。false = 关掉\ngui:\n  look: true\n'
