"""TAB 页脚的在线人数算上 FakePresence 的名字。用法：python apply_tab.py <TAB 的 config.yml>。先备份；对不上就不动。"""
import pathlib
import shutil
import sys

f = pathlib.Path(sys.argv[1])
t = f.read_bytes().decode("utf-8")
old, new = "本区在线 &f%online%", "本区在线 &f%fakepresence_total%"
if new in t:
    sys.exit("已经改过，没动")
if t.count(old) != 1:
    sys.exit("和预期不一样，没动")
shutil.copy2(f, f.with_name(f.name + ".bak_20261230_fakepresence"))
f.write_bytes(t.replace(old, new).encode("utf-8"))
print("改好，重启后生效")
