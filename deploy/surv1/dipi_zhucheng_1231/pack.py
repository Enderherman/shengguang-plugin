import json,sys,shutil
from collections import defaultdict
from pathlib import Path
D=Path('/tmp/w/srv/world/datapacks/zc');shutil.rmtree(D,ignore_errors=True);F=D/'data/zc/function';F.mkdir(parents=True)
(D/'pack.mcmeta').write_text(json.dumps({"pack":{"description":"zc","min_format":101,"max_format":130}}))
by=defaultdict(set)
for x,y,z,b in json.load(open('/tmp/w/gen/cells.json')):by[b].add((y,z,x))
out=[]
for b,left in by.items():
    for c in sorted(left):
        if c not in left:continue
        y,z,x=c;x1=x;z1=z
        while (y,z,x1+1) in left:x1+=1
        while all((y,z1+1,i) in left for i in range(x,x1+1)):z1+=1
        for k in range(z,z1+1):
            for i in range(x,x1+1):left.discard((y,k,i))
        soft=any(s in b for s in('grass','lantern[','petal','fern','tulip','bluet','daisy','flower','allium','poppy','dandelion','orchid','rod[','trapdoor')) and 'block' not in b and 'leaves' not in b and 'sea' not in b
        out.append((b!='air',soft,y,f'fill {x} {y} {z} {x1} {y} {z1} minecraft:{b}'))
out.sort()
c=['fill -138 65 -138 -75 95 -71 air','fill -138 65 -70 -75 95 -4 air','fill -138 96 -138 -75 126 -71 air','fill -138 96 -70 -75 126 -4 air','kill @e[type=item]']+[o[3] for o in out]+['kill @e[type=item]','say done']
(F/'b.mcfunction').write_text('\n'.join(c)+'\n')
# 周围环境：路、邻居地皮的樱花木台阶
w=['gamerule fire_spread_radius_around_player 0','gamerule advance_time false','gamerule advance_weather false','gamerule spawn_mobs false','gamerule send_command_feedback false','gamerule log_admin_commands false','gamerule max_command_sequence_length 10000000','time set 3500']
for n in range(-4,3):
    a=n*71+-3+0
    for j in range(-4,3):
        r=j*71-3
        w+=[f'fill {a} 64 {r+7} {a+6} 64 {r+70} dirt_path',f'fill {a} 64 {r} {a+70} 64 {r+6} dirt_path']
for n in range(-4,2):
    for j in range(-4,2):
        X0=n*71+3;Z0=j*71+3
        if n==-2 and j in(-2,-1):continue
        for q in(f'{X0} 65 {Z0} {X0+65} 65 {Z0}',f'{X0} 65 {Z0+65} {X0+65} 65 {Z0+65}',f'{X0} 65 {Z0} {X0} 65 {Z0+65}',f'{X0+65} 65 {Z0} {X0+65} 65 {Z0+65}'):w.append('fill '+q+' cherry_slab')
w.append('fill -138 64 -74 -75 64 -68 grass_block')
(F/'env.mcfunction').write_text('\n'.join(['forceload add -208 -208 -16 48']+w)+'\n')
print(len(out))
