"""补交显示个人进度（SG-Taoyuan 1.7.0），只放生存一区，等重启换 jar，不动配置和 state.yml。
用法：python -X utf8 -I apply.py <dev 目录> [--write]。回退：换回 bak 里的 1.6.0，state.yml 不用还原。"""
import hashlib, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DEV = sys.argv[1]
OLD_JAR = '8ab6534f59db931219b89fa0c1aee3b90688b3a5df9dafee431c91e25b5ccf07'
NEW_JAR = '4978676d0b1b351760d65a4b64ccd04d744e6565f7cda1ee3f9a0a44bf796986'
P = os.path.join(DEV, 'surv1', 'plugins'); BAK = os.path.join(DEV, '_build', 'geren_1231', 'bak')
JAR = 'SG-Taoyuan-1.0.0.jar'; SRC = os.path.join(HERE, 'bin', 'SG-Taoyuan-1.7.0.jar'); UPD = os.path.join(P, 'update', JAR); UP = '2026-12-31-geren.yml'
def sha(f):
    with open(f, 'rb') as h: return hashlib.sha256(h.read()).hexdigest()
if sha(os.path.join(P, JAR)) != OLD_JAR: sys.exit('线上的 SG-Taoyuan 不是 1.6.0，停下')
if sha(SRC) != NEW_JAR: sys.exit('包里的 jar 不对，停下')
if os.path.exists(UPD): sys.exit('update 里已经有 SG-Taoyuan，停下')
print('都对得上')
if '--write' not in sys.argv: sys.exit('只核对，没有改')
os.makedirs(BAK, exist_ok=True)
for f in (os.path.join(P, 'SG-Taoyuan', 'config.yml'), os.path.join(P, 'SG-Taoyuan', 'state.yml'), os.path.join(P, JAR)): shutil.copy2(f, os.path.join(BAK, os.path.basename(f)))
os.makedirs(os.path.dirname(UPD), exist_ok=True); shutil.copyfile(SRC, UPD)
shutil.copyfile(os.path.join(HERE, 'updates', UP), os.path.join(P, 'SG-Gengxin', 'updates', UP))
print('写好', sha(UPD))
