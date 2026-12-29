"""聊天前缀开关（SG-Title 1.2.0）：公会、军衔、婚姻由玩家自己选显示不显示。

python -X utf8 -I apply.py <dev 目录> <lobby|sky1|acid1|surv1> [--write 备份目录]     要 PyYAML
改四样：SG-Title/config.yml 加 chat-parts；SG-Hub/config.yml 聊天格式；主菜单「个人信息」加右键；surv1 放更新日志。
jar 放进 plugins/update，文件名和线上现有的一样。对不上就停下，什么都不写。重启才生效，重启前不要重载 zMenu、SG-Hub、SG-Title、SG-Gengxin。
小游戏服聊天里本来就没有这三样，不用放。
"""
import glob
import os
import re
import shutil
import sys

import yaml

DEV, SRV = sys.argv[1], sys.argv[2]
WRITE = os.path.join(sys.argv[sys.argv.index('--write') + 1], SRV) if '--write' in sys.argv else None
P = os.path.join(DEV, SRV, 'plugins')
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = '2026-12-29-qianzhui.yml'

HAS = {'lobby': ['rank'], 'sky1': ['guild', 'rank', 'marry'], 'acid1': ['rank', 'marry'], 'surv1': ['guild', 'rank', 'marry']}[SRV]
OLD = {'guild': '%sgguild_chat_name%', 'rank': '%sgrank_prefix% ', 'marry': '%marriagemaster_ismarried% '}
PART = {
    'guild': '  guild: {name: "公会名称", icon: SHIELD, text: "%sgguild_chat_name%", default: true}\n',
    'rank': '  rank: {name: "军衔等级", icon: GOLDEN_SWORD, text: "%sgrank_prefix% ", default: true}\n',
    'marry': '  marry: {name: "已婚/未婚", icon: POPPY, text: "%marriagemaster_ismarried% ", default: false}\n',
}
HEAD = ('\n# 聊天里名字前面、玩家能自己开关的几段（/qianzhui）。SG-Hub 的聊天格式里写 %sgtitle_chat_<id>%，关掉就是空\n'
        '# text 是显示的内容（带末尾空格）；default 是没设置过的人显示不显示。各区只写本区有的\nchat-parts:\n')
OLD_HINT, HINT = '&e点击更换称号', '&e左键换称号，右键设置聊天前缀'
CLICK = """    click-requirement:
      left:
        clicks:
          - LEFT
          - SHIFT_LEFT
        requirements: []
        success:
          - type: close
          - type: player-command
            commands:
              - "chenghao"
      right:
        clicks:
          - RIGHT
          - SHIFT_RIGHT
        requirements: []
        success:
          - type: close
          - type: player-command
            commands:
              - "qianzhui"
"""


def stop(why):
    sys.exit(SRV + ' 停下，什么都没改：' + why)


def read(*rel):
    with open(os.path.join(P, *rel), encoding='utf-8', newline='') as f:
        raw = f.read()
    return raw.replace('\r\n', '\n'), '\r\n' if '\r\n' in raw else '\n'


def title():
    rel = ('SG-Title', 'config.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    if 'chat-parts' in want:
        stop('SG-Title 已经有 chat-parts')
    add = HEAD + ''.join(PART[i] for i in HAS)
    want.update(yaml.safe_load(add))
    t = t.rstrip('\n') + '\n' + add
    if yaml.safe_load(t) != want:
        stop('SG-Title config.yml 改完对不上')
    return rel, t.replace('\n', nl)


def hub():
    rel = ('SG-Hub', 'config.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    old = want['chat']['format']
    new = old
    for i in HAS:
        if new.count(OLD[i]) != 1:
            stop('聊天格式里没找到 ' + OLD[i])
        new = new.replace(OLD[i], '%sgtitle_chat_' + i + '%')
    if t.count(old) != 1:
        stop('聊天格式不止一处')
    t = t.replace(old, new)
    want['chat']['format'] = new
    if yaml.safe_load(t) != want:
        stop('SG-Hub config.yml 改完对不上')
    return rel, t.replace('\n', nl)


def menu():
    rel = ('zMenu', 'inventories', 'caidan.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    info = want['items']['info']
    if [a.get('commands') for a in info['actions']] != [None, ['chenghao']] or info['item']['lore'][-1] != OLD_HINT:
        stop('「个人信息」和预想的不一样')
    m = re.search(r'(?m)^  info:\n(?:(?:    .*)?\n)+', t)
    if not m:
        stop('找不到「个人信息」')
    b = m[0]
    gap = b[len(b.rstrip('\n')) + 1:]
    s, n = re.subn(r'(?ms)^    actions:\n.*\Z', lambda _: CLICK + gap, b)
    if n != 1 or s.count(OLD_HINT) != 1:
        stop('「个人信息」的写法和预想的不一样')
    t = t[:m.start()] + s.replace(OLD_HINT, HINT) + t[m.end():]
    info['item']['lore'][-1] = HINT
    del info['actions']
    info.update(yaml.safe_load(CLICK))
    if yaml.safe_load(t) != want:
        stop('主菜单改完对不上')
    return rel, t.replace('\n', nl)


files = [title(), hub()] + ([menu()] if SRV != 'lobby' else [])
jars = [os.path.basename(j) for j in glob.glob(os.path.join(P, 'SG-Title-*.jar'))]
if len(jars) != 1:
    stop('SG-Title 的 jar 不是正好一个：%s' % jars)
print(SRV, '检查通过，要改：' + '，'.join('/'.join(r) for r, _ in files) + '；jar → update/' + jars[0])
if WRITE is None:
    sys.exit()
if os.path.exists(WRITE):
    stop('备份目录已经存在，像是写过一次了')
for rel, _ in files + [((jars[0],), None)]:
    dst = os.path.join(WRITE, *rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(os.path.join(P, *rel), dst)
for rel, text in files:
    f = os.path.join(P, *rel)
    with open(f + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
    os.replace(f + '.tmp', f)
os.makedirs(os.path.join(P, 'update'), exist_ok=True)
shutil.copyfile(os.path.join(HERE, 'bin', 'SG-Title-1.2.0.jar'), os.path.join(P, 'update', jars[0]))
if SRV == 'surv1':
    shutil.copyfile(os.path.join(HERE, 'updates', LOG), os.path.join(P, 'SG-Gengxin', 'updates', LOG))
print('已写入，备份在', WRITE)
