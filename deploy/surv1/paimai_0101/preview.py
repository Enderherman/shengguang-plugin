"""调用已有 yulan.py 重画全部页面。示例标题和商品只出现在预览里。"""
from pathlib import Path
import subprocess
import sys

from gai import MENUS

HERE = Path(__file__).resolve().parent
TOOL = HERE.parents[2] / 'sg-menu-caizhi/yulan.py'
PICS = HERE / 'preview'
PICS.mkdir(exist_ok=True)


def draw(menu, title, buttons, suffix=''):
    bg = MENUS[menu][0]
    target = PICS / (menu.split('/')[-1] + suffix + '.png')
    subprocess.run([sys.executable, str(TOOL), bg, buttons, str(target), title], check=True)


draw('categories', '物品分类', '4=pm_all 19=sd_blocks 20=pm_wuqi 21=pm_hujia 22=pm_gongju '
     '23=pm_shiyao 24=pm_cailiao 25=pm_shu 31=pm_qita 49=fanhui')
draw('combined-items', '我的物品 (1/1)', '22=pm_kong 49=fanhui')
draw('expired-items', '过期物品 (1/1)', '9=@carrot 10=@wheat 47=pm_quhui 49=fanhui')
draw('purchased-items', '已购物品 (1/1)', '9=@diamond 10=@gold_ingot 11=@iron_ingot 47=pm_quhui 49=fanhui')
draw('selling-items', '我的在售 (2/2)', '9=@diamond_sword 10=@bow 47=pm_quanxia 48=shang 49=fanhui')
draw('history', '交易记录 (1/1)', '22=pm_wu 49=fanhui 51=pm_paixu')
draw('history', '交易记录 (2/3)', '22=pm_zai 48=shang 49=fanhui 50=xia 51=pm_paixu', '-loading')
draw('sell-inventory', '上架物品', '22=pm_xuan 45=pm_quxiao 48=pm_jian 49=pm_huobi 50=pm_jia 53=pm_shangjia')
draw('shulker-content', '潜影盒内容 (2/3)', '4=pm_he 22=pm_konghe 48=pm_qian 49=fanhui 50=pm_hou')
draw('confirms/purchase-confirm', '确认购买？', '13=@diamond_sword')
draw('confirms/remove-confirm', '确认下架？', '13=@golden_apple')
draw('confirms/purchase-inventory-confirm', '确认购买这些物品？', '9=@diamond 10=@emerald 11=@lapis_lazuli')
draw('confirms/remove-inventory-confirm', '确认下架这些物品？', '9=@bow 10=@arrow 11=@iron_sword')
draw('confirms/purchase-confirm', '确认购买？', '4=pm_kan', '-box')
draw('confirms/remove-inventory-confirm', '确认下架这些物品？', '9=@bow 10=@arrow 49=pm_kan', '-box')
