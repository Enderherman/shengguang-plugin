"""生存一区地皮世界「圣光宫」生成器。局部坐标：i 0..63 自西向东，k 0..134 自南向北，y 为实际高度。"""
import math,random,json,sys
R=random.Random(1231)
C={}
NI,NK=64,135
X=lambda i:-138+i
Z=lambda k:-4-k
FL={'east':'west','west':'east'}
def mb(b):
    if '[' not in b:return b
    n,p=b[:-1].split('[');o=[]
    for q in p.split(','):
        a,v=q.split('=')
        if a in('facing',):v=FL.get(v,v)
        elif a in FL:a=FL[a]
        elif a=='hinge':v={'left':'right','right':'left'}[v]
        o.append(a+'='+v)
    return n+'['+','.join(sorted(o))+']'
def p1(i,y,k,b):
    if -1<=i<=NI and -1<=k<=NK:C[(i,y,k)]=b
def p(i,y,k,b,m=True):
    p1(i,y,k,b)
    if m:p1(NI-1-i,y,k,mb(b))
def box(i0,i1,y0,y1,k0,k1,b,m=True):
    for y in range(y0,y1+1):
        for k in range(k0,k1+1):
            for i in range(i0,i1+1):p(i,y,k,b,m)
def g(i,y,k):return C.get((i,y,k),'')
def st(b,f,h='bottom'):return f'{b}_stairs[facing={f},half={h}]'
def sl(b,t='bottom'):return f'{b}_slab[type={t}]'
def pick(*o):return R.choice(o)
AIR='air'
BL,YE,WH='blue_concrete','yellow_concrete','smooth_quartz'
RED='red_concrete';WALL='red_terracotta'
FEN='pale_oak_fence'
# ---------------------------------------------------------------- 屋顶
def prof(s,y):
    """b/t 半砖缓坡，s 楼梯 45 度，f 陡坡（两格）。返回每圈 [(y,型)]"""
    o=[]
    for c in s:
        if c=='b':o.append((y,'b'))
        elif c=='t':o.append((y,'t'));y+=1
        elif c=='s':o.append((y,'s'));y+=1
        elif c=='f':o.append((y,'f'));y+=2
    return o,y
def roof(i0,i1,k0,k1,y,s,gable=None,ax='i',stop=None,m=False,main=BL,trim=YE,wallb='red_concrete',tip=True):
    """矩形屋顶。gable=歇山收山圈数，ax=正脊方向，stop=只做外圈几圈（重檐下层）"""
    P,yt=prof(s,y);n=len(P)
    def D(i,k):
        di=min(i-i0,i1-i);dk=min(k-k0,k1-k)
        if gable is not None:
            if ax=='i' and di>=gable and dk>=di: di=999
            if ax=='k' and dk>=gable and di>=dk: dk=999
        return di,dk
    top={}
    for i in range(i0,i1+1):
        for k in range(k0,k1+1):
            di,dk=D(i,k);d=min(di,dk)
            if stop is not None and d>=stop:continue
            d=min(d,n-1);yy,t=P[d]
            f=('east' if i-i0<i1-i else 'west') if di<dk else ('north' if k-k0<k1-k else 'south')
            c=trim if d==0 else main
            if t=='b':p(i,yy,k,sl(c),m)
            elif t=='t':p(i,yy,k,sl(c,'top'),m)
            elif t=='s':p(i,yy,k,st(c,f),m)
            else:p(i,yy,k,c,m);p(i,yy+1,k,st(c,f),m)
            if d>0 and t!='t' :
                p(i,yy-1,k,main if t!='b' else 'spruce_slab[type=top]',m)
            top[i,k]=(yy+(2 if t=='f' else 1),t,di,dk,d)
    # 山花
    if gable is not None:
        for (i,k),(ty,t,di,dk,d) in top.items():
            a,b=(i-i0,i1-i) if ax=='i' else (k-k0,k1-k);e=min(a,b)
            q=min(k-k0,k1-k) if ax=='i' else min(i-i0,i1-i)
            if e==gable and q>gable:
                for yy in range(P[gable][0]+1,ty-1):p(i,yy,k,wallb,m)
                p(i,ty,k,trim+'_slab[type=bottom]',m)          # 垂脊
                if q>=n-2:p(i,ty-3,k,'gold_block',m)
            if e==gable-1 and q>=gable:p(i,P[gable-1][0]+1,k,sl(trim),m)
    # 戗脊（四角斜脊）
    lim=gable if gable is not None else (n if stop is None else stop)
    for r in range(0,min(lim+(1 if gable is not None else 0),n)):
        for i,k in((i0+r,k0+r),(i1-r,k0+r),(i0+r,k1-r),(i1-r,k1-r)):
            if (i,k) in top:
                ty,t=top[i,k][:2]
                p(i,ty-(1 if t=='b' else 0),k,sl(trim,'double') if t=='b' and 0<r else sl(trim),m)
                if t in 'sf':p(i,ty-1,k,st(trim,'north' if k-k0<k1-k else 'south'),m)
    if tip:
        y0=P[0][0]
        for a,b,u,v in((i0,k0,-1,-1),(i1,k0,1,-1),(i0,k1,-1,1),(i1,k1,1,1)):
            p(a,y0,b,trim,m)
            p(a+u,y0,b+v,sl(trim,'top'),m);p(a+u,y0+1,b+v,sl(trim),m)
            p(a+u,y0+2,b+v,'lightning_rod[facing=up]',m) if 0 else None
            p(a+u,y0-1,b+v,'lantern[hanging=true]',m)
    # 正脊
    if stop is None:
        yt=P[-1][0]+(2 if P[-1][1]=='f' else 1)
        cells=[(i,k) for (i,k),v in top.items() if v[4]==n-1]
        a0=min(c[0] for c in cells);a1=max(c[0] for c in cells);b0=min(c[1] for c in cells);b1=max(c[1] for c in cells)
        if ax=='i':
            km=[(k0+k1)//2]+([(k0+k1)//2+1] if (k0+k1)%2 else [])
            for i in range(a0,a1+1):
                for k in km:p(i,yt-1,k,trim,m);p(i,yt,k,trim,m)
            for i,f in((a0,'east'),(a1,'west')):
                for k in km:p(i,yt+1,k,'gold_block',m);p(i,yt+2,k,st(trim,f),m)
        else:
            im=[(i0+i1)//2]+([(i0+i1)//2+1] if (i0+i1)%2 else [])
            for k in range(b0,b1+1):
                for i in im:p(i,yt-1,k,trim,m);p(i,yt,k,trim,m)
            for k,f in((b0,'north'),(b1,'south')):
                for i in im:p(i,yt+1,k,'gold_block',m);p(i,yt+2,k,st(trim,f),m)
    return yt
def dougong(i0,i1,k0,k1,y,m=False):
    """檐下斗拱：一圈彩画额枋 + 倒楼梯挑檐"""
    def ring(a0,a1,b0,b1):
        for i in range(a0,a1+1):yield i,b0,'north',i;yield i,b1,'south',i
        for k in range(b0+1,b1):yield a0,k,'east',k;yield a1,k,'west',k
    for i,k,f,t in ring(i0,i1,k0,k1):
        p(i,y,k,('cyan_terracotta','blue_terracotta','green_terracotta','blue_terracotta')[t%4] if (t%5) else 'gold_block',m)
    for i,k,f,t in ring(i0-1,i1+1,k0-1,k1+1):
        p(i,y,k,st('warped' if t%2 else 'waxed_oxidized_cut_copper',f,'top'),m)
# ---------------------------------------------------------------- 殿身
def hall(i0,i1,k0,k1,y,h,front,step=3,m=False,doors=1,floor=None):
    """柱廊殿：外圈柱，内缩一格为墙。front 为正面方向集合"""
    fl=floor or 'polished_andesite'
    for i in range(i0,i1+1):
        for k in range(k0,k1+1):p(i,y-1,k,WH if i in(i0,i1) or k in(k0,k1) else (fl if (i+k)%2 else 'smooth_stone'),m)
    def iscol(t,a,b):return (t-a)%step==0 and t-a<=(b-a)//2 or (b-t)%step==0 and b-t<=(b-a)//2
    for yy in range(y,y+h):
        for i in range(i0,i1+1):
            for k in(k0,k1):
                if iscol(i,i0,i1):p(i,yy,k,WH if yy==y else RED,m)
        for k in range(k0,k1+1):
            for i in(i0,i1):
                if iscol(k,k0,k1):p(i,yy,k,WH if yy==y else RED,m)
    a0,a1,b0,b1=i0+2,i1-2,k0+2,k1-2
    for side in('south','north','west','east'):
        ln=[(i,b0 if side=='south' else b1) for i in range(a0,a1+1)] if side in('south','north') else [(a0 if side=='west' else a1,k) for k in range(b0,b1+1)]
        L=len(ln)
        for j,(i,k) in enumerate(ln):
            e=min(j,L-1-j);mid=abs(j-(L-1)/2)
            for q in range(h):
                yy=y+q
                if e%4==0 and mid>2.6 :b='stripped_mangrove_log'
                elif side in front:
                    if mid<doors+.6 and q<h-2:b=AIR
                    elif q==h-1:b='red_concrete'
                    elif q==h-2:b='waxed_copper_trapdoor[facing=%s,half=bottom,open=true]'%side if 0 else 'orange_stained_glass_pane'
                    elif q==0:b='mangrove_planks'
                    else:b='mangrove_trapdoor[facing=%s,half=bottom,open=true]'%side if 0 else 'yellow_stained_glass_pane' if q%2 else 'mangrove_fence'
                else:b='polished_diorite' if q==0 else WALL if q<h-1 else 'red_concrete'
                p(i,yy,k,b,m)
    return a0,a1,b0,b1
def ringwalk(i0,i1,k0,k1):
    for i in range(i0,i1+1):yield i,k0;yield i,k1
    for k in range(k0+1,k1):yield i0,k;yield i1,k
# ================================================================ 地面
def noise(i,k,s=1):return (math.sin(i*.9*s+k*.37)+math.sin(k*.71*s-i*.23)+math.sin((i+k)*.31*s))/3
for i in range(-1,NI+1):
    for k in range(-1,NK+1):p1(i,64,k,'grass_block')
# 内院铺地
for i in range(4,60):
    for k in range(9,130):
        a=min(i,63-i)
        if a>=26:b=WH if a in(26,) else ('polished_diorite' if (i//2+k//2)%2 else 'smooth_quartz')
        elif a>=24:b='polished_andesite'
        else:b='smooth_stone' if (i%6 in(0,) or k%6==0) else pick('stone_bricks','stone_bricks','polished_andesite','andesite','stone_bricks')
        p1(i,64,k,b)
for k in range(9,64):                                    # 御道金线
    if k%8==0:
        for a in(28,31):p(a,64,k,'gold_block')
        for a in(29,30):p(a,64,k,'light_blue_concrete')
# ================================================================ 宫墙
def wallcol(i,k,hor,m):
    """hor: 墙沿 k 走(True) 或沿 i 走"""
    for y in range(65,72):p(i,y,k,'polished_diorite' if y==65 else WH if y==66 else WALL,m)
for k in range(8,132):
    for i in(2,3):wallcol(i,k,True,True)
    p(2,71,k,RED);p(3,71,k,RED)
    p(1,71,k,st('warped','east','top'));p(4,71,k,st('warped','west','top'))
    p(1,72,k,sl(BL));p(4,72,k,sl(BL));p(2,72,k,st(BL,'east'));p(3,72,k,st(BL,'west'))
    p(2,73,k,sl(YE));p(3,73,k,sl(YE))
    if k%6==2:
        for i in(1,4):
            for y in range(65,71):p(i,y,k,WH if y<67 else RED)
for kk in(7,130):
    for i in range(8 if kk==7 else 2,56 if kk==7 else 62):
        for k in(kk,kk+1):wallcol(i,k,False,False)
        for k in(kk,kk+1):p(i,71,k,RED,False)
        for k,f in((kk-1,'north'),(kk+2,'south')):
            p(i,71,k,st('warped',f,'top'),False);p(i,72,k,sl(BL),False)
        p(i,72,kk,st(BL,'north'),False);p(i,72,kk+1,st(BL,'south'),False)
        for k in(kk,kk+1):p(i,73,k,sl(YE),False)
        if i%6==1 or (63-i)%6==1:
            for k in(kk-1,kk+2):
                for y in range(65,71):p(i,y,k,WH if y<67 else RED,False)
# ================================================================ 午门
def gate():
    a,b,c,d=13,50,3,14
    for i in range(a,b+1):
        for k in range(c,d+1):
            for y in range(65,75):
                e=min(i-a,b-i,k-c,d-k)
                if y==65 or y==66:bb='polished_diorite'
                elif y==67:bb=WH
                elif y==74:bb=WH
                else:bb=WALL if e<2 else 'stone_bricks'
                p1(i,y,k,bb)
            p1(i,64,k,'polished_andesite')
            p1(i,75,k,'smooth_stone' if (i+k)%2 else 'polished_andesite')
    for i,k in ringwalk(a,b,c,d):                       # 城垛
        p1(i,76,k,'quartz_bricks')
        if (i+k)%3:p1(i,77,k,sl(WH) if (i+k)%3==1 else sl(WH))
    # 三门洞
    for k in range(c,d+1):
        for i in range(29,35):
            for y in range(65,72):
                e=min(i-29,34-i)
                if y<=69 or (y==70 and e>=1) or(y==71 and e>=2):p1(i,y,k,AIR)
            p1(i,64,k,WH if 30<=i<=33 else 'gold_block')
        p(29,70,k,st(WH,'west','top'));p(30,71,k,st(WH,'west','top'))
        for i in range(20,24):
            for y in range(65,70):
                e=min(i-20,23-i)
                if y<=68 or e>=1:p(i,y,k,AIR)
            p(i,64,k,WH)
        p(20,69,k,st(WH,'west','top'));p(23,69,k,st(WH,'east','top'))
        if k in(5,9,12):
            p(31,71,k,'lantern[hanging=true]')
    for k in(c,d):                                       # 门洞石边
        for y in range(67,72):p(28,y,k,WH);p(19,y,k,WH) if y<70 else 0;p(24,y,k,WH) if y<70 else 0
        for i in range(28,36):p1(i,72,k,'gold_block' if i in(28,35) else WH)
        for i in range(19,25):p(i,70,k,WH)
    # 门匾
    for i in range(29,35):p1(i,73,c,BL);
    # 楼：重檐庑殿
    Y=76
    for i in range(18,46):
        for k in range(4,14):p1(i,Y-1,k,WH if i in(18,45) or k in(4,13) else 'polished_andesite')
    A=hall(19,44,4,13,Y,6,('south','north'),step=5,doors=2)
    dougong(19,44,4,13,Y+6)
    roof(17,46,2,15,Y+7,'btsssss',stop=5)
    box(22,41,Y+7,Y+12,7,10,WALL,False)
    for i in range(22,42):
        for k in(6,11):
            for y in range(Y+8,Y+13):p1(i,y,k,RED if (i-22)%5==0 or (41-i)%5==0 else 'yellow_stained_glass_pane' if y<Y+12 else RED)
    for k in range(7,11):
        for i in(22,41):
            for y in range(Y+8,Y+13):p1(i,y,k,RED)
    dougong(21,42,6,11,Y+12)
    roof(19,44,4,13,Y+13,'btssf',gable=3,ax='i')
    # 上城台的台阶（北侧两边）
    for n in range(11):
        i=14+n if False else 0
    for n in range(10):
        for k in(15,16):
            for y in range(65,65+n):p(13+9-n,y,k,'stone_bricks')
            p(13+9-n,65+n,k,st(WH,'west'))
        for y in range(65,66+n+1):p(13+9-n,y,17,'quartz_bricks' if y>65+n-1 else WALL)
    box(11,12,65,74,15,17,WALL);box(11,12,75,75,15,17,WH)
    for i in(11,12):p(i,76,17,'quartz_bricks')
    for k in(15,16,17):p(11,76,k,'quartz_bricks')
    for k in(14,):
        p(12,75,k,WH)
        for y in range(65,75):p(12,y,k,WALL)
    for y in(76,77):p(13,y,14,AIR)
    p(14,76,14,'quartz_bricks')
    p(12,76,14,AIR);p(11,76,14,'quartz_bricks')
    for y in range(65,76):p(11,y,14,WALL)
gate()
# ================================================================ 四角：南面角楼，北面宝塔
def tower(ci,ck):
    a,b,c,d=ci-4,ci+4,ck-4,ck+4
    for y in range(65,76):
        for i in range(a,b+1):
            for k in range(c,d+1):p(i,y,k,'polished_diorite' if y<67 else WH if y in(67,75) else WALL)
    for i,k in ringwalk(a,b,c,d):
        if (i+k)%2==0:p(i,76,k,sl(WH))
    for i in range(a+1,b):
        for k in range(c+1,d):
            e=min(i-a-1,b-1-i,k-c-1,d-1-k)
            for y in range(76,81):
                if e==0:p(i,y,k,RED if (i-a-1) in(0,6) and (k-c-1)in(0,6) else 'mangrove_planks' if y==76 else RED if y==80 else ('yellow_stained_glass_pane' if (i-a+k-c)%2 else 'mangrove_fence'))
    for y in(77,78):p(ci,y,ck,'air')
    p(ci,79,ck,'ochre_froglight[axis=y]')
    dougong(a+1,b-1,c+1,d-1,81,True)
    roof(a-1,b+1,c-1,d+1,82,'bts',stop=3,m=True)
    for i in range(ci-2,ci+3):
        for k in range(ck-2,ck+3):
            for y in range(82,86):p(i,y,k,RED if y>84 or abs(i-ci)==2==abs(k-ck) else 'yellow_stained_glass' if (abs(i-ci)==2 or abs(k-ck)==2) else 'ochre_froglight[axis=y]')
    dougong(ci-2,ci+2,ck-2,ck+2,86,True)
    roof(ci-4,ci+4,ck-4,ck+4,87,'btsff',m=True)
    for j,q in enumerate(('gold_block','gold_block','yellow_concrete','lightning_rod[facing=up]')):p(ci,93+j,ck,q)
tower(6,7)
def pagoda(ci,ck):
    def oct_(r):return [(i,k) for i in range(-r,r+1) for k in range(-r,r+1) if abs(i)+abs(k)<=r*1.45+.3]
    y=65
    for j,r in enumerate((7,)):
        S=set(oct_(r))
        for i,k in S:
            p(ci+i,y,k+ck,'polished_diorite');p(ci+i,y+1,ck+k,WH)
            if any((i+a,k+b) not in S for a,b in((1,0),(-1,0),(0,1),(0,-1))) and abs(i)>1 and abs(k)>1:p(ci+i,y+2,ck+k,FEN)
    for a in(-1,0,1):
        p(ci+a,65,ck-8,st(WH,'north'));p(ci+a,66,ck-7,st(WH,'north'));p(ci+a,65,ck-7,WH)
    y=67
    for f,(r,h) in enumerate(((5,6),(5,5),(4,5),(4,5),(3,4),(3,4),(2,4))):
        S=set(oct_(r))
        edge={c for c in S if any((c[0]+a,c[1]+b) not in S for a,b in((1,0),(-1,0),(0,1),(0,-1)))}
        for i,k in S:
            p(ci+i,y-1,ck+k,'mangrove_planks' if f else 'polished_andesite')
            for q in range(h):
                if (i,k) in edge:
                    ax=min(abs(i),abs(k))
                    if ax==0 and q<3 and q<h-1:b=AIR if (f==0 and k<0 and q<3) else 'yellow_stained_glass_pane'
                    elif ax<=1 and r>2 and q in(1,2):b='mangrove_fence'
                    elif q==h-1:b=pick('cyan_terracotta','blue_terracotta')
                    elif abs(abs(i)-abs(k))<=1 or ax==1:b=RED if ax>1 else WH
                    else:b=WH
                    p(ci+i,y+q,ck+k,b)
                elif q==h-1 and (i,k)==(0,0):p(ci,y+q,ck,'lantern[hanging=true]')
        y+=h
        for i,k in oct_(r+2):                            # 腰檐
            d=min((r+2)*1-max(abs(i),abs(k)),((r+2)*1.45+.3-abs(i)-abs(k))/1.4)
            if (i,k) in S:
                p(ci+i,y,ck+k,BL if f<6 else BL);continue
            fc=('west' if i>0 else 'east') if abs(i)>abs(k) else ('south' if k>0 else 'north')
            if d<1:p(ci+i,y,ck+k,sl(YE));
            else:p(ci+i,y,ck+k,st(BL,fc))
        for i,k in S:
            if (i,k) in edge:p(ci+i,y,ck+k,BL)
        q=r+2
        e=int(q*.45+.2)
        for a,b in((q,e),(e,q)):
            for s in(1,-1):
                for t in(1,-1):p(ci+a*s,y+1,ck+b*t,sl(YE));p(ci+a*s,y-1,ck+b*t,'lantern[hanging=true]')
        y+=1
    for r,n in((2,1),(1,2),(0,1)):
        for _ in range(n):
            for i in range(-r,r+1):
                for k in range(-r,r+1):p(ci+i,y,ck+k,BL if r else 'gold_block')
            y+=1
    for q in('gold_block','yellow_concrete','gold_block','end_rod[facing=up]','lightning_rod[facing=up]'):p(ci,y,ck,q);y+=1
pagoda(10,122)
# ================================================================ 金水河与三座桥
def rv(i):return 24-3*math.cos((min(i,63-i)-31.5)/27*math.pi*.9)
for i in range(4,60):
    c=round(rv(i))
    for k in range(c-4,c+5):
        d=abs(k-c)
        if d<=3:
            p1(i,64,k,'water[level=0]');p1(i,63,k,'water[level=0]');p1(i,62,k,pick('sand','gravel','prismarine','clay'))
            for y in(63,62):
                if d==3:p1(i,y,k,'stone_bricks')
        else:
            p1(i,64,k,WH)
            if g(i,65,k)=='':p1(i,65,k,FEN)
for i in range(5,59):
    c=round(rv(i))
    for k in range(c-6,c+7):
        if g(i,65,k)==FEN and g(i,64,k)!=WH:C.pop((i,65,k))
def bridge(i0,i1,m):
    ii=range(i0,i1+1);cc=round(rv((i0+i1)//2 if i0<32 else 31))
    H={}
    for k in range(cc-7,cc+8):
        d=abs(k-cc);h=max(0,round(4*(1-(d/7.2)**2)))
        H[k]=h/2
    for i in ii:
        for k in range(cc-7,cc+8):
            h=H[k];yy=65+int(h)
            for y in range(65,yy):p(i,y,k,WH,m)
            C.pop((i,65,k),None) if h==0 else None
            if m:C.pop((63-i,65,k),None) if h==0 else None
            if abs(k-cc)<=4:p(i,64,k,WH if abs(k-cc)>=3 else 'water[level=0]',m)
            if h>=1 and abs(k-cc)<3:p(i,65,k,WH if h>=1 else AIR,m)
            if h%1:p(i,yy,k,sl(WH),m)
            if i in(i0,i1):
                for y in range(65,yy+1):p(i,y,k,WH,m)
                p(i,yy+1 if h else 65,k,FEN if k%3 else 'quartz_pillar[axis=y]',m)
                if k%3==0:p(i,(yy+1 if h else 65)+1,k,sl(WH),m)
bridge(28,35,False);bridge(18,22,True)
# ================================================================ 圣光广场
pc,PK=31.5,45.5
for i in range(NI):
    for k in range(NK):
        dx,dz=i-pc,k-PK;r=math.hypot(dx,dz)
        if r<9.6:
            t=(math.degrees(math.atan2(dz,dx))+360)%45
            if r<2:b='ochre_froglight[axis=y]' if r<1 else 'gold_block'
            elif r<6.6:b='yellow_concrete' if min(t,45-t)<16*(1-(r-2)/5.6)+2 else 'white_concrete'
            elif r<7.6:b='gold_block' 
            elif r<8.6:b=BL
            else:b=WH
            p1(i,64,k,b)
# ================================================================ 配殿
def side():
    a,b,c,d=6,16,35,56
    for i in range(a-1,b+3):
        for k in range(c-1,d+2):
            if i<=b+1:p(i,65,k,'polished_diorite');p(i,66,k,WH)
    for i,k in ringwalk(a-1,b+1,c-1,d+1):
        if not(i==b+1 and 42<=k<=49):p(i,67,k,FEN if (i+k)%4 else 'quartz_pillar[axis=y]')
    for k in range(42,50):p(b+1,66,k,st(WH,'west'));p(b+2,65,k,st(WH,'west'))
    A=hall(a,b,c,d,67,6,('east',),step=3 if 0 else 7 if 0 else 3,m=True,doors=1)
    dougong(a,b,c,d,73,True)
    for i in range(a+1,b):
        for k in range(c+1,d):p(i,73,k,'dark_oak_planks')
    roof(a-2,b+2,c-2,d+2,74,'btsssf'+'fs' if 0 else 'btsssff',gable=3,ax='k',m=True)
    for k in(39,45,46,52):p(11,72,k,'lantern[hanging=true]')
side()
# 东西侧门
def sidegate():
    for i in range(1,5):
        for k in range(29,35):
            for y in range(65,74):p(i,y,k,AIR)
            p(i,64,k,WH)
    for k in(29,34):
        for i in(1,2,3,4):
            for y in range(65,71):p(i,y,k,RED if y>66 else WH)
    for k in range(28,36):
        for i in(2,3):p(i,70,k,'gold_block' if k in(31,32) else 'blue_terracotta')
    dougong(1,4,28,35,71,True)
    roof(0,5,27,36,72,'bts',gable=2 if 0 else None,ax='k',m=True)
    for i in range(1,5):p(i,69,31,'air')
    p(2,69,30,'lantern[hanging=true]');p(2,69,33,'lantern[hanging=true]')
sidegate()
# ================================================================ 三层汉白玉坛 + 圣光殿
CK=88.5;cx=31.5
def dist(i,k):return math.hypot(i-cx,k-CK)
def rim(i,k,r):return dist(i,k)<r and any(dist(i+a,k+b)>=r for a,b in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)))
T=((26,65,67),(21.6,68,70),(17.2,71,73))
for r,y0,y1 in T:
    for i in range(NI):
        for k in range(NK):
            d=dist(i,k)
            if d>=r:continue
            rm=rim(i,k,r)
            for y in range(y0,y1+1):
                p1(i,y,k,('polished_diorite' if y==y0 else 'chiseled_quartz_block' if (i+k)%3==0 and y==y0+1 else 'quartz_bricks' if y==y0+1 else WH) if rm else 'stone_bricks' if y<y1 else ('smooth_quartz' if int(d)%4 else 'polished_diorite'))
            if rm:
                po=(i*7+k*5)%4==0
                p1(i,y1+1,k,'quartz_pillar[axis=y]' if po else FEN)
                if po:p1(i,y1+2,k,sl(WH))
def flight(w,ax,sg):
    """四面大台阶，ax='k' 南北 / 'i' 东西，sg 朝外方向"""
    for q in range(-w,w):
        t=q+.5;
        for r,y0,y1 in T:
            R0=int(r)
            for n in range(3):
                for kk in range(3):pass
            for n in range(3):
                off=R0+ (2-n) -.0+.5-0
                y=y0+n
                if ax=='k':i=int(cx+t);k=int(CK+sg*(off))
                else:k=int(CK+t);i=int(cx+sg*(off))
                f={('k',-1):'north',('k',1):'south',('i',-1):'east',('i',1):'west'}[ax,sg]
                if ax=='i' and not(5<=i<=58):continue
                e=abs(t)>w-1
                carved=ax=='k' and sg==-1 and abs(t)<2
                for yy in range(65,y):p1(i,yy,k,'smooth_quartz')
                p1(i,y,k,('quartz_block' if e else st('light_blue_concrete' if abs(t)<1 else YE,f) if carved else st(WH,f)))
                p1(i,y+1,k,FEN if e else AIR)
                if not e:
                    for yy in(y+2,y+3):p1(i,yy,k,AIR)
            # 坛沿开口
            for z in range(-3,1):
                off=R0+z+.5-0
                if z>=0:continue
                if ax=='k':i=int(cx+t);k=int(CK+sg*off)
                else:k=int(CK+t);i=int(cx+sg*off)
                if abs(t)<w-1:
                    if g(i,y1+1,k) in(FEN,'quartz_pillar[axis=y]'):p1(i,y1+1,k,AIR);p1(i,y1+2,k,AIR)
flight(6,'k',-1);flight(4,'k',1);flight(3,'i',-1);flight(3,'i',1)
def rroof(r0,r1,y,fn,main=BL):
    """圆檐：fn(离檐口的距离)->高度"""
    hs={}
    for i in range(NI):
        for k in range(NK):
            d=dist(i,k)
            if d<r0 and d>=r1:hs[i,k]=(round(2*fn(r0-d)),d)
    for (i,k),(h,d) in hs.items():
        lo=min([hs[c][0] for c in((i+1,k),(i-1,k),(i,k+1),(i,k-1)) if c in hs]+[h])
        e=d>r0-1.15
        c=YE if e else main
        yy=y+h//2
        dx,dz=cx-i,CK-k
        f=('east' if dx>0 else 'west') if abs(dx)>abs(dz) else ('north' if dz>0 else 'south')
        for q in range(y+max(0,lo//2-1),yy):p1(i,q,k,c)
        if h%2:p1(i,yy,k,st(c,f) if h-lo>=2 else sl(c))
        elif h==0:p1(i,yy,k,sl(c))
    return hs
def eave(r,y):
    for i in range(NI):
        for k in range(NK):
            d=dist(i,k);t=int((math.degrees(math.atan2(k-CK,i-cx))+360)/7.5)
            if r-1.1<=d<r:p1(i,y,k,('gold_block','blue_terracotta','cyan_terracotta')[t%3])
            elif r<=d<r+1.1:
                dx,dz=cx-i,CK-k;f=('east' if dx>0 else 'west') if abs(dx)>abs(dz) else ('north' if dz>0 else 'south')
                p1(i,y,k,st('warped' if t%2 else 'waxed_oxidized_cut_copper',f,'top'))
def temple():
    Y=74
    for i in range(NI):
        for k in range(NK):
            d=dist(i,k);an=(math.degrees(math.atan2(k-CK,i-cx))+360)%360
            if d<14.3:
                p1(i,Y-1,k,WH if d>13 else ('polished_andesite' if int(d)%2 else 'smooth_stone') if d>10.6 else (BL if 8<=d<9 else 'gold_block' if 4<=d<5 else 'light_blue_concrete' if d<4 else 'white_concrete'))
            for a,b in((10.6,11.6),):
                if a<=d<b:
                    q30=min(an%30,30-an%30)
                    door=min(abs(an-t) for t in(90,270))<14 or min(an,360-an)<11 or abs(an-180)<11
                    for y in range(Y,Y+9):
                        z=y-Y
                        if door and z<6:bb=AIR
                        elif q30<3.2:bb=RED
                        elif door and z==6:bb='gold_block'
                        elif z==0:bb='mangrove_planks'
                        elif z in(1,2,3,5,6):bb='yellow_stained_glass' if z%2 else 'orange_stained_glass' 
                        elif z==4:bb='mangrove_planks'
                        else:bb=RED
                        p1(i,y,k,bb)
    for n in range(16):                                  # 外圈檐柱
        a=math.radians(n*22.5+11.25);i=round(cx+13.2*math.cos(a));k=round(CK+13.2*math.sin(a))
        for y in range(Y,Y+9):p1(i,y,k,WH if y==Y else 'gold_block' if y==Y+7 else RED)
    eave(14.2,Y+9);eave(11.6,Y+9)
    for i in range(NI):
        for k in range(NK):
            if 11.6<=dist(i,k)<13.2:p1(i,Y+9,k,'warped_planks')
    rroof(17.2,9.4,Y+10,lambda t:t*.55+max(0,t-3)**1.5*.13)
    y2=Y+10
    for y in range(y2,y2+9):
        for i in range(NI):
            for k in range(NK):
                d=dist(i,k);an=(math.degrees(math.atan2(k-CK,i-cx))+360)%30
                if 8.6<=d<9.6:p1(i,y,k,RED if min(an,30-an)<4 or y>=y2+8 or y<y2+5 else 'yellow_stained_glass')
    eave(9.6,y2+9)
    rroof(12.8,7.2,y2+10,lambda t:t*.6+max(0,t-2)**1.5*.15)
    y3=y2+10
    for y in range(y3,y3+8):
        for i in range(NI):
            for k in range(NK):
                d=dist(i,k);an=(math.degrees(math.atan2(k-CK,i-cx))+360)%45
                if 6.4<=d<7.4:p1(i,y,k,RED if min(an,45-an)<6 or y==y3+7 or y<y3+4 else 'yellow_stained_glass')
    eave(7.4,y3+8)
    H=lambda t:t*.6+max(0,t-2)**1.62*.21
    rroof(10.6,0,y3+9,H)
    yt=y3+9+round(H(10))
    def disc(y,r,b):
        for i in range(NI):
            for k in range(NK):
                if dist(i,k)<r:p1(i,y,k,b)
    disc(yt,2.3,'gold_block')
    for j,(r,b) in enumerate(((1.6,YE),(1.6,'gold_block'),(2.3,'gold_block'),(2.3,'gold_block'),(1.6,'gold_block'),(.8,'gold_block'),(.8,YE))):disc(yt+1+j,r,b)
    for i in(31,32):
        for k in(88,89):p1(i,yt+8,k,'end_rod[facing=up]')
    print('殿顶 y',yt+8,file=sys.stderr)
    # 藻井与殿内
    for i in range(NI):
        for k in range(NK):
            d=dist(i,k)
            if 7.4<=d<8.6:p1(i,y2+9,k,'gold_block' if int(math.degrees(math.atan2(k-CK,i-cx))+360)%30<8 else BL)
            if 9.6<=d<10.6:p1(i,Y+9,k,BL)
            if 5<=d<6.4:p1(i,y3+8,k,BL if d<5.7 else 'gold_block')
            if d<5:p1(i,y3+8,k,'ochre_froglight[axis=y]' if d<1 else 'gold_block' if 2<=d<3 or d>=4.2 else BL)
    for s in(-1,1):                                      # 四根龙井柱
        for t in(-1,1):
            a,b=int(cx+s*5.5),int(CK+t*5.5)
            for u in(0,s):
                for v in(0,t):
                    for y in range(Y,y3+8):
                        z=y-Y
                        if dist(a+u,b+v)<8.4:p1(a+u,y,b+v,WH if z==0 else 'gold_block' if (z+(u!=0)+2*(v!=0))%7 in(0,) else RED)
    for i in range(NI):                                  # 圣光之心
        for k in range(NK):
            for y in range(Y+6,Y+14):
                e=math.sqrt((i-cx)**2+(k-CK)**2+(y-(Y+9.5))**2)
                if e<2.6:p1(i,y,k,'ochre_froglight[axis=y]' if e<1.7 else 'yellow_stained_glass' if (i+y+k)%2 else 'white_stained_glass')
            d=dist(i,k)
            if d<3.4:p1(i,Y,k,sl(WH) if d>2.4 else WH)
            if d<1.6:p1(i,Y+1,k,'gold_block');
            if d<.8:p1(i,Y+2,k,'end_rod[facing=up]')
    for k in(88,89):
        for i in(31,32):
            for y in range(Y+13,y3+8):p1(i,y,k,'iron_chain[axis=y]') if i==31 and k==88 and 0 else None
    for n in range(8):
        a=math.radians(n*45+22.5);i=round(cx+9.2*math.cos(a));k=round(CK+9.2*math.sin(a))
        for y,b in((Y,'chiseled_quartz_block'),(Y+1,'lantern[hanging=false]')):p1(i,y,k,b)
temple()
# 殿内：檐口暗灯、宫灯、供桌
for i in range(NI):
    for k in range(NK):
        d=dist(i,k);an=(math.degrees(math.atan2(k-CK,i-cx))+360)%360
        if 9.6<=d<10.6:
            p1(i,83,k,'ochre_froglight[axis=y]' if min(an%30,30-an%30)<6 else 'gold_block' if int(an/5)%2 else BL)
        if 7.4<=d<8.6:
            p1(i,93,k,'ochre_froglight[axis=y]' if min(an%45,45-an%45)<6 else BL)
        if 5<=d<5.8:p1(i,101,k,'ochre_froglight[axis=y]' if min(an%45,45-an%45)<9 else BL)
        if 7<=d<8 and an%90>25 and an%90<65 and 0:p1(i,74,k,'red_carpet')
for n in range(8):
    a=math.radians(n*45+22.5);i=round(cx+9.2*math.cos(a));k=round(CK+9.2*math.sin(a))
    p1(i,82,k,'iron_chain[axis=y]');p1(i,81,k,'iron_chain[axis=y]');p1(i,80,k,'lantern[hanging=true]')
# 配殿陈设：书架、茶桌、宫灯
for k in range(38,54):
    if k not in(41,45,46,50):
        for y in(67,68,69):p(9,y,k,'bookshelf')
    elif k in(41,50):
        p(9,67,k,'chiseled_quartz_block');p(9,68,k,'potted_flowering_azalea_bush')
for k in(39,42,49,52):
    p(12,67,k,'mangrove_fence');p(12,68,k,'red_carpet')
    p(12,67,k-1,st('mangrove','south')) ;p(12,67,k+1,st('mangrove','north'))
for k in(39,42,49,52):p(14,72,k,'lantern[hanging=true]');p(9,72,k,'lantern[hanging=true]')
for k in(45,46):p(9,67,k,'gold_block');p(9,68,k,'lantern[hanging=false]')
for i in range(10,16):
    for k in(45,46):p(i,67,k,'blue_carpet')
# 午门楼内
for i in(24,28):
    p(i,81,8,'lantern[hanging=true]');p(i,81,9,'air')
for k in range(4,14):
    for i in range(30,34):
        if g(i,76,k) in('','air'):p1(i,76,k,'red_carpet')
# ================================================================ 后殿 藏书阁
def rear():
    a,b,c,d=21,42,118,128
    box(a-1,b+1,65,65,c-1,d+1,'polished_diorite',False);box(a-1,b+1,66,66,c-1,d+1,WH,False)
    for i,k in ringwalk(a-1,b+1,c-1,d+1):
        if not(k==c-1 and 28<=i<=35):p1(i,67,k,FEN if (i+k)%4 else 'quartz_pillar[axis=y]')
    for i in range(28,36):p1(i,66,c-1,st(WH,'north'));p1(i,65,c-2,st(WH,'north'))
    hall(a,b,c,d,67,6,('south',),step=3,doors=2)
    dougong(a,b,c,d,73)
    box(a+1,b-1,73,73,c+1,d-1,'dark_oak_planks',False)
    roof(a-2,b+2,c-2,d+2,74,'btssss',stop=5)
    box(a+3,b-3,74,82,c+3,d-3,RED,False);box(a+4,b-4,74,82,c+4,d-4,AIR,False)
    for i in range(a+4,b-3):
        for k in(c+3,d-3):
            for y in range(79,82):
                if (i-a)%4:p1(i,y,k,'yellow_stained_glass')
    dougong(a+3,b-3,c+3,d-3,82)
    roof(a+1,b-1,c+1,d-1,83,'btssf',gable=3,ax='i')
    for i in range(a+3,b-2):
        if i%5:
            for y in range(67,71):p1(i,y,d-3,'bookshelf')
    for i in(26,31,32,37):p1(i,72,123,'lantern[hanging=true]')
rear()
# ================================================================ 花木与灯
def free(i,k,r=0):
    return all(g(i+a,y,k+b) in('','air','short_grass') for a in range(-r,r+1) for b in range(-r,r+1) for y in range(65,69))
def tree(i,k,h,kind,m=True,r=3.2):
    log,lf={'cherry':('cherry_log','cherry_leaves'),'pine':('spruce_log','spruce_leaves'),'gold':('birch_log','flowering_azalea_leaves')}[kind]
    P=[]
    y=65
    for q in range(h):P.append((i,y+q,k,log+'[axis=y]'))
    S=set()
    if kind=='pine':
        for q in range(2,h+3):
            rr=max(.6,(h+3-q)*.42+(.9 if q%2==0 else 0))
            for a in range(-4,5):
                for b in range(-4,5):
                    if math.hypot(a,b)<=min(rr,3.3):S.add((i+a,y+q,k+b))
    else:
        for cx_,cy,cz,cr in((0,h,0,r),(2,h-1,1,r*.72),(-2,h-1,-1,r*.72),(1,h,-2,r*.66),(-1,h-1,2,r*.66)):
            for a in range(-6,7):
                for b in range(-6,7):
                    for c in range(-3,4):
                        if (a/cr)**2+(b/cr)**2+(c/(cr*.62))**2<=1-R.random()*.16:S.add((i+cx_+a,y+cy+c,k+cz+b))
    for c in sorted(S):
        if g(*c) in('','air','short_grass'):p(*c,lf+'[persistent=true,distance=1]',m)
    for a in P:p(*a,m)
def bed(i0,i1,k0,k1,m=True):
    """花池：白石边 + 草"""
    for i in range(i0,i1+1):
        for k in range(k0,k1+1):
            if g(i,65,k) not in('','air'):continue
            e=i in(i0,i1) or k in(k0,k1)
            p(i,64,k,'grass_block',m)
            if e:p(i,65,k,sl(WH),m)
            else:
                u=R.random()
                if u<.75:p(i,65,k,pick('short_grass','short_grass','azure_bluet','cornflower','blue_orchid','oxeye_daisy','dandelion','pink_petals[flower_amount=4,facing=north]','allium','white_tulip'),m)
bed(18,23,33,38);bed(18,23,53,59);bed(7,15,12,17);bed(5,11,60,66);bed(6,14,108,113);bed(17,20,115,120)
tree(20,35,5,'cherry');tree(20,56,5,'cherry');tree(7,62,6,'pine');tree(9,111,6,'cherry');tree(18,117,6,'pine');tree(9,31-16,5,'cherry')
def lamp(i,k,m=True):
    for y,b in((65,'chiseled_quartz_block'),(66,'quartz_pillar[axis=y]'),(67,'quartz_pillar[axis=y]'),(68,'ochre_froglight[axis=y]'),(69,sl(BL)),):p(i,y,k,b,m)
    for a,b,f in((1,0,'west'),(-1,0,'east'),(0,1,'south'),(0,-1,'north')):p(i+a,68,k+b,f'pale_oak_trapdoor[facing={ {"west":"east","east":"west","south":"north","north":"south"}[f]},half=bottom,open=true]',m)
for k in(18,33,37,54,59):lamp(24,k)
# 鼎
def ding(i,k,m):
    for a in(-1,1):
        for b in(-1,1):p(i+a,65,k+b,'cut_copper' if 0 else 'waxed_oxidized_cut_copper',m)
    for a in(-1,0,1):
        for b in(-1,0,1):p(i+a,66,k+b,'waxed_oxidized_copper',m);p(i+a,67,k+b,'waxed_oxidized_cut_copper_slab[type=bottom]' if a or b else 'campfire[lit=true,signal_fire=false]',m)
ding(23,63,True)
# 墙外一圈绿带：起伏草坡、灌木、野花，一直接到路边
def gatefront(i,k):
    if k<=8 and (13<=i<=50):
        return 28<=i<=35 or 20<=min(i,63-i)<=23
    return (i<=1 or i>=62) and 29<=k<=34
for i in range(-1,NI+1):
    for k in range(-1,NK+1):
        a=min(i,63-i,k,134-k)
        out=a<=1 or (k<=5) or k>=133
        if not out or g(i,65,k) not in('',):continue
        if gatefront(i,k):
            p1(i,64,k,WH if a>0 else pick('polished_andesite','gravel','dirt_path') if a<0 else pick('polished_andesite','stone_bricks'));continue
        n=noise(i,k)
        u=R.random()
        if a>=0 and n>.32 and a==1:
            p1(i,65,k,pick('flowering_azalea_leaves[persistent=true,distance=1]','azalea_leaves[persistent=true,distance=1]','oak_leaves[persistent=true,distance=1]','mossy_cobblestone'));
            if n>.55:p1(i,66,k,'azalea_leaves[persistent=true,distance=1]')
        elif u<(.5 if a>=0 else .28):
            p1(i,65,k,pick('short_grass','short_grass','short_grass','fern','dandelion','azure_bluet','oxeye_daisy','cornflower','pink_petals[flower_amount=3,facing=west]','poppy'))
        if a==1 and u>.9:p1(i,64,k,'moss_block')
for i in(16,26):
    lamp(i,1)
tree(3,1+0,5,'cherry',True,2.2);tree(11,2,4,'cherry',True,2.0)
# 走得通检查：从广场出发，一次最多上一格
def hts(b):
    n=b.split('[')[0]
    if n in('','air','lantern','iron_chain','campfire','end_rod','lightning_rod') or 'carpet' in n or 'petal' in n or 'potted' in n or n in('short_grass','fern','dandelion','poppy','azure_bluet','cornflower','blue_orchid','oxeye_daisy','allium','white_tulip'):return 0
    if 'slab' in n and 'bottom' in b:return .5
    if 'fence' in n or 'pane' in n:return 1.5
    if n=='water':return 0
    return 1
from collections import deque
def free2(i,y,k):return hts(g(i,y,k))==0 and hts(g(i,y+1,k))==0
def stand(i,k,y):
    b=hts(g(i,y-1,k))
    return b==1 or (b==.5)
S0=(31,65,45);seen={S0};Q=deque([S0])
while Q:
    i,y,k=Q.popleft()
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):
        for dy in(1,0,-1,-2,-3):
            n=(i+a,y+dy,k+b)
            if n in seen or not(-1<=n[0]<=64 and -1<=n[2]<=135):continue
            if not free2(*n) or not stand(n[0],n[2],n[1]):continue
            if dy>0 and hts(g(i,y+2,k)):continue
            if dy<0 and any(hts(g(n[0],q,n[2])) for q in range(n[1],y+2)):continue
            seen.add(n);Q.append(n)
for nm,t in dict(南门外=(31,65,0),南侧门=(21,65,1),西门外=(0,65,31),东门外=(63,65,31),圣光殿=(31,74,80),北坛下=(31,65,115),后殿=(31,67,122),西配殿=(11,67,45),东配殿=(52,67,45),城楼=(26,76,8),西宝塔=(10,67,121)).items():
    print(nm,'通' if t in seen else '不通 '+g(*t)+'/'+g(t[0],t[1]+1,t[2]))
bad=[c for c in C if not(-1<=c[0]<=64 and -1<=c[2]<=135)]
top=max(y for _,y,_ in C)
cells=[(X(i),y,Z(k),b) for (i,y,k),b in C.items()]
json.dump(cells,open('/tmp/w/gen/cells.json','w'))
print(len(cells),'格 最高',top)
