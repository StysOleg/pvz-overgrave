import zlib,struct,glob
R=__import__("os").environ["PVZ_DIR"]+"/compiled/reanim/"
def load(n):
    b=zlib.decompress(open(f'{R}{n}.reanim.compiled','rb').read()[8:]); p=8
    def i():
        nonlocal p; v=struct.unpack_from('<i',b,p)[0]; p+=4; return v
    def s():
        nonlocal p; k=i(); v=b[p:p+k].decode('latin1'); p+=k; return v
    nt=i(); fps=struct.unpack_from('<f',b,p)[0]; p+=8; assert i()==12,n
    cnt=[]
    for _ in range(nt): p+=8; cnt.append(i())
    T=[]
    for c in cnt:
        nm=s(); assert i()==44; raw=[]
        for _ in range(c): raw.append(struct.unpack_from('<8f',b,p)); p+=44
        cur=[0,0,0,0,1,1,0,1]; img=''; fr=[]
        for r in raw:
            cur=[o if v==-10000 else v for o,v in zip(cur,r)]; a=s(); s(); s(); img=a or img; fr.append((list(cur),img))
        T.append((nm,fr))
    return fps,T
if __name__=='__main__':
    for n in('Zombie_paper','Zombie_jackbox','Zombie_digger','Garlic','Tallnut','Pumpkin','Marigold','SplitPea'):
        f,T=load(n); print('==',n,f,len(T[0][1]))
        for nm,fr in T:
            im=sorted({x[1].replace('IMAGE_REANIM_','') for x in fr if x[1]}); vis=[k for k,x in enumerate(fr) if x[0][6]>=0]
            print('  ',nm,im,(vis[0],vis[-1]) if vis else None)
