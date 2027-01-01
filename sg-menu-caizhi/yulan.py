"""不开游戏，把底图和按钮拼成一张图看效果：
  python sg-menu-caizhi/yulan.py 底图名 "4=pm_fenlei 45=pm_guoqi 49=排行" 输出.png [示例标题]
用 13=@diamond 模拟商品格。标题和商品仅供离线预览。
格子号从 0 数，左上角是 0。按钮写 jiemian.py 的标记名，或 guanli / renwuli / changyong / shenghuo 里的按钮名字；名字后加 ! 是「正在看」。
  python sg-menu-caizhi/yulan.py list      列出全部底图名和按钮名
"""
import pathlib, sys, zipfile
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / '材质包')]
from PIL import Image
import changyong, chubao, guanli, jiemian, renwuli, shenghuo
from menu import GH, NAVY0, SX, SY, UP, h, text

jiemian.JAR = zipfile.ZipFile(chubao.client())
GROUPS = (guanli, renwuli, changyong, shenghuo)
BACK = {k: v for m in (jiemian, *GROUPS) for k, v in m.BACK.items()}
BTN = {k: (im, on) for k, (im, on, _) in jiemian.tiles().items()}
for m in GROUPS:
    for _, name, im in m.tiles(): BTN.setdefault(name, (im, None))

if sys.argv[1:] == ['list']:
    print('底图：', ' '.join(BACK)); print('按钮：', ' '.join(BTN)); sys.exit()
if len(sys.argv) not in (4, 5): sys.exit(__doc__)
im = BACK[sys.argv[1]]()
if len(sys.argv) == 5:
    text(im, (SX(0), UP * 2 + 12), sys.argv[4], 12, GH, NAVY0)
for pair in sys.argv[2].split():
    slot, name = pair.split('=', 1); s = int(slot); on = name.endswith('!') and name[:-1] in BTN
    if name.startswith('@'):
        im.alpha_composite(jiemian.tex(name[1:]).resize((32, 32), 0), (SX(s % 9) + 2, SY(s // 9) + 2))
        continue
    a, b = BTN[name[:-1] if on else name]
    im.alpha_composite(b or a if on else a, (SX(s % 9) + 2, SY(s // 9) + 2))
bg = Image.new('RGBA', im.size, h('6d8a5c')); bg.alpha_composite(im)
bg.resize((bg.width * 3, bg.height * 3), 0).save(sys.argv[3]); print('存到', sys.argv[3])
