"""桃源生活：二级菜单（zMenu 的 taoyuan.yml）和 SG-Shenghuo 的界面。标记和 changyong.py 一样按按钮名字认。"""
import icons
from jiemian import band, frame, line, tile
from menu import ROW, SX, SY, h, text
from renwuli import note


def taoyuan():
    im, d = frame(3); note(im, 0, 0, '种田赚钱之外，换个玩法', 'gongneng'); band(d, 1, 'gongneng'); text(im, (SX(0) + 5, SY(1) + 12), '桃源', 12, ROW['gongneng'][3], icons.LINE)
    text(im, (SX(6) + 12, SY(1) + 13), '鼠标放上去看说明', 10, ROW['gongneng'][2]); line(d, 2); return im


BACK = {'taoyuan': taoyuan}
_T = [('oak_boat', '远航商队', 'chuan', '商队', 'chuansong'), ('bowl', '茶馆牌桌', 'paizhuo', '茶馆', 'jinrong'), ('villager_spawn_egg', '桃源来客', 'keren', '来客', 'gongneng'), ('bone', '小伙伴', 'huoban', '小伙伴', 'cheng')]


def tiles(): return [(it, k, tile(s, n, r)) for it, k, s, n, r in _T]
