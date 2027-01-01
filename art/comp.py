from PIL import Image
import math,os,glob
from reanim import load
LOW={os.path.basename(f)[:-4].upper():f for f in glob.glob('ref/*.png')}
def part(n,new):
    f=LOW.get(n)
    if not f: return None
    g='new/'+os.path.basename(f)
    return Image.open(g if new and os.path.exists(g) else f).convert('RGBA')
def frame(rn,k,new,hide=(),swap={},size=(150,190),off=(15,25),S=3,base=None,k2=None):
    _,T=load(rn); im=base or Image.new('RGBA',(size[0]*S,size[1]*S),(0,0,0,0))
    for nm,fr in T:
        (x,y,kx,ky,sx,sy,f,a),img=fr[k]
        if f<0 or not img or nm in hide or nm.startswith('_'): 
            if not(k2 is not None and fr[k2][0][6]>=0 and fr[k2][1] and nm not in hide): continue
            (x,y,kx,ky,sx,sy,f,a),img=fr[k2]
        n=img.replace('IMAGE_REANIM_',''); n=swap.get(n,n)
        if n is None: continue
        p=part(n,new)
        if p is None: continue
        kx,ky=math.radians(kx),math.radians(ky)
        A,B,C,Dd=math.cos(kx)*sx*S,math.sin(kx)*sx*S,-math.sin(ky)*sy*S,math.cos(ky)*sy*S
        tx,ty=(x+off[0])*S,(y+off[1])*S; det=A*Dd-B*C
        if abs(det)<1e-6: continue
        ia,ib,ic,id_=Dd/det,-C/det,-B/det,A/det
        q=p.transform(im.size,Image.AFFINE,(ia,ib,-(ia*tx+ib*ty),ic,id_,-(ic*tx+id_*ty)),Image.BICUBIC)
        im.alpha_composite(q)
    return im
if __name__=='__main__':
    _,T=load('Zombie')
    for nm,fr in T:
        v=[i for i,x in enumerate(fr) if x[0][6]>=0]; print(nm,sorted({x[1][13:] for x in fr if x[1]})[:3],(v[0],v[-1]) if v else None,end='; ')
