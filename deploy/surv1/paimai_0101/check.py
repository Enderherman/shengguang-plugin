"""用原版 4.0.1.6 样例或线上副本核对转换前后语义、包内标记和失败保护。用法见 README。"""
import argparse
import json
from pathlib import Path
from shutil import copy2
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from ruamel.yaml import YAML

import gai


def verify_item(button, pack):
    """去掉脚本增加的外观，再和原按钮比对。"""
    item = button.get('item')
    if not item:
        return 0
    components = item['components']
    tag, = components.pop('custom-model-data')['strings']
    material = item.get('material', 'PLAYER_HEAD').lower()
    model = json.loads(pack.read(f'assets/minecraft/items/{material}.json'))['model']
    assert model['property'] == 'minecraft:custom_model_data'
    assert sum(c['when'] == tag for c in model['cases']) == 1, (material, tag)
    if material == 'enchanted_book':
        assert components.pop('enchantment-glint-override') is False
    if not components:
        del item['components']
    return 1


def verify(root, output, pack):
    lang = json.loads(pack.read('assets/sg/lang/zh_cn.json'))
    files = list(output.rglob('*.yml'))
    assert len(files) == len(gai.MENUS) == 12
    total = 0
    for path in files:
        original = gai.read(root / path.relative_to(output))
        result = gai.read(path)
        count = 0
        for btn in result['items'].values():
            count += verify_item(btn, pack)
            if 'else' in btn:
                count += verify_item(btn['else'], pack)
        total += count
        bg, _, expected, _ = gai.MENUS[path.relative_to(output / 'inventories').with_suffix('').as_posix()]
        assert count == expected
        assert lang['sg.' + bg] == '%s' and lang['sg.' + bg + '.tu']
        assert result['name'] == gai.title(bg, original['name'])
        result['name'] = original['name']
        for name in original.get('patterns', []):
            p = name.removeprefix('zauctionhouse-')
            for key, button in gai.read(root / 'patterns' / (p + '.yml'))['items'].items():
                assert result['items'].pop(f'sg-{p}-{key}') == button
        if original.get('patterns'):
            assert result['patterns'] == []
            result['patterns'] = original['patterns']
        assert result == original, path
    print(f'{len(files)} 个页面，{total} 处标记均有对应模型，原有按钮和模板字段一致')


def expect_stop(root, output):
    try:
        gai.run(root, output)
    except ValueError as e:
        print('如期拒绝', e)
    else:
        raise AssertionError('应在写入前停止')
    assert not output.exists()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('pack', type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as tmp, ZipFile(args.pack) as pack:
        output = Path(tmp) / 'out'
        gai.run(args.root, output)
        verify(args.root, output, pack)
        expect_stop(output, Path(tmp) / 'again')
        # 只在临时目录破坏最后一页。即使前 11 页通过也不应输出任何文件。
        bad = Path(tmp) / 'bad'
        for folder, names in [('patterns', gai.PATTERNS), ('inventories', gai.MENUS)]:
            for name in names:
                path = Path(folder) / (name + '.yml')
                (bad / path).parent.mkdir(exist_ok=True, parents=True)
                copy2(args.root / path, bad / path)
        last = bad / 'inventories/confirms/remove-inventory-confirm.yml'
        data = gai.read(last)
        data['items']['confirm']['slots'] = ['45-47']
        YAML().dump(data, last)
        expect_stop(bad, Path(tmp) / 'partial')
