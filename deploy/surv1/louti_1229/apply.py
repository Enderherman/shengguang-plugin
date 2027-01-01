"""食肆换楼梯（线上直接改方块，不用重启）、珍宝阁图纸补楼梯。只放生存一区。
用法：python -X utf8 -I apply.py <dev 目录> [--write]。
先逐格核对现场和旧图纸一样，有一格不一样就停下；写前备份区域文件和图纸。撤回：python -X utf8 -I apply.py <dev> --undo"""
import hashlib, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DEV = os.path.abspath(sys.argv[1]); MODE = (sys.argv[2:] or [''])[0]
S1 = os.path.join(DEV, 'surv1'); BP = os.path.join(S1, 'plugins', 'SG-Taoyuan', 'blueprints')
UPD = os.path.join(S1, 'plugins', 'SG-Gengxin', 'updates'); UP = '2026-12-29-louti.yml'
BAK = os.path.join(DEV, '_build', 'louti_1229', 'bak')
MCA = os.path.join(S1, 'zhucheng', 'dimensions', 'minecraft', 'overworld', 'region', 'r.-1.0.mca')
OLD = {'shisi_5.txt.gz': '60dd917376d97760ec5705f3b797e345a70f6707374df490a2f1fbef77e91b50', 'zhenbao_5.txt.gz': 'e72c70c6081b49feb4eab86c3d611b73c2c665db80efdb02801e594db48849e4'}
NEW = {'shisi_5.txt.gz': '53339259d7dacb204be8621cb639163e08a8f8643b25f0d8db0c082c4727b45b', 'zhenbao_5.txt.gz': 'beeba8ec2c785f9c7ffd1e4dd6bd8508fa8be7549e9af31d6e48919279d23aa8'}
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
def rcon(c):
    r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(DEV, '_build', 'rcon_send.py'), S1, c], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=30)
    if r.returncode: sys.exit('发指令失败，停下：' + c)
    return r.stdout
def bad(col): return [r for r in rows if 'passed' not in rcon(f'execute if block {r[0]} {r[1]} {r[2]} {r[col]}')]
rows = [l.split() for l in open(os.path.join(HERE, 'shisi_fix.txt'), encoding='utf-8')]
a, b = (4, 3) if MODE == '--undo' else (3, 4)
for f, h in (NEW if MODE == '--undo' else OLD).items():
    if sha(os.path.join(BP, f)) != h: sys.exit(f + ' 和预期不一样，停下')
for f, h in NEW.items():
    if sha(os.path.join(HERE, 'blueprints', f)) != h: sys.exit('包里的 ' + f + ' 不对，停下')
if 'passed' not in rcon('execute if loaded -22 70 70'): sys.exit('食肆所在区块没加载，停下（可以先 forceload add -24 67 -19 73，做完再 remove）')
w = bad(a)
if w: print('现场和预期不一样，停下：'); [print(*r) for r in w]; sys.exit(1)
print('现场', len(rows), '格都对得上')
if not MODE: sys.exit('只核对，没有改')
if 'passed' in rcon('execute if entity @a[x=-25,y=65,z=66,dx=6,dy=8,dz=8]'): sys.exit('楼梯边上有玩家，等一分钟再试，什么都没改')
if MODE == '--write':
    os.makedirs(BAK, exist_ok=True)
    print(rcon('save-all').strip()); 
    for f in [MCA] + [os.path.join(BP, f) for f in OLD]:
        t = os.path.join(BAK, os.path.basename(f))
        if not os.path.exists(t): shutil.copy2(f, t)
# 挂着的灯笼要等上面有木板，所以先放实心的，最后拆旧的
order = sorted(rows, key=lambda r: (r[b] == 'minecraft:air', 'lantern' in r[b], int(r[1])))
for x, y, z, *_ in order:
    r = next(q for q in rows if q[:3] == [x, y, z]); rcon(f'execute if block {x} {y} {z} {r[a].split('[')[0]} run setblock {x} {y} {z} {r[b]}')
w = bad(b)
print('改完核对：', '全部正确' if not w else w)
for f in NEW:
    shutil.copyfile(os.path.join(BAK if MODE == '--undo' else os.path.join(HERE, 'blueprints'), f), os.path.join(BP, f)); print(f, sha(os.path.join(BP, f)))
if MODE == '--write': shutil.copyfile(os.path.join(HERE, 'updates', UP), os.path.join(UPD, UP))
