"""大厅门口的字算上假人、没运行的区显示暂未开放。
用法：python apply_menkou.py <大厅 plugins 目录> [--check]。先自己备份；有一处对不上就一个文件都不写。"""
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
PORTS = {"sky1": 30002, "acid1": 30003, "mini1": 30004, "surv1": 30005}
HOLO = {"men_sky1": "sky1", "men_hai1": "acid1", "men_surv1": "surv1", "men_mini1": "mini1"}
out = {}


def edit(path, old, new):
    t = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in t else "\n"
    old, new = old.replace("\n", nl), new.replace("\n", nl)
    if new in t:
        print("已经改过：", path.name)
        return
    if t.count(old) != 1:
        sys.exit(f"和预期不一样，一个文件都没写：{path}")
    out[path] = t.replace(old, new)


for f, zone in HOLO.items():
    edit(root / "DecentHolograms" / "holograms" / f"{f}.yml",
         f"'&6在线人数&b: &a%sghub_online_{zone}%&b/&c100'", f"'%sghub_door_{zone}%'")

ping = "".join(f'    {z}: "127.0.0.1:{p}"\n' for z, p in PORTS.items())
edit(root / "SG-Hub" / "config.yml",
     "online-count:\n  servers: [sky1, acid1, mini1, surv1, ALL]\n  interval-seconds: 5\n",
     "online-count:\n  servers: [sky1, acid1, mini1, surv1, ALL]\n  interval-seconds: 5\n"
     "  # 直接 ping 各区：人数含假人，没回应就当没运行\n  ping:\n" + ping +
     "  # 门口那行字 %sghub_door_<服名>%：运行时、没运行时\n"
     '  door-open: "&6在线人数&b: &a{online}&b/&c100"\n'
     '  door-closed: "&e版本更新暂未开放"\n')
if "--check" in sys.argv:
    print("检查通过，会改", len(out), "个文件")
else:
    for p, t in out.items():
        p.write_bytes(t.encode("utf-8"))
        print("改好：", p.name)
