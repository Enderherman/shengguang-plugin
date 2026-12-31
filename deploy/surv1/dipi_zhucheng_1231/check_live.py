"""python check_live.py <region 目录> before|after|undo   只读核对。before=动工前应为空草地，after=盖好，undo=还原后"""
import sys,json,gzip,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import region
w=json.load(gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'want.json.gz'),'rt'))
x0,x1,y0,y1,z0,z1=w['box'];m=sys.argv[2]
live=region.read(sys.argv[1],x0,x1,y0,y1,z0,z1)
f=lambda b:{'cave_air':'air','void_air':'air','grass_block[snowy=false]':'grass_block','cherry_slab[type=bottom,waterlogged=false]':'cherry_slab'}.get(b,b)
exp={(x,y,z):(n if m=='after' else o) for x,y,z,o,n in w['diff']}
bad=[]
for c,b in live.items():
    x,y,z=c;b=f(b)
    if c in exp:e=exp[c]
    elif y>=65 and m!='after':e='cherry_slab' if y==65 and(x in(x0,x1) or z in(z0,z1)) else 'air'
    else:continue
    if b!=e:bad.append((c,e,b))
print('应核对',len(exp),'格；不一致',len(bad))
for k,v in collections.Counter((e.split('[')[0],b.split('[')[0]) for _,e,b in bad).most_common(20):print(v,'应为',k[0],'实际',k[1])
for q in bad[:15]:print(*q)
