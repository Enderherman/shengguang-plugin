"""给生存一区的 TAB 加「挂机」后缀。用法：python apply_tab.py <TAB 配置目录>。先备份，已改过就不动。"""
import pathlib
import shutil
import sys

d = pathlib.Path(sys.argv[1])
g, c = d / "groups.yml", d / "config.yml"
gt, ct = g.read_bytes().decode("utf-8"), c.read_bytes().decode("utf-8")
if "%essentials_afk%" in gt or "%essentials_afk%" in ct:
    sys.exit("已经改过，没动")
key = "placeholder-output-replacements:"
nl = "\r\n" if "\r\n" in ct else "\n"
if gt.count("tabsuffix: ''") != 1 or gt.count("tagsuffix: ''") != 1 or ct.count(nl + key + nl) != 1:
    sys.exit("和预期不一样，没动")
for f in (g, c):
    shutil.copy2(f, f.with_name(f.name + ".bak_20261229_guaji"))
add = nl.join(["  '%essentials_afk%':", "    'yes': ' &7[挂机]'", "    'no': ''", ""])
g.write_bytes(gt.replace("tabsuffix: ''", "tabsuffix: '%essentials_afk%'").replace("tagsuffix: ''", "tagsuffix: '%essentials_afk%'").encode("utf-8"))
c.write_bytes(ct.replace(nl + key + nl, nl + key + nl + add).encode("utf-8"))
print("改好，下次重启生效")
