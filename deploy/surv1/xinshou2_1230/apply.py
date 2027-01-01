"""新手引导开关（SG-Quest 1.8.1）：config.yml 的 guide 加三处文字，放更新日志。

python -X utf8 -I apply.py <plugins 目录> [--write 备份目录]     要 PyYAML
对不上就停，什么都不写。jar 单独拷到 plugins\\update\\。重启后生效，重启前不要 sggengxin reload。
"""
import os
import shutil
import sys

import yaml

P = sys.argv[1]
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = '2026-12-30-xinshoukaiguan.yml'
CFG = os.path.join(P, 'SG-Quest', 'config.yml')
OUT = os.path.join(P, 'SG-Gengxin', 'updates', LOG)
TIP = '    - "&f再打开这一页：&e/xinshou"\n'
RTP = 'hover: "&f砍树挖矿，两周重置一次，别在那盖家"}\n'
EDITS = [
    ('/xinshou on|off 开关上方提示', '/xinshou on|off 自己开关引导'),
    (TIP, TIP + '    - "&f开关新手引导：&e/xinshou on &f/ &e/xinshou off"\n'),
    (RTP, RTP + '    - {text: "&7[关掉引导]", command: "/xinshou off", hover: "&f不想要引导就点这里，随时能再打开"}\n'),
]


def stop(why):
    sys.exit('停下，什么都没改：' + why)


with open(CFG, encoding='utf-8', newline='') as f:
    raw = f.read()
nl = '\r\n' if '\r\n' in raw else '\n'
t = raw.replace('\r\n', '\n')
want = yaml.safe_load(t)
for a, b in EDITS:
    if t.count(a) != 1:
        stop('%r 匹配到 %d 处' % (a, t.count(a)))
    t = t.replace(a, b)
g = want['guide']
g['tips'].insert(g['tips'].index('&f再打开这一页：&e/xinshou') + 1, '&f开关新手引导：&e/xinshou on &f/ &e/xinshou off')
g['buttons'].append({'text': '&7[关掉引导]', 'command': '/xinshou off', 'hover': '&f不想要引导就点这里，随时能再打开'})
if yaml.safe_load(t) != want:
    stop('改完对不上')
if os.path.exists(OUT):
    stop('更新日志已经放过')
print('核对通过')
if WRITE:
    if os.path.exists(WRITE):
        stop('备份目录已经存在')
    os.makedirs(os.path.join(WRITE, 'SG-Quest'))
    shutil.copy2(CFG, os.path.join(WRITE, 'SG-Quest', 'config.yml'))
    with open(CFG + '.tmp', 'w', encoding='utf-8', newline='') as f:
        f.write(t.replace('\n', nl))
    os.replace(CFG + '.tmp', CFG)
    shutil.copyfile(os.path.join(HERE, 'updates', LOG), OUT)
    print('已写入，备份在 ' + WRITE)
