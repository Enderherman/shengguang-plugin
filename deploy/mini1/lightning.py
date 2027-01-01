"""街机厅局部施工，只写灯墙、站位、门头和原有 zc_arcade 门牌。"""
import json
from pathlib import Path


def install(blocks, holo, out, world):
    patch = {}
    for z, color in [(-71, 'cyan'), (-67, 'yellow'), (-63, 'magenta')]:
        for dz in range(-1, 2):
            for y in range(65, 68):
                patch[-16, y, z + dz] = 'blue_concrete'
            patch[-16, 68, z + dz] = 'sea_lantern' if dz == 0 else color + '_concrete'
            patch[-14, 65, z + dz] = color + '_carpet'
    for z in [-73, -69, -65, -61]:
        for y in range(65, 68):
            patch[-16, y, z] = 'polished_blackstone'
    for row, line in enumerate(['....##..', '...##...', '..####..', '...##...', '..#.....']):
        for col, pixel in enumerate(line):
            patch[-11, 74 - row, -71 + col] = 'ochre_froglight' if pixel == '#' else 'black_concrete'
    blocks.update(patch)
    holo['zc_arcade'] = [-9.5, 69.8, -67, [
        '&e&l⚡ 闪电九宫格', '&f站上地毯右键蓝格开局 · 蹲下右键约战',
        '&b30 秒点亮格 · 5 秒内点空机加入'], None]
    out = Path(out)
    commands = [f'execute in {world} run setblock {x} {y} {z} minecraft:{b}'
                for (x, y, z), b in patch.items()]
    (out / '街机厅增量.txt').write_text('\n'.join(commands) + '\n', encoding='utf-8')
    (out / '街机厅门牌.json').write_text(json.dumps({'zc_arcade': holo['zc_arcade']},
                                                ensure_ascii=False), encoding='utf-8')
