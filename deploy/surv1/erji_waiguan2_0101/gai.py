"""在线上原文件上加标记、开开关。只加外观，格子、说明、点了做什么都不动。按原来的换行符写回。"""
import re


def gonghui(s):
    """公会菜单：标记是按钮名字的第一段（和 shared/look 的 Look.auto 一样），图在 sg-menu-caizhi/guanli.py。"""
    nl = '\r\n' if '\r\n' in s else '\n'; out, n = [], 0
    ls = s.split(nl)
    for i, l in enumerate(ls):
        out.append(l)
        if l != '    item:': continue
        name = next(x for x in ls[i:] if x.startswith('      name: ')).split('"')[1]
        name = re.sub('&.', '', name).strip(); key = re.split('[ ：]', name)[0]
        mat = next(x for x in ls[i:] if x.startswith('      material: ')).split()[1]
        k = 'sg:jm_kong' if mat.endswith('_STAINED_GLASS_PANE') else 'sg:gl:' + ('本会' if key.startswith('%') else key)
        # 已经有 components 的接在它下面
        j = i + 1; own = False
        while j < len(ls) and ls[j].startswith('      '):
            own |= ls[j] == '      components:'; j += 1
        add = ['        custom-model-data:', '          strings: ["%s"]' % k]
        if own: ls[ls.index('      components:', i)] += nl + nl.join(add)
        else: out += ['      components:'] + add
        n += 1
    if n != 33: raise ValueError('gonghui.yml 按钮数不对 %d' % n)
    a = 'name: "&8公会"'
    if s.count(a) != 1: raise ValueError('gonghui.yml 标题变了')
    return nl.join(out).replace(a, """name: "<lang_or:sg.gonghui:'公会':'<white><font:sg:gonghui><lang:sg.gonghui.tu></font></white><#fff3b8>公会'>\"""")


def qiandao(s):
    nl = '\r\n' if '\r\n' in s else '\n'
    if len(re.findall(r'(?m)^gui:\r?$', s)) != 1 or re.search(r'(?m)^  look:', s): raise ValueError('SG-Sign config.yml 的 gui 段不对')
    return s.replace(nl + 'gui:' + nl, nl + 'gui:' + nl + '  # 专属外观，要配合服务器材质包；没装包的玩家看到的还是原来的样子。false = 关掉' + nl + '  look: true' + nl)


def look(s):
    """抽奖、地皮和领地、公会插件：文件末尾加一段。"""
    nl = '\r\n' if '\r\n' in s else '\n'
    if re.search(r'(?m)^gui:', s): raise ValueError('config.yml 已经有 gui 段')
    return s.rstrip('\r\n') + nl * 2 + nl.join(['# ---------- 界面外观 ----------', '# 专属外观，要配合服务器材质包；没装包的玩家看到的还是原来的样子。false = 关掉', 'gui:', '  look: true', ''])
