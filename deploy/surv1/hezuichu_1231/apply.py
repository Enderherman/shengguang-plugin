"""鹤嘴锄：把 hezui_chu 加进线上 gear.yml，放更新日志。jar 另外放 plugins\\update。
python -X utf8 -I apply.py <plugins 目录> [--write 备份目录]    要 PyYAML。对不上就停下，什么都不写。重启后生效。"""
import os, shutil, sys
import yaml

P = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
HERE = os.path.dirname(os.path.abspath(__file__))
MARK = '# 钓鱼小概率额外钓到刷怪战利品'
LOG = '2026-12-31-hezuichu.yml'
PIECE = '''  # 鹤嘴锄（2026-12-31 用户定，照匠魂）：斧、铲、锄三合一。mining-speed 挖掘速度（原版下界合金 9），对新买和找回的生效。
  # look 没装材质包时看到的原版物品；look-data 是材质包里认的标记（custom_model_data）
  hezui_chu:    { tier: 5, slot: TRINKET, material: NETHERITE_HOE, name: 鹤嘴锄, gold: 60000, cost: {}, ability: MATTOCK, menu-page: gongju, menu-slot: 42,
                  attack-damage: 7, attack-speed: 0.9,
                  params: { mining-speed: 9.9, look: [copper_pickaxe], look-data: ["sg:hezuichu"],
                            own-plot-worlds: [jianzhu], own-res-worlds: [lingdi, lingdi_nether, lingdi_the_end] },
                  description: ["&e斧子、铲子、锄头合成一把", "&7右键锄地，潜行 + 右键铲土径", "&7对着原木右键剥树皮，对着铜块刮锈、去蜡",
                                "&7不能当镐：石头和矿石挖不动", "&7可以自己附效率、时运、精准采集"] }

'''
gear = os.path.join(P, 'SG-RPG', 'gear.yml')
raw = open(gear, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in raw else '\n'
t = raw.replace('\r\n', '\n')
old = yaml.safe_load(t)
if 'hezui_chu' in old['pieces'] or t.count(MARK) != 1:
    sys.exit('停下，什么都没改：已经加过，或找不到插入的位置')
new = t.replace(MARK, PIECE.rstrip('\n') + '\n\n' + MARK)
got = yaml.safe_load(new)
piece = got['pieces'].pop('hezui_chu')
if got != old or piece['gold'] != 60000:
    sys.exit('停下，什么都没改：加完和预期对不上')
print('检查通过，现有', len(old['pieces']), '件，加 1 件')
if WRITE is None:
    sys.exit()
bak = os.path.join(WRITE, 'SG-RPG', 'gear.yml')
if os.path.exists(bak):
    sys.exit('停下：备份已经存在，像是写过一次了')
os.makedirs(os.path.dirname(bak))
shutil.copy2(gear, bak)
with open(gear + '.tmp', 'w', encoding='utf-8', newline='') as f:
    f.write(new.replace('\n', nl))
os.replace(gear + '.tmp', gear)
shutil.copyfile(os.path.join(HERE, 'updates', LOG), os.path.join(P, 'SG-Gengxin', 'updates', LOG))
print('已写入，备份在', WRITE)
