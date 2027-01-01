"""共建的开放间隔做成开关（SG-Taoyuan 1.6.0），这次先关着：盖好一座马上开下一座。只放生存一区。
用法：python -X utf8 -I apply.py <dev 目录> [--write]。写完在控制台执行 sgtaoyuan reload，一分钟内就按不等天数来；开关要等重启换上 1.6.0 才有用。
只改 config.yml 里间隔那几行，不动 state.yml。"""
import datetime, difflib, hashlib, importlib.util, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DEV = sys.argv[1]
OLD_JAR = 'f8f07a6902cbf61e74a9e1be7b0f3607ba1289d74d5f79e49a6f860c152cb186'
NEW_JAR = '8ab6534f59db931219b89fa0c1aee3b90688b3a5df9dafee431c91e25b5ccf07'
P = os.path.join(DEV, 'surv1', 'plugins'); C = os.path.join(P, 'SG-Taoyuan', 'config.yml'); BAK = os.path.join(DEV, '_build', 'jiange_1231', 'bak')
JAR = 'SG-Taoyuan-1.0.0.jar'; SRC = os.path.join(HERE, 'bin', 'SG-Taoyuan-1.6.0.jar'); UPD = os.path.join(P, 'update', JAR)
sys.dont_write_bytecode = True
sp = importlib.util.spec_from_file_location('gap_patch', os.path.join(HERE, 'gap_patch.py')); gp = importlib.util.module_from_spec(sp); sp.loader.exec_module(gp)
def sha(f):
    with open(f, 'rb') as h: return hashlib.sha256(h.read()).hexdigest()
if sha(os.path.join(P, JAR)) != OLD_JAR: sys.exit('线上的 SG-Taoyuan 不是 1.5.0，停下')
if sha(SRC) != NEW_JAR: sys.exit('包里的 jar 不对，停下')
if os.path.exists(UPD): sys.exit('update 里已经有 SG-Taoyuan，停下')
with open(C, encoding='utf-8', newline='') as h: raw = h.read()
s = gp.patch(raw, True)
print('\n'.join(difflib.unified_diff(raw.splitlines(), s.splitlines(), lineterm='', n=0)))
if '--write' not in sys.argv: sys.exit('只核对，没有改')
os.makedirs(BAK, exist_ok=True)
for f in (C, os.path.join(P, 'SG-Taoyuan', 'state.yml'), os.path.join(P, JAR)): shutil.copy2(f, os.path.join(BAK, os.path.basename(f)))
with open(C, 'w', encoding='utf-8', newline='') as h: h.write(s)
os.makedirs(os.path.dirname(UPD), exist_ok=True); shutil.copyfile(SRC, UPD)
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M')
with open(os.path.join(HERE, 'updates', '2026-12-31-jiange.yml'), encoding='utf-8') as h: u = h.read().replace('__TIME__', now)
with open(os.path.join(P, 'SG-Gengxin', 'updates', '2026-12-31-jiange.yml'), 'w', encoding='utf-8', newline='\n') as h: h.write(u)
print('写好', now, 'jar', sha(UPD), 'config', sha(C))
