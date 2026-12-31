# 把旧的间隔写法换成 phase-gap 开关；keep=True 时留旧行给还没重启的旧版用
import re
def patch(s, keep):
    nl = '\r\n' if '\r\n' in s else '\n'
    block = ['# 共建的开放间隔。一次只开一座，按 phase-order 的先后；改完在控制台执行 sgtaoyuan reload，一分钟内生效',
             'phase-gap:', '  enabled: false                # false = 不等，前一座盖好马上开下一座；true = 按下面的天数等',
             '  days:                         # 前一座盖好以后再等几天，可以写 0.5；enabled 是 false 时不看这里',
             '    matou: 14                   # 食肆盖好 → 渔港码头开工', '    zhenbao: 14                 # 码头盖好 → 珍宝阁开工',
             '    wenquan: 14                 # 珍宝阁盖好 → 桃源温泉开工', '    jiufang: 7                  # 食肆盖好 → 酒坊自动盖好，不用交材料']
    if keep: block.append('phase-gap-days: 0               # 旧版插件用的，重启换上 1.6.0 以后不看这行')
    for pat, new in ((r'(?m)^phase-gap-days: 14[^\r\n]*', nl.join(block)),
                     (r'(?m)^(  jiufang:\r?\n    after: shisi\r?\n)    days: 7[^\r\n]*\r?\n', (r'\g<1>    days: 0                     # 同上，旧版用的' + nl) if keep else r'\g<1>'),
                     ('上一期盖好、并且离它开工满 phase-gap-days 天，自动开下一期', '上一期盖好就开下一期，要不要隔几天看下面的 phase-gap'),
                     ('after 那一期盖好满 days 天，自己盖起来', 'after 那一期盖好以后自己盖起来，要不要隔几天看上面的 phase-gap')):
        s, n = re.subn(pat, new, s)
        if n != 1: raise SystemExit(f'对不上，停下：{pat} 找到 {n} 处')
    return s
