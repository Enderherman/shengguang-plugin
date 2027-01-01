"""主菜单「共建」换成「桃源生活」，任务活动行加「远航商队」「桃源来客」。按原来的换行符写回。"""
import re
BTN = '''  taoyuan:
    slot: 37
    item:
      components:
        custom-model-data:
          strings: ["sg:cd_taoyuan"]
      material: CHERRY_SAPLING
      name: "&d&l桃源生活"
      lore:
        - "&f共建桃花源：一起交材料盖新房子"
        - "&f远航商队：装一船货派出去，带东西回来"
        - "&f桃源来客：客人上门，帮忙就涨交情"
        - "&f茶馆牌桌、小伙伴也在里面"
        - ""
        - "&e点击打开"
    actions:
      - type: inventory
        inventory: "taoyuan"'''
LINKS = '''    shangdui:
      slot: 38
      icon: OAK_BOAT
      name: "&b&l远航商队"
      lore:
@SHANGDUI
      - ""
      - "&e点击打开 &f(/shangdui)"
      command: "shangdui"
    laike:
      slot: 44
      icon: VILLAGER_SPAWN_EGG
      name: "&a&l桃源来客"
      lore:
@LAIKE
      - ""
      - "&e点击打开 &f(/laike)"
      command: "laike"'''


def lore(key, pad):
    """说明文字只写在 shuoming.txt 一处：[名字] 下面一行一条。"""
    import os
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shuoming.txt'), encoding='utf8').read()
    return '\n'.join('%s- "%s"' % (pad, x) for x in t.split('[%s]\n' % key)[1].split('\n[')[0].strip().split('\n'))


def nl(s): return '\r\n' if '\r\n' in s else '\n'


def caidan(s):
    n = nl(s); t = s.replace(n, '\n')
    m = re.findall(r'(?ms)^  gongjian:\n.*?(?=^  yutu:\n)', t)
    if len(m) != 1 or 'slot: 37' not in m[0] or 'taoyuan' in t: raise ValueError('caidan.yml 里的共建按钮和预想的不一样')
    return t.replace(m[0], BTN + '\n').replace('\n', n)


def quest(s):
    n = nl(s); t = s.replace(n, '\n'); a = '      right-command: "yewai go"\n'
    if t.count(a) != 1 or 'shangdui' in t: raise ValueError('SG-Quest config.yml 的 links 和预想的不一样')
    return t.replace(a, a + LINKS.replace('@SHANGDUI', lore('商队', '      ')).replace('@LAIKE', lore('来客', '      ')) + '\n').replace('\n', n)


def taoyuan():
    """二级菜单 taoyuan.yml，整个是新文件。"""
    o = ['# 桃源生活（2027-01 起，从总菜单 37 号格点进来）。改完 /zm reload；改按钮名字要同时出新材质包',
         '''name: "<lang_or:sg.taoyuan:'圣光之城 · 桃源生活':'<white><font:sg:taoyuan><lang:sg.taoyuan.tu></font></white><#fff3b8>圣光之城 · 桃源生活'>"''', 'size: 27', 'items:',
         '  background:', '    slots: [0,1,2,3,4,5,6,7,8,9,15,16,17,19,20,21,22,23,24,25]', '    item:', '      components:', '        custom-model-data:', '          strings: ["sg:jm_kong"]', '      material: GRAY_STAINED_GLASS_PANE', '      name: "&r"']
    for k, slot, mat, name, key, cmd in (('gongjian', 10, 'CHERRY_SAPLING', '&d&l共建桃花源', '共建', 'gongjian'), ('shangdui', 11, 'OAK_BOAT', '&b&l远航商队', '商队', 'shangdui'), ('chaguan', 12, 'BOWL', '&6&l茶馆牌桌', '茶馆', 'chaguan'),
                                         ('laike', 13, 'VILLAGER_SPAWN_EGG', '&a&l桃源来客', '来客', 'laike'), ('huoban', 14, 'BONE', '&e&l小伙伴', '小伙伴', 'huoban'), ('back', 18, 'ARROW', '&f&l返回主菜单', '', ''), ('close', 26, 'BARRIER', '&c&l关闭', '', '')):
        o += ['  %s:' % k, '    slot: %d' % slot, '    item:', '      components:', '        custom-model-data:', '          strings: ["sg:gl:%s"]' % re.sub('&.', '', name), '      material: ' + mat, '      name: "%s"' % name]
        if key: o += ['      lore:', lore(key, '        '), '        - ""', '        - "&e点击打开 &f(/%s)"' % cmd]
        o += ['    actions:']
        if cmd: o += ['      - type: close', '      - type: player-command', '        commands:', '          - "%s"' % cmd]
        elif k == 'back': o += ['      - type: inventory', '        inventory: "caidan"']
        else: o += ['      - type: close']
    return '\n'.join(o) + '\n'
