"""生存一区任务总界面专属外观：SG-Quest 1.8.3、config.yml 加一行 look: true、材质包换 -5、更新日志。
python -X utf8 -I apply.py <surv1 目录> [--write 备份目录]    对不上就停下，什么都不写。重启后生效；重启前别 sgquest reload、sggengxin reload。"""
import hashlib, os, shutil, sys
S = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
rd = lambda *p: open(os.path.join(*p), 'rb').read()
sha = lambda b: hashlib.sha1(b).hexdigest()
P = os.path.join(S, 'plugins')
conf, prop = os.path.join(P, 'SG-Quest', 'config.yml'), os.path.join(S, 'server.properties')
jars = [f for f in os.listdir(P) if f.lower().startswith('sg-quest') and f.endswith('.jar')]
bad = lambda s: sys.exit('停下，什么都没改：' + s)
if len(jars) != 1: bad('SG-Quest 的 jar 不是一个 %s' % jars)
live = os.path.join(P, jars[0]); up = os.path.join(P, 'update', jars[0])
if sha(rd(live)) != '5a902f3ee1f3b6ee44b819c76c52efbd5867998d': bad('线上 SG-Quest 不是 1.8.2')
if os.path.exists(up): bad('update 里已经有待生效的 ' + jars[0])
t, p = rd(conf), rd(prop)
if sha(t) != '014b83350779834d751ec9ac589dbc268e5736d8': bad('config.yml 被改过')
A = b'  align-left: true\r\n'
B = A + '  # 总界面用材质包里的专属外观；没装包的玩家看到的还是原来的样子。false = 关掉\r\n  look: true\r\n'.encode()
NEW = sha(rd(HERE, 'shengguang-caizhi-5.zip')).encode()
old = b'shengguang-caizhi-4.zip', b'b54d5bd43c5c6f7196263c7e462e8217695cd26e'
if t.count(A) != 1 or any(p.count(x) != 1 for x in old): bad('和预想的不一样')
log = os.path.join(P, 'SG-Gengxin', 'updates', '2027-01-01-renwuwaiguan.yml')
if not os.path.isdir(os.path.dirname(log)) or os.path.exists(log): bad('更新日志目录不对，或已经有同名文件')
print('检查通过，材质包', NEW.decode(), 'jar', sha(rd(HERE, 'SG-Quest-1.8.3.jar')))
if WRITE is None: sys.exit()
if os.path.exists(WRITE): sys.exit('停下：备份目录已经存在')
os.makedirs(WRITE); os.makedirs(os.path.dirname(up), exist_ok=True)
for f in (conf, prop, live): shutil.copy2(f, WRITE)
for f, d in ((conf, t.replace(A, B)), (up, rd(HERE, 'SG-Quest-1.8.3.jar')), (log, rd(HERE, 'updates', os.path.basename(log))),
             (prop, p.replace(old[0], b'shengguang-caizhi-5.zip').replace(old[1], NEW))):
    with open(f + '.tmp', 'wb') as h: h.write(d)
    os.replace(f + '.tmp', f)
print('已写入，备份在', WRITE)
