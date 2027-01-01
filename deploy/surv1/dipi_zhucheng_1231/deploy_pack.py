"""python3 deploy_pack.py <盖好的测试服 region> <输出目录> <维度>：生成数据包 sg_dipi（build/undo）和 want.json 核对表"""
import sys,json,shutil,gzip
from collections import defaultdict
from pathlib import Path
import region
src,out,dim=sys.argv[1],Path(sys.argv[2]),sys.argv[3]
BOX=(-139,-74,60,130,-139,-3)
new=region.read(src,*BOX)
def base(x,y,z):
    ring=x in(-139,-74) or z in(-139,-3)
    if (x,y,z)==(-75,65,-66):return 'BED'
    if y<=63:return 'stone_bricks' if ring else 'dirt'
    if y==64:return 'stone_bricks' if ring else 'grass_block'
    if y==65 and ring:return 'cherry_slab'
    return 'air'
norm=lambda b:{'grass_block[snowy=false]':'grass_block'}.get(b,b)
diff=[]
for c,b in new.items():
    if b in('cave_air','void_air'):b='air'
    if c[1]<64 and base(*c)=='stone_bricks':continue      # 圈下面的墙基不动
    o=base(*c)
    if o=='BED':o='air'
    if norm(b)!=o:diff.append((c,o,norm(b)))
P=f'execute in {dim} run '
def cmds(col):
    by=defaultdict(set)
    for (x,y,z),o,n in diff:by[(o,n)[col]].add((y,z,x))
    r=[]
    for b,left in by.items():
        for c in sorted(left):
            if c not in left:continue
            y,z,x=c;x1=x;z1=z
            while (y,z,x1+1) in left:x1+=1
            while all((y,z1+1,i) in left for i in range(x,x1+1)):z1+=1
            for k in range(z,z1+1):
                for i in range(x,x1+1):left.discard((y,k,i))
            n=(x1-x+1)*(z1-z+1)
            r.append(((b.startswith('water'),y if col else -y,z),n,P+(f'fill {x} {y} {z} {x1} {y} {z1}' if n>1 else f'setblock {x} {y} {z}')+f' minecraft:{b} strict'))
    r.sort();return r
D=out/'sg_dipi';shutil.rmtree(D,ignore_errors=True);F=D/'data/sg_dipi/function';F.mkdir(parents=True)
(D/'pack.mcmeta').write_text(json.dumps({"pack":{"description":"SG dipi zhucheng","min_format":101,"max_format":130}}))
for name,col in(('build',1),('undo',0)):
    B=[];cur=[];s=0
    for _,n,c in cmds(col):
        if cur and(s+n>1500 or len(cur)>=300):B.append(cur);cur=[];s=0
        cur.append(c);s+=n
    B.append(cur);(F/name).mkdir()
    for i,b in enumerate(B):
        nx=f'schedule function sg_dipi:{name}/{i+1} 4t replace' if i+1<len(B) else f'schedule function sg_dipi:{name}/end 40t replace'
        (F/name/f'{i}.mcfunction').write_text('\n'.join(b+[nx])+'\n')
    (F/f'{name}.mcfunction').write_text(P+'forceload add -144 -144 -65 1\n'+f'schedule function sg_dipi:{name}/0 100t replace\n')
    if col:
        q=F/name/'0.mcfunction';q.write_text(P+'fill -76 65 -67 -75 65 -65 minecraft:air replace #minecraft:beds strict\n'+q.read_text())   # 收掉白床
    (F/name/'end.mcfunction').write_text(P+'forceload remove -144 -144 -65 1\n'+f'data modify storage sg_dipi:state last set value "{name}"\n')
    print(name,'批',len(B),'约',len(B)*.2+7,'秒')
json.dump({'box':BOX,'diff':[[*c,o,n] for c,o,n in diff]},gzip.open(out/'want.json.gz','wt'))
print('改动格数',len(diff))
