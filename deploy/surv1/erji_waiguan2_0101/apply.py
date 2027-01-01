"""签到、抽奖、地皮、领地、公会界面的专属外观：SG-Sign 1.0.3、SG-Choujiang 1.2.2、SG-Lingdi 1.5.1、SG-Guild 1.3.3、公会菜单、四份 config、材质包 -8、更新日志。
python -X utf8 -I apply.py <surv1 目录> [--write 备份目录]    对不上就停下，什么都不写。
重启后生效；重启前别重载这几个插件、zMenu、SG-Gengxin。"""
import hashlib, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True; sys.path.insert(0, HERE)
import gai
S = sys.argv[1]; P = os.path.join(S, 'plugins')
WRITE = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
rd = lambda *p: open(os.path.join(*p), 'rb').read()
sha = lambda b: hashlib.sha1(b).hexdigest()
bad = lambda s: sys.exit('停下，什么都没改：' + s)
new, old = {}, []
for rel, want, f in (('zMenu/inventories/gonghui.yml', '9781c4744fbe206402892d14361ba5a5f83cc7c5', gai.gonghui), ('SG-Sign/config.yml', '8e96e6638244b48212e675539b1dec002f72f1f1', gai.qiandao),
                     ('SG-Choujiang/config.yml', '13e31a46904527817a0ffc1e5ebe914d44807b3e', gai.look), ('SG-Lingdi/config.yml', 'eff8f0d856355194aafad3cc823de19b58d37890', gai.look),
                     ('SG-Guild/config.yml', 'a3d8ea27829aaab4199100511b4ecd36bab66282', gai.look)):
    p = os.path.join(P, *rel.split('/')); b = rd(p)
    if sha(b) != want: bad(rel + ' 被改过')
    try: new[p] = f(b.decode('utf8')).encode('utf8')
    except ValueError as e: bad(str(e))
    old.append(p)
for name, want, jar in (('sg-sign', '1ddd056848f28d7766aa425b97b7046bf8af1c05', 'SG-Sign-1.0.3.jar'), ('sg-choujiang', '4d2d1778a1709d4f4a8e84f228bfc7f5a3f70121', 'SG-Choujiang-1.2.2.jar'),
                        ('sg-lingdi', '4611d38c882ed612756086cb80514ca6abccef7f', 'SG-Lingdi-1.5.1.jar'), ('sg-guild', '54ae56693db60c1a8ab80db0d46732057c56524c', 'SG-Guild-1.3.3.jar')):
    js = [f for f in os.listdir(P) if f.lower().startswith(name + '-') and f.endswith('.jar')]
    if len(js) != 1 or sha(rd(P, js[0])) != want: bad('线上 %s 的 jar 不是预想的 %s' % (name, js))
    up = os.path.join(P, 'update', js[0])
    if os.path.exists(up): bad('update 里已经有待生效的 ' + js[0])
    new[up] = rd(HERE, jar); old.append(os.path.join(P, js[0]))
prop = os.path.join(S, 'server.properties'); p = rd(prop); ZIP = 'shengguang-caizhi-8.zip'; Z = sha(rd(HERE, ZIP))
a = b'shengguang-caizhi-7.zip', b'2bbf6a19c0c65d854f1ae0bd72dbebf59c3acef1'
if any(p.count(x) != 1 for x in a): bad('server.properties 里的材质包不是 -7')
new[prop] = p.replace(a[0], ZIP.encode()).replace(a[1], Z.encode()); old.append(prop)
L = '2027-01-01-guanlijiemian.yml'; log = os.path.join(P, 'SG-Gengxin', 'updates', L)
if not os.path.isdir(os.path.dirname(log)) or os.path.exists(log): bad('更新日志目录不对，或已经有同名文件')
new[log] = rd(HERE, 'updates', L)
print('检查通过，材质包', Z)
if WRITE is None: sys.exit()
if os.path.exists(WRITE): sys.exit('停下：备份目录已经存在')
os.makedirs(WRITE); os.makedirs(os.path.join(P, 'update'), exist_ok=True)
for f in old:
    d = os.path.join(WRITE, os.path.relpath(f, S)); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(f, d)
for f, d in new.items():
    with open(f + '.tmp', 'wb') as h: h.write(d)
for f in new: os.replace(f + '.tmp', f)
print('已写入，备份在', WRITE)
