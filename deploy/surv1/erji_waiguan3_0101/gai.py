"""在线上原文件上加标记、开开关。只加外观，格子、说明、点了做什么都不动。按原来的换行符写回。"""
import re


def paihang(s):
    """排行榜菜单：标记是按钮名字的第一段，图在 sg-menu-caizhi/changyong.py。"""
    nl = '\r\n' if '\r\n' in s else '\n'; out, n = [], 0
    ls = s.split(nl)
    for i, l in enumerate(ls):
        out.append(l)
        if l != '    item:': continue
        name = re.sub('&.', '', next(x for x in ls[i:] if x.startswith('      name: ')).split('"')[1]).strip()
        mat = next(x for x in ls[i:] if x.startswith('      material: ')).split()[1]
        k = 'sg:jm_kong' if mat.endswith('_STAINED_GLASS_PANE') else 'sg:gl:' + re.split('[ ：]', name)[0]
        out += ['      components:', '        custom-model-data:', '          strings: ["%s"]' % k] + ['        enchantment-glint-override: false'] * (mat == 'EXPERIENCE_BOTTLE'); n += 1
    if n != 7 or 'components:' in s: raise ValueError('paihang.yml 按钮数不对 %d' % n)
    a = 'name: "&8圣光之城 · 排行榜"'
    if s.count(a) != 1: raise ValueError('paihang.yml 标题变了')
    return nl.join(out).replace(a, """name: "<lang_or:sg.paihang:'圣光之城 · 排行榜':'<white><font:sg:paihang><lang:sg.paihang.tu></font></white><#fff3b8>圣光之城 · 排行榜'>\"""")


def look(s):
    """插件的 config.yml：文件末尾加一段。"""
    nl = '\r\n' if '\r\n' in s else '\n'
    if re.search(r'(?m)^gui:', s): raise ValueError('config.yml 已经有 gui 段')
    return s.rstrip('\r\n') + nl * 2 + nl.join(['# ---------- 界面外观 ----------', '# 专属外观，要配合服务器材质包；没装包的玩家看到的还是原来的样子。false = 关掉', 'gui:', '  look: true', ''])
