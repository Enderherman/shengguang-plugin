"""一条命令重新出材质包：python 材质包/chubao.py 13      （13 是新包的编号，比现在最大的多 1）

先从 sg-rpg/caizhi 出底包（武器、掉落物、宝石），再用 sg-menu-caizhi 合上菜单和界面，
结果放在 材质包/ 里，并印出 server.properties 要填的 sha1。要 Python 3 和 Pillow（pip install pillow）。
画图要用到原版客户端里的文件，第一次会从 Mojang 官方下载，放在 材质包/.cache，不进仓库。
写 test 代替编号：只检查现在的源码能不能原样做出仓库里最新的包，不留下文件。"""
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT, MC = HERE.parent, "26.3"
BASE = HERE / "底包-武器掉落物宝石.zip"


def get(url):
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read()


def client():
    jar = HERE / ".cache" / f"client-{MC}.jar"
    if not jar.exists():
        versions = json.loads(get("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"))["versions"]
        info = json.loads(get(next(v["url"] for v in versions if v["id"] == MC)))["downloads"]["client"]
        data = get(info["url"])
        if hashlib.sha1(data).hexdigest() != info["sha1"]:
            sys.exit("客户端下载坏了，再跑一次")
        jar.parent.mkdir(exist_ok=True)
        jar.write_bytes(data)
    return jar


def run(folder, *args):
    subprocess.run([sys.executable, "-B", "make.py", *map(str, args)], cwd=ROOT / folder, check=True)


def sha(f):
    return hashlib.sha1(f.read_bytes()).hexdigest()


def main():
    if len(sys.argv) != 2 or not (sys.argv[1] == "test" or sys.argv[1].isdigit()):
        sys.exit(__doc__)
    have = {int(re.search(r"-(\d+)\.zip$", f.name)[1]): f for f in HERE.glob("shengguang-caizhi-*.zip")}
    last = have[max(have)]
    if sys.argv[1] != "test" and int(sys.argv[1]) <= max(have):
        sys.exit(f"编号要比 {max(have)} 大，不能盖掉已经发出去的包")
    jar = client()
    with tempfile.TemporaryDirectory() as t:
        base, out = pathlib.Path(t, "base.zip"), pathlib.Path(t, "out.zip")
        run("sg-rpg/caizhi", jar, base)
        run("sg-menu-caizhi", jar, base, out)
        if sys.argv[1] == "test":
            ok = sha(out) == sha(last) and sha(base) == sha(BASE)
            sys.exit(0 if ok else f"做出来的和 {last.name} 或底包不一样：源码改过还没出包，或者 Pillow 版本不同")
        new = HERE / f"shengguang-caizhi-{sys.argv[1]}.zip"
        new.write_bytes(out.read_bytes())
        BASE.write_bytes(base.read_bytes())
    print(f"\n{new.name} 做好了，sha1：{sha(new)}")


if __name__ == "__main__":
    main()
