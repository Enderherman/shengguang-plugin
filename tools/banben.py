"""生成「版本.md」：每个插件的源码版本和各区线上版本。

python tools/banben.py          重新生成
python tools/banben.py --check  只检查是不是最新，不是就退出码 1

源码版本读各模块的 build.gradle.kts / pom.xml；线上版本读根目录的 线上版本.json，
每次把新 jar 放进服务器、重启生效以后手工改它。只用标准库。"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ZONES = {"velocity": "代理", "lobby": "大厅", "surv1": "生存一区", "sky1": "空岛一区", "acid1": "酸岛一区", "mini1": "小游戏"}


def sources():
    out = {}
    for d in sorted(ROOT.glob("sg-*")):
        gradle, pom = d / "build.gradle.kts", d / "pom.xml"
        if pom.exists():
            s = pom.read_text("utf8")
            name = re.search(r"<artifactId>([^<]+)</artifactId>", s)[1]
            out["SG-" + name[3:].capitalize()] = re.search(r"<version>([^<]+)</version>", s)[1]
        elif gradle.exists():
            s = gradle.read_text("utf8")
            name, ver = re.search(r'archiveBaseName\.set\("(SG-[^"]+)"\)', s), re.search(r'^version = "([^"]+)"', s, re.M)
            if name and ver:
                out[name[1]] = ver[1]
    return out


def main():
    live = json.loads((ROOT / "线上版本.json").read_text("utf8"))
    src, zones = sources(), live["各区"]
    unknown = {n for z in zones.values() for n in z} - set(src)
    if unknown:
        sys.exit("线上有、源码里找不到：" + "、".join(sorted(unknown)))
    lines = ["# 插件版本", "", "<!-- 由 tools/banben.py 生成，别手改。源码升版本后重跑；线上换了 jar 就改 线上版本.json 再重跑。 -->", "",
             f"线上版本核对于 {live['更新']}。**加粗** = 线上比源码旧。空格 = 这个区没装。", "",
             "| 插件 | 源码版本 | " + " | ".join(ZONES.values()) + " |", "|---|---|" + "---|" * len(ZONES)]
    for n, v in sorted(src.items(), key=lambda e: e[0].lower()):
        cells = [zones[z].get(n, "") for z in ZONES]
        lines.append(f"| {n} | {v} | " + " | ".join(c if c in ("", v) else f"**{c}**" for c in cells) + " |")
    text, f = "\n".join(lines) + "\n", ROOT / "版本.md"
    if "--check" in sys.argv:
        sys.exit(0 if f.exists() and f.read_text("utf8") == text else "版本.md 不是最新，跑一下 python tools/banben.py")
    f.write_text(text, "utf8", newline="\n")
    print(f"写好 {f.name}，{len(src)} 个插件")


if __name__ == "__main__":
    main()
