"""把茶馆写进 SG-Taoyuan 的 config.yml：加盖、掌柜、牌匾、共建菜单里的按钮。重复跑不会写两遍。"""


def one(s, old, new):
    assert s.count(old) == 1, (old[:40], s.count(old))
    return s.replace(old, new)


def taoyuan(s):
    if "\n  chaguan:" in s:
        return s
    s = one(s, "\nlabels:\n", "\nlabels:\n  chaguan: {phase: chaguan, stage: 1, at: \"-41.5 73.2 -14.9 0\", scale: 4, text: '&6&l桃源茶馆'}\n")
    s = one(s, "\nnpcs:\n", "\nnpcs:\n  chaboshi: {need: chaguan, at: \"-41.5 66 -27.5 0\", name: '&6&l茶馆掌柜 &f右键我开桌', job: librarian, command: chaguan}\n")
    s = one(s, "\nextras:\n", """
extras:
  chaguan:
    after: shisi
    free: true                  # 谁都能用，不看交了多少材料
    gate: "-41.5 65 -11.5 180"
    say:
      - '&6[茶馆] &f桃源茶馆开张！就在祠堂西边，麻将、斗地主、象棋、大富翁都有，不花钱。输入 &a/chaguan'
""")
    i = s.index("\nhalls:\n"); j = s.index("\n  matou:", i)
    return s[:j] + "\n  chaguan: {name: '桃源茶馆', icon: FLOWER_POT, where: '祠堂西边', command: chaguan, text: ['打牌下棋，二十多种，不花钱', '人不够可以加机器人']}" + s[j:]
