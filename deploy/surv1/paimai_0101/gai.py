"""生存一区拍卖行内页。读 zAuctionHouse 目录，全部校验通过才写到新的输出目录。

python -m pip install ruamel.yaml
python gai.py <测试副本/plugins/zAuctionHouse> [输出目录]
省略输出目录只检查。输出只含 inventories 下的 12 个页面，不改输入、公用模板或管理员页面。
"""
import argparse
from io import StringIO
from pathlib import Path
import re

from ruamel.yaml import YAML


def read(path):
    yaml = YAML()
    yaml.preserve_quotes = True
    return yaml.load(path.read_text(encoding='utf-8-sig'))


def dump(doc):
    yaml = YAML()
    yaml.indent(mapping=2, sequence=4, offset=2)
    yaml.width = 4096
    out = StringIO()
    yaml.dump(doc, out)
    if YAML(typ='safe').load(out.getvalue()) != doc:
        raise ValueError('写回后内容不一致')
    return out.getvalue()


# 每个按钮按键名匹配，依次检查格子、类型、物品，再加标记。None 表示玩家商品。
GLASS = 'LIGHT_BLUE_STAINED_GLASS_PANE'
HEAD = 'PLAYER_HEAD'
DECOR = ('0-8,45-53', None, GLASS, 'kong')
BACK = ('decoration', 'back')
PAGES = ('decoration', 'pagination', 'back')
ONLY_BORDER = ('decoration',)
PATTERNS = {
    'decoration': {'decoration': DECOR},
    'pagination': {'previous': (48, 'PREVIOUS', HEAD, 'shang'),
                   'next': (50, 'NEXT', HEAD, 'xia')},
    'back': {'previous': (49, 'BACK', 'BARRIER', 'fanhui')},
}
CATEGORY = 'ZAUCTIONHOUSE_CATEGORY'
BOX = ('ZAUCTIONHOUSE_SHULKER_OPEN', 'SHULKER_BOX', 'pm_kan')
# 底图、公用模板、标记总数（含翻页的 else）、按钮表
MENUS = {
    'categories': ('pm_leibie', BACK, 11, {
        'all-items': (4, CATEGORY, 'CHEST', 'pm_all'),
        'blocks': (19, CATEGORY, 'GRASS_BLOCK', 'sd_blocks'),
        'weapons': (20, CATEGORY, 'DIAMOND_SWORD', 'pm_wuqi'),
        'armor': (21, CATEGORY, 'DIAMOND_CHESTPLATE', 'pm_hujia'),
        'tools': (22, CATEGORY, 'DIAMOND_PICKAXE', 'pm_gongju'),
        'consumables': (23, CATEGORY, 'GOLDEN_APPLE', 'pm_shiyao'),
        'resources': (24, CATEGORY, 'DIAMOND', 'pm_cailiao'),
        'enchanted-books': (25, CATEGORY, 'ENCHANTED_BOOK', 'pm_shu'),
        'misc': (31, CATEGORY, 'CHEST', 'pm_qita'),
    }),
    'history': ('pm_jilu', PAGES, 9, {
        'items': ('9-44', 'ZAUCTIONHOUSE_HISTORY_ITEMS', 'BARRIER', 'pm_zai'),
        'sort': (51, 'ZAUCTIONHOUSE_HISTORY_SORT', 'HOPPER', 'pm_paixu'),
    }),
    'sell-inventory': ('pm_shou', ONLY_BORDER, 7, {
        'show-item': ('9-44', 'ZAUCTIONHOUSE_SELL_SHOW_ITEM', 'BARRIER', 'pm_xuan'),
        'cancel': (45, 'ZAUCTIONHOUSE_SELL_CANCEL', 'RED_STAINED_GLASS_PANE', 'pm_quxiao'),
        'private-decrease': (48, 'ZAUCTIONHOUSE_SELL_PRICE', HEAD, 'pm_jian'),
        'select-economy': (49, 'ZAUCTIONHOUSE_SELL_ECONOMY', HEAD, 'pm_huobi'),
        'price-increase': (50, 'ZAUCTIONHOUSE_SELL_PRICE', HEAD, 'pm_jia'),
        'confirm': (53, 'ZAUCTIONHOUSE_SELL_CONFIRM', 'LIME_STAINED_GLASS_PANE', 'pm_shangjia'),
    }),
    'shulker-content': ('paimai', BACK, 6, {
        'content': ('9-44', 'ZAUCTIONHOUSE_SHULKER_CONTENT', 'BARRIER', 'pm_konghe'),
        'shulker-info': (4, 'ZAUCTIONHOUSE_SHULKER_INFO', 'SHULKER_BOX', 'pm_he'),
        'previous': (48, 'ZAUCTIONHOUSE_SHULKER_NAVIGATION', 'ARROW', 'pm_qian'),
        'next': (50, 'ZAUCTIONHOUSE_SHULKER_NAVIGATION', 'ARROW', 'pm_hou'),
    }),
}
for kind in ('combined', 'expired', 'purchased', 'selling'):
    buttons = {'items': ('9-44', 'ZAUCTIONHOUSE_' + kind.upper() + '_ITEMS', 'BARRIER', 'pm_kong')}
    if kind != 'combined':
        mark_name = 'pm_quanxia' if kind == 'selling' else 'pm_quhui'
        buttons['remove-all'] = (47, 'ZAUCTIONHOUSE_REMOVE_ALL_' + kind.upper(), 'CHEST', mark_name)
    MENUS[kind + '-items'] = ('pm_liebiao', PAGES, 7 if kind == 'combined' else 8, buttons)

for kind, action, suffix, key in (
    ('purchase', 'ZAUCTIONHOUSE_CONFIRM_PURCHASE', 'mai', 'confirm'),
    ('remove', 'ZAUCTIONHOUSE_CONFIRM_REMOVE_LISTED', 'xia', 'remove'),
):
    # 保留每侧的整组 slots，玻璃透明后露出跨格大按钮。show 和 item-content 绝不加标记。
    MENUS[f'confirms/{kind}-confirm'] = ('pm_' + suffix, (), 4, {
        key: ('0-2,9-11,18-20', action, 'GREEN_STAINED_GLASS_PANE', 'kong'),
        'deny': ('6-8,15-17,24-26', 'BACK', 'RED_STAINED_GLASS_PANE', 'kong'),
        'decoration': ('3-5,12,14,21-23', None, GLASS, 'kong'),
        'show': (13, 'ZAUCTIONHOUSE_SHOW', None, None),
        'shulker': (4, *BOX),
    })
    MENUS[f'confirms/{kind}-inventory-confirm'] = ('pm_duo' + suffix, ONLY_BORDER, 4, {
        'item-content': ('9-44', 'ZAUCTIONHOUSE_ITEM_CONTENT', None, None),
        'confirm': ('46-48', action, 'GREEN_STAINED_GLASS_PANE', 'kong'),
        'deny': ('50-52', 'BACK', 'RED_STAINED_GLASS_PANE', 'kong'),
        'shulker': (49, *BOX),
    })


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def slots(values):
    result = []
    for value in values:
        parts = str(value).split('-')
        a, b = int(parts[0]), int(parts[-1])
        check(len(parts) <= 2 and 0 <= a <= b < 54, f'格子范围不对 {value}')
        result.extend(range(a, b + 1))
    return result


def mark(item, material, name):
    actual = item.get('material', HEAD if item.get('url') else None)
    check(actual == material, f'{name} 物品应为 {material}，实际 {actual}')
    if 'components' not in item:
        item['components'] = {}
        if hasattr(item, 'move_to_end'):
            item.move_to_end('components', last=False)
    components = item['components']
    check('custom-model-data' not in components and 'custom-model-data' not in item,
          f'{name} 已有标记')
    components['custom-model-data'] = {'strings': ['sg:jm_' + name]}
    if material == 'ENCHANTED_BOOK':
        components['enchantment-glint-override'] = False


def decorate(items, specs):
    check(set(items) == set(specs), f'按钮键名不符 {set(items) ^ set(specs)}')
    count = 0
    for key, (position, typ, material, name) in specs.items():
        btn = items[key]
        check(btn.get('type') == typ, f'{key} 类型不对')
        check(('slot' in btn) != ('slots' in btn), f'{key} 格子定义不对')
        check(slots(btn.get('slots', [btn.get('slot')])) == slots(str(position).split(',')),
              f'{key} 格子不对')
        if name is None:
            check('item' not in btn, f'{key} 商品显示结构已变')
            continue
        mark(btn['item'], material, name)
        count += 1
        if typ in ('PREVIOUS', 'NEXT'):
            mark(btn['else']['item'], GLASS, 'kong')
            count += 1
        elif typ == 'ZAUCTIONHOUSE_HISTORY_ITEMS':
            check(slots(btn['else']['slots']) == [22], '空记录格子不对')
            mark(btn['else']['item'], 'BARRIER', 'pm_wu')
            count += 1
        else:
            check('else' not in btn, f'{key} 多了未处理的备用按钮')
        if position == '9-44':
            slot_key = 'loading-slot' if typ == 'ZAUCTIONHOUSE_HISTORY_ITEMS' else 'empty-slot'
            check(btn.get(slot_key) == 22, f'{key} 占位格子不对')
    return count


def title(bg, original):
    # 只去掉开头的颜色码，保留线上原文、页码和潜影盒序号。
    plain = re.sub(r'^(?:#[0-9a-fA-F]{6}|[&§][0-9a-fA-F]|<#[0-9a-fA-F]{6}>)+', '', original)
    check(plain and not re.search(r"[<>'\\]|[&§][0-9a-fA-F]|#[0-9a-fA-F]{6}", plain),
          f'标题格式需要核对 {original}')
    return (f"<lang_or:sg.{bg}:'{plain}':'<white><font:sg:{bg}><lang:sg.{bg}.tu>"
            f"</font></white><#fff3b8>{plain}'>")


def convert(root, menu):
    bg, patterns, expected, specs = MENUS[menu]
    doc = read(root / 'inventories' / (menu + '.yml'))
    check(doc['size'] == (54 if patterns else 27), '大小不对')
    check(doc.get('patterns', []) == ['zauctionhouse-' + p for p in patterns], '公用模板不符')
    doc['name'] = title(bg, doc['name'])
    items = doc['items']
    count = decorate(items, specs)
    # 按原顺序放在自身按钮前，确保上架、分类等覆盖边框。两个 previous 分开命名。
    if patterns:
        doc['patterns'] = []
        # 清掉旧模板列表附带的行间注释，避免写回时与首个内联按钮挤在同一行。
        doc.ca.items.pop('patterns', None)
        doc.ca.items.pop('items', None)
    index = 0
    for p in patterns:
        template = YAML(typ='safe').load(root / 'patterns' / (p + '.yml'))
        check(template['name'] == 'zauctionhouse-' + p and template['size'] == 54, f'{p} 模板不符')
        buttons = template['items']
        count += decorate(buttons, PATTERNS[p])
        for key, button in buttons.items():
            check(button['is-permanent'] is True, f'{p} {key} 非常驻按钮')
            items.insert(index, f'sg-{p}-{key}', button)
            index += 1
    check(count == expected, f'应标记 {expected} 处，实际 {count} 处')
    return dump(doc), count


def run(root, output=None):
    changes = {}
    for menu in MENUS:
        try:
            changes[menu], count = convert(root, menu)
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f'{menu}.yml 校验失败，未输出文件。{exc}') from exc
        print(f'{menu}.yml　标题 1 处，物品 {count} 处')
    if output:
        output.mkdir(exist_ok=False)
        (output / 'inventories' / 'confirms').mkdir(parents=True)
        for menu, text in changes.items():
            (output / 'inventories' / (menu + '.yml')).write_text(text, encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path, nargs='?')
    args = parser.parse_args()
    run(args.root, args.output)
