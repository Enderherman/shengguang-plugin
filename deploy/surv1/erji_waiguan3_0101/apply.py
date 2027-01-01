"""任务里面每一级和其它常用界面的专属外观、56 种掉落物图标：11 个插件、9 份 config、排行榜菜单、材质包 -10、更新日志。
python -X utf8 -I apply.py <surv1 目录> [--write 备份目录]    对不上就停下，什么都不写。
重启后生效；重启前别重载这些插件、zMenu、SG-Gengxin。"""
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
m = os.path.join(P, 'zMenu', 'inventories', 'paihang.yml'); b = rd(m)
if sha(b) != '63210d52f2b294c37849134bfb683ced4ef99281': bad('paihang.yml 被改过')
new[m] = gai.paihang(b.decode('utf8')).encode('utf8'); old.append(m)
for d in 'SG-Abyss SG-Board SG-PvE SG-Qiugou SG-Taoyuan SG-Title SG-Yewai SG-Yu SG-Zhuangxiu'.split():
    c = os.path.join(P, d, 'config.yml')
    try: new[c] = gai.look(rd(c).decode('utf8')).encode('utf8')
    except (ValueError, OSError) as e: bad('%s：%s' % (d, e))
    old.append(c)
for d in ('SG-Quest', 'SG-RPG'):
    if b'\n  look: true' not in rd(P, d, 'config.yml'): bad(d + ' 的 gui.look 没开')
R = '7e60e36c4d99af32329ce40f032b6baf70f71916'   # SG-RPG 1.17.1：可能还在 update 里等重启，也可能已经换上
for name, want, jar in (('sg-abyss', '56e016601c898bf0764fd94a8c754abf60f7a3c8', 'SG-Abyss-1.0.15.jar'), ('sg-board', '90ddcbda0d563d8e612fb1494d1ec770db9c9bc8', 'SG-Board-1.0.4.jar'),
                        ('sg-pve', '5cbdec6b29495054e93797f46d8f519178114880', 'SG-PvE-1.4.8.jar'), ('sg-qiugou', 'ec154ffff7da1eb74e5599a289927da3be90dfad', 'SG-Qiugou-1.3.2.jar'),
                        ('sg-quest', '73f2eb1e15396d0e00c2168274d2b9ec6b85ff2f', 'SG-Quest-1.8.4.jar'), ('sg-taoyuan', 'd0a5f9db3e876ba94228202a71cfdd3c2d735bbc', 'SG-Taoyuan-1.7.1.jar'),
                        ('sg-title', 'd1ce72b7f2ff19d5744bf8296879000f439fe7c3', 'SG-Title-1.2.2.jar'), ('sg-yewai', 'a45ac097c0e0fe1fc09f5eeaea3aaa591024a2a1', 'SG-Yewai-1.3.4.jar'),
                        ('sg-yu', '001f46bb06540defacbe010afc55458bb70d0d20', 'SG-Yu-1.1.1.jar'), ('sg-zhuangxiu', '1f9454a545ef3878244f2a3ccfef45e1129fa4be', 'SG-Zhuangxiu-1.1.2.jar'), ('sg-rpg', R, 'SG-RPG-1.17.2.jar')):
    js = [f for f in os.listdir(P) if f.lower().startswith(name + '-') and f.endswith('.jar')]
    if len(js) != 1: bad('线上 %s 的 jar 不止一个：%s' % (name, js))
    cur = os.path.join(P, js[0]); up = os.path.join(P, 'update', js[0])
    if os.path.exists(up):
        if sha(rd(up)) != want: bad('update 里有别的待生效的 ' + js[0])
        old.append(up)
    elif sha(rd(cur)) != want: bad('线上 %s 不是预想的版本' % js[0])
    new[up] = rd(HERE, jar); old.append(cur)
prop = os.path.join(S, 'server.properties'); p = rd(prop); ZIP = 'shengguang-caizhi-10.zip'; Z = sha(rd(HERE, ZIP))
a = b'shengguang-caizhi-9.zip', b'084cb1ba5cc9933f696cdbdc6cdb0b9f72512024'
if any(p.count(x) != 1 for x in a): bad('server.properties 里的材质包不是 -9')
new[prop] = p.replace(a[0], ZIP.encode()).replace(a[1], Z.encode()); old.append(prop)
L = '2027-01-01-renwujiemian.yml'; log = os.path.join(P, 'SG-Gengxin', 'updates', L)
if not os.path.isdir(os.path.dirname(log)) or os.path.exists(log): bad('更新日志目录不对，或已经有同名文件')
new[log] = rd(HERE, 'updates', L)
print('检查通过，要写 %d 个文件，材质包 %s' % (len(new), Z))
if WRITE is None: sys.exit()
if os.path.exists(WRITE): sys.exit('停下：备份目录已经存在')
os.makedirs(WRITE); os.makedirs(os.path.join(P, 'update'), exist_ok=True)
for f in old:
    d = os.path.join(WRITE, os.path.relpath(f, S)); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(f, d)
for f, d in new.items():
    with open(f + '.tmp', 'wb') as h: h.write(d)
for f in new: os.replace(f + '.tmp', f)
print('已写入，备份在', WRITE)
