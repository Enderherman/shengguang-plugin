"""生存一区玩法平衡第二批：遗迹箱、旧物图鉴、钓鱼残片、称号「拾遗人」。兵器专精的名字见部署说明。

python -X utf8 -I apply.py <plugins 目录> [--write 备份目录]     要 PyYAML
旧内容对不上就整个停下，什么都不写。重启后生效。
"""
import os
import re
import shutil
import sys

import yaml

P = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = '2026-12-29-pingheng2.yml'
FILLER = """  filler: ["TORCH 4-12 0.4", "COAL 3-8 0.3", "IRON_INGOT 2-6 0.4", "ARROW 6-16 0.3", "EXPERIENCE_BOTTLE 2-6 0.4", "EMERALD 2-5 0.6", "DIAMOND 1-2 0.4", "NETHERITE_INGOT 1 0.02",
    "REDSTONE 4-12 0.3", "LAPIS_LAZULI 4-12 0.3", "NAME_TAG 1 0.08",
    # 吃的只留三样
    "BREAD 2-4 0.4", "GOLDEN_CARROT 1-4 0.3", "GOLDEN_APPLE 1 0.12",
    # 纹饰模板、唱片、头颅，留着装饰和收藏
    "SENTRY_ARMOR_TRIM_SMITHING_TEMPLATE 1 0.02", "DUNE_ARMOR_TRIM_SMITHING_TEMPLATE 1 0.02", "COAST_ARMOR_TRIM_SMITHING_TEMPLATE 1 0.02", "WILD_ARMOR_TRIM_SMITHING_TEMPLATE 1 0.02",
    "MUSIC_DISC_13 1 0.02", "MUSIC_DISC_CAT 1 0.02", "MUSIC_DISC_BLOCKS 1 0.02", "MUSIC_DISC_FAR 1 0.02",
    "SKELETON_SKULL 1 0.03", "ZOMBIE_HEAD 1 0.03", "CREEPER_HEAD 1 0.03"]"""
EXTRA = """  # 附魔书：按附魔台 min-level~max-level 级随机附，不出宝藏附魔
  book: { chance: 0.25, min-level: 20, max-level: 30 }
  # 开箱时跑的指令，写法「几率 指令」
  commands: ["0.1 sgquest treasure piece {player} 1"]
  # 每类遗迹一件旧物，开出来就点亮图鉴「遗迹旧物」
  relics:
    chance: 0.15
    items:
      surface: { icon: CLOCK, name: 停摆的怀表, text: "指针停在日落那一刻" }
      shallow: { icon: IRON_NUGGET, name: 矿工的铜哨, text: "吹不响了，边上刻着一个名字" }
      deep: { icon: ECHO_SHARD, name: 刻字的黑石片, text: "上面的字没人认得" }
      sky: { icon: FEATHER, name: 不落的羽毛, text: "松开手，它也不往下掉" }
      liquid: { icon: NAUTILUS_SHELL, name: 船长的海螺, text: "贴着耳朵能听见有人点名" }
      nether: { icon: BLAZE_POWDER, name: 不灭的炭火, text: "握着不烫，也从不熄" }
      end: { icon: POPPED_CHORUS_FRUIT, name: 倒生的紫果, text: "种不活，也烂不掉" }"""
ROW = """    jiuwu:
      name: 遗迹旧物
      hint: "开这类遗迹的宝箱，有机会找到它的旧物"
      reward: "&5技能经验券·中 ×2 &f和称号 &d&l[拾遗人]"
      commands: ["dh giveticket {player} zhong 2", "sgtitle give {player} shiyi"]
      cells: { jw_surface: 停摆的怀表, jw_shallow: 矿工的铜哨, jw_deep: 刻字的黑石片, jw_sky: 不落的羽毛, jw_liquid: 船长的海螺, jw_nether: 不灭的炭火, jw_end: 倒生的紫果 }"""
TITLE = """  shiyi:
    display: "&d&l[拾遗人]"
    how: "生存一区集齐七件遗迹旧物（/yewai tujian）\""""


def stop(why):
    sys.exit('停下，什么都没改：' + why)


def read(*rel):
    with open(os.path.join(P, *rel), encoding='utf-8', newline='') as f:
        return f.read()


def one(text, pattern, repl, what, want=1):
    new, n = re.subn(pattern, repl, text)
    if n != want:
        stop('%s 匹配到 %d 处' % (what, n))
    return new


def yewai():
    rel = ('SG-Yewai', 'config.yml')
    t = read(*rel)
    nl = '\r\n' if '\r\n' in t else '\n'
    fix = lambda x: x.replace('\n', nl)
    old = yaml.safe_load(t)
    if 'relics' in old['ruins'] or 'jiuwu' in old['codex']['rows'] or len(old['codex']['rows']) > 5:
        stop('SG-Yewai 已经改过，或图鉴没有空行')
    t = one(t, r'(?ms)^  filler: \[.*?\](?=\r?$)', lambda _: fix(FILLER + '\n' + EXTRA), 'filler')
    n = sum(x.startswith('SG_ShiPu_') for k in old['ruins']['kinds'].values() for x in k['loot'])
    if n < 4:
        stop('遗迹里的食谱只有 %d 条' % n)
    t = one(t, r'"(SG_ShiPu_\w+ 1) 0\.03"', r'"\1 0.07"', '食谱', n)
    # 别处（空投之类）也有同样写法，只改遗迹 deep、nether、end 三行
    t = one(t, r'(?m)^(    (?:deep|nether|end): +\{ loot: [^\r\n]*)"SG_HuiJi_JJ 1 0\.(?:08|15)"', r'\1"SG_HuiJi_JJ 1 0.25"', '进阶徽记', 3)
    t = one(t, r'(?m)^  all:(?=\r?$)', lambda _: fix(ROW) + nl + '  all:', '图鉴 all')
    new = yaml.safe_load(t)
    old['ruins']['filler'] = yaml.safe_load(FILLER)['filler']
    old['ruins'].update(yaml.safe_load(EXTRA))
    for k in old['ruins']['kinds'].values():
        k['loot'] = [re.sub(r'^(SG_ShiPu_\w+ 1) 0\.03$', r'\1 0.07', re.sub(r'^SG_HuiJi_JJ 1 0\.(08|15)$', 'SG_HuiJi_JJ 1 0.25', x)) for x in k['loot']]
    old['codex']['rows'].update(yaml.safe_load(ROW))
    if new != old:
        stop('SG-Yewai config.yml 改完对不上')
    return rel, t


def treasure():
    rel = ('SG-Quest', 'treasure.yml')
    t = read(*rel)
    return rel, one(t, r'(?m)^(  fishing-chance: )0\.04(?=\r?$)', r'\g<1>0.025', '钓鱼残片')


def title():
    rel = ('SG-Title', 'config.yml')
    t = read(*rel)
    nl = '\r\n' if '\r\n' in t else '\n'
    old = yaml.safe_load(t)
    if 'shiyi' in old['titles']:
        stop('已经有称号 shiyi')
    t = one(t, r'(?m)^  huangye:(?=\r?$)', lambda _: TITLE.replace('\n', nl) + nl + '  huangye:', '称号')
    old['titles'].update(yaml.safe_load(TITLE))
    if yaml.safe_load(t) != old:
        stop('SG-Title config.yml 改完对不上')
    return rel, t


files = [yewai(), treasure(), title()]
print('检查通过，要改 %d 个文件：%s' % (len(files), '，'.join('/'.join(r) for r, _ in files)))
if WRITE is None:
    sys.exit()
for rel, _ in files:
    if os.path.exists(os.path.join(WRITE, *rel)):
        stop('备份已经存在，像是写过一次了')
for rel, _ in files:
    dst = os.path.join(WRITE, *rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(os.path.join(P, *rel), dst)
for rel, text in files:
    f = os.path.join(P, *rel)
    with open(f + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
    os.replace(f + '.tmp', f)
ups = os.path.join(P, 'SG-Gengxin', 'updates')
if os.path.isdir(ups):
    shutil.copyfile(os.path.join(HERE, 'updates', LOG), os.path.join(ups, LOG))
print('已写入，备份在', WRITE)
