"""核对原主城与增量模型，只把空气当作通路，估算步行格数。"""
from collections import deque
import json
import sys


def model(path):
    with open(path, encoding="utf-8") as f:
        return {(x, y, z): b for x, y, z, b in json.load(f)["blocks"]}


old, new = map(model, sys.argv[1:3])
gates = {(x, 65, -56) for x in range(-33, 34) if 31 <= abs(x) <= 33}
assert old.keys() - new.keys() == gates
assert all(old[p] == "spruce_fence" for p in gates)
assert all(old[p] == new[p] for p in old.keys() & new.keys())
assert all(max(abs(x), abs(z)) <= 130 for x, y, z in new.keys() - old.keys())

start = (0, 65, -65)
queue = deque([start])
steps = {start: 0}
while queue:
    x, y, z = queue.popleft()
    for dx, dz in ((0, -1), (0, 1), (1, 0), (-1, 0)):
        for dy in (0, 1, -1):
            a, b, c = x + dx, y + dy, z + dz
            pos = a, b, c
            if pos in steps or pos in new or (a, b+1, c) in new:
                continue
            if dy == 1 and (x, y+2, z) in new:
                continue
            if dy == -1 and (a, y+1, c) in new:
                continue
            floor = new.get((a, b-1, c), '')
            if not floor or any(k in floor for k in ('fence', 'wall', 'leaves', 'sign', 'pane', 'lantern[')):
                continue
            steps[pos] = steps[x, y, z] + 1
            queue.append(pos)
for dest in [(-44,65,-98), (-29,76,-112), (-32,76,-112), (-25,76,-112),
             (18,65,-94), (35,65,-97), (33,65,-109)]:
    print(dest, steps[dest])
    assert steps[dest] < 180

# 按命令顺序模拟 fill、setblock 和开口的限定替换，不触碰存档。
actual = old.copy()
with open(sys.argv[3], encoding='utf-8') as commands:
    for line in commands:
        cmd = line.strip().split(' run ', 1)[1].split()
        if cmd[0] == 'forceload':
            continue
        assert cmd[0] in ('fill', 'setblock')
        x, y, z = map(int, cmd[1:4])
        if cmd[0] == 'fill':
            a, b, c = map(int, cmd[4:7])
            block, *mode = cmd[7:]
        else:
            a, b, c = x, y, z
            block, mode = ' '.join(cmd[4:-1]), cmd[-1:]
        for i in range(x, a+1):
            for j in range(y, b+1):
                for k in range(z, c+1):
                    pos = i, j, k
                    if mode == ['keep']:
                        actual.setdefault(pos, block.removeprefix('minecraft:'))
                    else:
                        assert pos in gates and block == 'minecraft:air'
                        assert mode == ['replace', 'minecraft:spruce_fence']
                        assert actual.pop(pos) == 'spruce_fence'
assert actual == new
print('增量回放与模型一致')
