"""新手引导（SG-Quest 1.8.0）：新手页、上方提示、自动发奖；主菜单任务和个人信息对调；领地皮送床。

python -X utf8 -I apply.py <plugins 目录> [--write 备份目录]     要 PyYAML
旧内容对不上就整个停下，什么都不写。重启后生效；重启前不要 zm reload、sgquest reload、sggengxin reload。
jar 单独拷到 plugins\\update\\，文件名要和线上现在用的 jar 一样。
"""
import copy
import os
import re
import shutil
import sys

import yaml

P = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = '2026-12-30-xinshou.yml'
RENWU = '''  renwu:
    slot: 4
    item:
      material: WRITABLE_BOOK
      glow: true
      name: "&e&l生存任务 · 每日委托"
      lore:
        - "&6不知道干啥？点这里"
        - "&f现在该做：&a%sgquest_now%"
        - "&f没领的奖励：&e%sgquest_ready% &f份"
        - ""
        - "&f安家落户 → 深入地下 → 下界远征 → 终末之地"
        - "&f探险家、技能、每日委托"
        - "&f远征悬赏 · 地皮评选 · 野外奇遇 · 钓鱼大赛 · 藏宝图也在里面"
        - "&f新手教程：&e/xinshou"
        - ""
        - "&e点击打开 &f(/renwu)"
    actions:
      - type: close
      - type: player-command
        commands:
          - "renwu"
'''


def stop(why):
    sys.exit('停下，什么都没改：' + why)


def read(*rel):
    with open(os.path.join(P, *rel), encoding='utf-8', newline='') as f:
        raw = f.read()
    return raw.replace('\r\n', '\n'), '\r\n' if '\r\n' in raw else '\n'


def sub(text, pattern, repl, what):
    new, n = re.subn(pattern, lambda m: repl, text, flags=re.M)
    if n != 1:
        stop('%s 匹配到 %d 处' % (what, n))
    return new


def done(rel, text, nl, want):
    if yaml.safe_load(text) != want:
        stop('/'.join(rel) + ' 改完对不上')
    return rel, text.replace('\n', nl)


def config():
    rel = ('SG-Quest', 'config.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    with open(os.path.join(HERE, 'guide.yml'), encoding='utf-8') as f:
        new = f.read()
    if set(want.get('guide', {})) != {'enabled', 'chapter', 'new-days', 'delay-ticks', 'welcome', 'buttons', 'steps'}:
        stop('SG-Quest config.yml 的 guide 和预想的不一样')
    want['guide'] = yaml.safe_load(new)['guide']
    # guide 段：上面可能有一行说明，到下一个顶格的行为止
    return done(rel, sub(t, r'(?:^# -+ 新人引导[^\n]*\n)?^guide:\n(?:(?:[ ][^\n]*)?\n)+', new, 'guide 段'), nl, want)


def quests():
    rel = ('SG-Quest', 'quests.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    q = want['chapters']['anjia']['quests']
    if q['dipi']['reward'] != {'money': 300, 'items': ['BREAD 16']} or '&f在建筑世界自己的地皮上放张床睡一觉' not in q['chuang']['desc']:
        stop('第一章前两步和预想的不一样')
    want = copy.deepcopy(want)
    q = want['chapters']['anjia']['quests']
    q['dipi']['reward']['items'].append('WHITE_BED 1')
    q['chuang']['desc'][1] = '&f把送的床放在自己地皮上，右键点一下，白天也行'
    m = re.search(r'(?ms)^  anjia:\n.*?(?=^  \w+:\n)', t)
    a = sub(m[0], r"^( +)- BREAD 16\n", '@@BED@@', '面包奖励')
    ind = re.search(r'(?m)^( +)- BREAD 16$', m[0])[1]
    a = a.replace('@@BED@@', ind + '- BREAD 16\n' + ind + '- WHITE_BED 1\n')
    a = sub(a, r"&f在建筑世界自己的地皮上放张床睡一觉", '&f把送的床放在自己地皮上，右键点一下，白天也行', '安家说明')
    return done(rel, t[:m.start()] + a + t[m.end():], nl, want)


def menu():
    rel = ('zMenu', 'inventories', 'caidan.yml')
    t, nl = read(*rel)
    want = yaml.safe_load(t)
    it = want['items']
    if it['renwu']['slot'] != 49 or it['info']['slot'] != 4 or [k for k, v in it.items() if v.get('slot') in (4, 49)] != ['info', 'renwu']:
        stop('主菜单 4、49 号格和预想的不一样')
    it['info']['slot'] = 49
    it['renwu'] = yaml.safe_load('items:\n' + RENWU)['items']['renwu']
    t = sub(t, r'^  info:\n    slot: 4\n', '  info:\n    slot: 49\n', '个人信息')
    t = sub(t, r'^  renwu:\n(?:    [^\n]*\n)+', RENWU, '生存任务')
    return done(rel, t, nl, want)


out = [config(), quests(), menu()]
log = os.path.join(P, 'SG-Gengxin', 'updates', LOG)
if os.path.exists(log):
    stop('更新日志已经放过')
if not os.path.isdir(os.path.dirname(log)):
    stop('没有 SG-Gengxin/updates')
print('核对通过：' + '，'.join('/'.join(r) for r, _ in out))
if WRITE:
    if os.path.exists(WRITE):
        stop('备份目录已经存在 ' + WRITE)
    for rel, _ in out:
        b = os.path.join(WRITE, *rel)
        os.makedirs(os.path.dirname(b), exist_ok=True)
        shutil.copy2(os.path.join(P, *rel), b)
    for rel, text in out:
        path = os.path.join(P, *rel)
        with open(path + '.tmp', 'w', encoding='utf-8', newline='') as f:
            f.write(text)
        os.replace(path + '.tmp', path)
    shutil.copyfile(os.path.join(HERE, 'updates', LOG), log)
    print('已写入，旧文件备份在 ' + WRITE)
