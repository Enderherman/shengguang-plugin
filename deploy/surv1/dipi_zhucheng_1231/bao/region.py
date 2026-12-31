"""只用标准库读 26.x region，返回 {(x,y,z):状态字符串}，只取给定范围"""
import zlib,gzip,struct
def nbt(b):
    p=0;U=struct.unpack_from
    def s():
        nonlocal p
        n=U('>H',b,p)[0];p+=2;v=b[p:p+n].decode('utf8','replace');p+=n;return v
    def pl(t):
        nonlocal p
        if t in(1,2,3,4,5,6):
            f,n=[('>b',1),('>h',2),('>i',4),('>q',8),('>f',4),('>d',8)][t-1];v=U(f,b,p)[0];p+=n;return v
        if t in(7,11,12):
            n=U('>i',b,p)[0];p+=4;c,z={7:('b',1),11:('i',4),12:('Q',8)}[t];v=U('>%d%s'%(n,c),b,p);p+=n*z;return v
        if t==8:return s()
        if t==9:
            k=b[p];n=U('>i',b,p+1)[0];p+=5;return [pl(k) for _ in range(n)]
        if t==10:
            o={}
            while 1:
                k=b[p];p+=1
                if k==0:return o
                nm=s();o[nm]=pl(k)
    t=b[p];p+=1;s();return pl(t)
def st(p):
    if isinstance(p,dict) and '' in p:p=p['']
    if isinstance(p,str):return p.replace('minecraft:','')
    n=(p.get('Name') or p.get('id')).replace('minecraft:','');pr=p.get('Properties') or p.get('properties')
    return n+('['+','.join('%s=%s'%q for q in sorted(pr.items()))+']' if pr else '')
def read(folder,x0,x1,y0,y1,z0,z1):
    import os
    out={}
    for rx in range(x0>>9,(x1>>9)+1):
        for rz in range(z0>>9,(z1>>9)+1):
            d=open(os.path.join(folder,'r.%d.%d.mca'%(rx,rz)),'rb').read()
            for cz in range(max(z0>>4,rz*32),min(z1>>4,rz*32+31)+1):
                for cx in range(max(x0>>4,rx*32),min(x1>>4,rx*32+31)+1):
                    i=((cx&31)+(cz&31)*32)*4;o=int.from_bytes(d[i:i+3],'big')*4096
                    if not o:raise SystemExit('缺区块 %d %d'%(cx,cz))
                    n=int.from_bytes(d[o:o+4],'big');c=d[o+4];r=d[o+5:o+4+n]
                    t=nbt(zlib.decompress(r) if c==2 else gzip.decompress(r) if c==1 else r)
                    for q in t['sections']:
                        Y=q['Y']*16
                        if Y>y1 or Y+15<y0 or 'block_states' not in q:continue
                        bs=q['block_states'];pp=[st(a) for a in bs['palette']];L=bs.get('data')
                        bits=max(4,(len(pp)-1).bit_length());per=64//bits;m=(1<<bits)-1
                        for y in range(max(y0,Y),min(y1,Y+15)+1):
                            for z in range(max(z0,cz*16),min(z1,cz*16+15)+1):
                                for x in range(max(x0,cx*16),min(x1,cx*16+15)+1):
                                    k=((y&15)*16+(z&15))*16+(x&15)
                                    out[x,y,z]=pp[0] if len(pp)==1 else pp[(L[k//per]>>(k%per*bits))&m]
    return out
