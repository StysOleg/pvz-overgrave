"""Overgrave night menu: edits of the original SelectorScreen pictures."""
import os,glob,math,struct,zlib
import numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageFont
from edit_lib import hsv,lum,C
os.makedirs('mnew',exist_ok=True)
for f in glob.glob('mnew/*'): os.remove(f)
P='SelectorScreen_'
def rd(n): 
    p=[q for q in glob.glob('mref/*') if os.path.basename(q).lower()==(P+n).lower()][0]; return Image.open(p),os.path.basename(p)
def night(a,k=.62,t='#6f86d6',sat=.55):
    L=lum(a)[...,None]; x=a[...,:3]*sat+L*(1-sat); x=x/255; x=x**1.12*C(t)/255*k*1.55; a[...,:3]=(x*255).clip(0,255); return a
def arr(i): return np.array(i.convert('RGBA')).astype(float)
def save(a,n): 
    if n.endswith('.jpg'): Image.fromarray(a[...,:3].clip(0,255).astype('uint8')).save('mnew/'+n,quality=94,subsampling=0)
    else: Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA').save('mnew/'+n)
def blur(m,r): return np.array(Image.fromarray((m*255).clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)))/255.
def add(a,m,c,s): a[...,:3]+=m[...,None]*C(c)*s; return a
def glow(a,m,c,r=9,s=.9): a[...,:3]=a[...,:3]*(1-m[...,None])+C(c)*m[...,None]; return add(a,blur(m.astype(float),r),c,s)
def text(a,xy,s,size,fill,font='gg.ttf',r=7,st=0):
    H,W=a.shape[:2]; i=Image.new('L',(W,H)); ImageDraw.Draw(i).text(xy,s,font=ImageFont.truetype(font,size),fill=255,anchor='mm'); m=np.array(i)/255.
    j=Image.new('L',(W,H)); ImageDraw.Draw(j).text(xy,s,font=ImageFont.truetype(font,size),fill=255,anchor='mm',stroke_width=2); o=np.array(j)/255.
    a[...,:3]=a[...,:3]*(1-o[...,None]*.85); a=add(a,blur(m,r),fill,1.0); a[...,:3]=a[...,:3]*(1-m[...,None])+C(fill)*m[...,None]; return a
def eyes(a,pts,c='#e6ff5a'):
    H,W=a.shape[:2]; i=Image.new('L',(W*4,H*4)); d=ImageDraw.Draw(i)
    for x,y,s in pts:
        for dx in(-1,1): d.ellipse([(x+dx*5.2*s-3.1*s)*4,(y-3.6*s)*4,(x+dx*5.2*s+3.1*s)*4,(y+3.6*s)*4],fill=255)
    m=np.array(i.resize((W,H),Image.LANCZOS))/255.; a=glow(a,m,c,6,.8)
    i=Image.new('L',(W*4,H*4)); d=ImageDraw.Draw(i)
    for x,y,s in pts:
        for dx in(-1,1): d.ellipse([(x+dx*5.2*s-1.1*s-.6)*4,(y-2.4*s)*4,(x+dx*5.2*s+1.1*s-.6)*4,(y+2.4*s)*4],fill=255)
    m=np.array(i.resize((W,H),Image.LANCZOS))/255.; a[...,:3]*=1-m[...,None]; return a
# ---- sky 800x600 with a moon and stars
Y,X=np.mgrid[0:600,0:800].astype(float); t=(Y/430).clip(0,1)[...,None]
sky=np.dstack([C('#0d1233')[None,None]*(1-t)+C('#4a4f8f')[None,None]*t,np.full((600,800),255.)])
sky=add(sky,np.exp(-((Y-400)/95)**2),'#7f9a5c',.55); rng=np.random.RandomState(7)
for _ in range(150):
    x,y=rng.randint(0,800),rng.randint(0,360); s=rng.choice([.5,.7,1.1]); sky=add(sky,np.exp(-((X-x)**2+(Y-y)**2)/(s*s)),'#e8ecff',rng.uniform(.4,.95))
mx,my,mr=352,236,46; d=np.hypot(X-mx,Y-my); disc=((mr-d)+.5).clip(0,1); cr=np.zeros_like(d)
for x,y,r in((-16,-12,11),(12,8,14),(-8,20,7),(20,-20,6),(-26,8,5)): cr=np.maximum(cr,((r-np.hypot(X-mx-x,Y-my-y))/2).clip(0,1))
moon=C('#f3efcf')*(1-.16*cr[...,None])*(1-.22*((X-mx)/mr).clip(0,1)[...,None]); sky[...,:3]=sky[...,:3]*(1-disc[...,None])+moon*disc[...,None]; sky=add(sky,np.exp(-(d/95)**2)*(1-disc),'#cfd0a8',.6)
save(sky,P+'BG.jpg')
# ---- house and garden
i,n=rd('BG_Center.jpg'); a=arr(i); h,S,v=hsv(a); YY,XX=np.mgrid[0:a.shape[0],0:a.shape[1]]
win=(h>28)&(h<56)&(S>.5)&(v>.8)&(XX>20)&(XX<275)&(YY>45)&(YY<165); win&=blur(win.astype(float),1.2)>.35
a=night(a,.66); a=glow(a,blur(win.astype(float),.6)*win,'#ffcf52',9,1.1)
fog=np.exp(-((YY-128-6*np.sin(XX/46))/20)**2)*.34+np.exp(-((YY-205-9*np.sin(XX/60+1))/24)**2)*.26; a[...,:3]=a[...,:3]*(1-fog[...,None])+C('#a9b7c9')*fog[...,None]; save(a,n)
# ---- tree
i,n=rd('BG_Left.jpg'); a=night(arr(i),.5); a=eyes(a,((36,585,1.25),(96,618,.9),(352,118,1.0),(60,150,.9))); save(a,n)
# ---- tombstone
i,n=rd('BG_Right.jpg'); a=arr(i); h,S,v=hsv(a); YY,XX=np.mgrid[0:a.shape[0],0:a.shape[1]]
flo=(h>28)&(h<62)&(S>.12)&(v>.72)&(XX>470)&(YY>360); stone=(S<.3)&(v>.16)&~flo
ns=np.array(Image.fromarray(np.random.RandomState(3).randint(0,255,(a.shape[0]//14,a.shape[1]//14)).astype('uint8')).resize((a.shape[1],a.shape[0]),Image.BICUBIC))/255.
moss=stone*((ns-.56)*5).clip(0,1)*.6; L=lum(a)[...,None]/115
a=night(a,.72,'#8d97d0'); a[...,:3]=a[...,:3]*(1-moss[...,None])+(C('#56733a')*L*.8).clip(0,255)*moss[...,None]
f=blur(flo.astype(float),.7)*(YY<520); SX,SY=XX+71,YY+41; pet=f*(((SX<632)&(SY<461))|((SX>638)&(SX<716)&(SY<471))|((SX>706)&(SY<482))|(np.hypot(SX-763,SY-484)<23)); a[...,:3]=a[...,:3]*(1-pet[...,None])+(C('#c9262e')*(lum(arr(i))/225)[...,None]).clip(0,255)*pet[...,None]
a=text(a,(503,17),'Overgrave',29,'#9dff6a'); save(a,n)
# ---- buttons
for b in('Adventure','StartAdventure','Survival','Challenges','Vasebreaker'):
    for q in('_button','_Button1','_highlight'):
        try: i,n=rd(b+q+'.png')
        except IndexError: continue
        a=arr(i); h,S,v=hsv(a); H,W=v.shape; L0=lum(a)
        inner=np.array(i.convert('RGBA').getchannel('A').filter(ImageFilter.MinFilter(15)))>200
        let=(L0<34)&inner; body=blur(let.astype(float),2.0)>.55; let&=blur(let.astype(float),3)>.33
        if b=='Adventure': let[79:,95:215]=False
        ns=np.array(Image.fromarray(np.random.RandomState(len(b)).randint(0,255,(H//12,W//12)).astype('uint8')).resize((W,H),Image.BICUBIC))/255.
        ms=((ns-.6)*5).clip(0,1)*.5*(L0>40); a=night(a,.84,'#949ed6'); a[...,:3]=a[...,:3]*(1-ms[...,None])+C('#5f7d3e')*(L0/105)[...,None].clip(0,1.5)*ms[...,None]
        m=blur(let.astype(float),.5)
        if 'highlight' in q: a=glow(a,m,'#f2ffa8',7,.95)
        else: a=glow(a,m*.92,'#86cf5c',4,.28)
        a[...,3]=arr(i)[...,3]; save(a,n)
# ---- small stuff
for k in(1,2,4,5,6,7): i,n=rd(f'Cloud{k}.png'); a=night(arr(i),.55,'#7d8cc9',.3); a[...,3]*=.72; save(a,n)
for k in(1,2,3,4,5): i,n=rd(f'Leaf{k}.png'); save(night(arr(i),.5),n)
i,n=rd('Leaves.png'); save(night(arr(i),.5),n)
for k in(1,2,3): i,n=rd(f'Flower{k}.png'); a=arr(i); g=lum(a)[...,None]/220; a[...,:3]=(C('#c9262e')*g).clip(0,255); save(a,n)
for q in('WoodSign1.png','WoodSign2.png','WoodSign2_press.png','WoodSign3.png'):
    i,n=rd(q); a=arr(i); h,S,v=hsv(a); tx=((h>85)&(h<135)&(S>.6)&(v>.6))|((S<.12)&(v>.85)); o=a.copy(); a=night(a,.8,'#93a0cc'); m=blur(tx.astype(float),.4)*(a[...,3]>0); a[...,:3]=a[...,:3]*(1-m[...,None])+o[...,:3]*m[...,None]
    if q=='WoodSign1.png': a=eyes(a,((139,38,1.9),),'#8dff5a')
    if q=='WoodSign3.png': a=text(a,(40,13),'Sunless',12,'#ffd84a','rb.ttf',3); a=text(a,(42,25),'Team',10,'#ffd84a','rb.ttf',3)
    a[...,3]=o[...,3]; save(a,n)
# ---- sky picture is now full size: scale 8 -> 1 in the menu animation
src=__import__('os').environ['PVZ_DIR']+'/compiled/reanim/SelectorScreen.reanim.compiled'
b=open(src,'rb').read(); raw=bytearray(zlib.decompress(b[8:])); one=struct.pack('<2f',8,8); k=raw.count(one); assert k==2,k
raw=bytearray(bytes(raw).replace(one,struct.pack('<2f',1,1),1)); os.makedirs('mnew_c',exist_ok=True); assert struct.unpack('<I',b[4:8])[0]==len(raw); open('mnew_c/SelectorScreen.reanim.compiled','wb').write(b[:8]+zlib.compress(bytes(raw),9)); print('ok',len(os.listdir('mnew')))
