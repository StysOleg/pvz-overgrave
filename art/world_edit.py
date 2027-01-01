"""Overgrave world: backgrounds and interface, edited from the original pictures."""
import os,glob
import numpy as np
from PIL import Image,ImageFilter
from edit_lib import hsv,lum,C
os.makedirs('wnew',exist_ok=True)
for f in glob.glob('wnew/*'): os.remove(f)
def rd(n): return np.array(Image.open('iref/'+n).convert('RGBA')).astype(float)
def sv(a,n):
    a=a.clip(0,255).astype('uint8')
    Image.fromarray(a[...,:3]).save('wnew/'+n,quality=94,subsampling=0) if n.endswith('jpg') else Image.fromarray(a,'RGBA').save('wnew/'+n)
def bl(m,r): return np.array(Image.fromarray((np.asarray(m,float)*255).clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)))/255.
def mx(m): return np.array(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)))>0
def pool(m):
    from scipy import ndimage as nd
    m=nd.binary_opening(m,np.ones((3,3))); l,_=nd.label(m); m=nd.binary_fill_holes(l==l[360,600]); return bl(nd.binary_dilation(m,np.ones((3,3)),iterations=2),.7)
def tint(a,m,c,amt,mid,pw=1.0):
    f=(lum(a)/mid)[...,None]**pw; t=C(c)*np.minimum(f,1)+(255-C(c))*np.clip(f-1,0,1)*.5; m=np.asarray(m,float)[...,None]*amt; a[...,:3]=a[...,:3]*(1-m)+t*m; return a
def noise(s,cell,seed): 
    H,W=s; return np.array(Image.fromarray(np.random.RandomState(seed).randint(0,255,(H//cell+2,W//cell+2)).astype('uint8')).resize((W,H),Image.BICUBIC))/255.
def soft(x,lo,hi): return ((x-lo)/(hi-lo)).clip(0,1)
def grassmask(a): h,S,v=hsv(a); return bl((h>72)&(h<165)&(S>.38),1.1)
def grass(a,g,c,mid): 
    a=tint(a,g,c,.9,mid); n=noise(a.shape[:2],9,11); return tint(a,g*soft(n,.7,.98)*.4,'#465f2c',.8,mid)
def grade(a,k,sat,gam=1.0): 
    L=lum(a)[...,None]; x=(a[...,:3]*sat+L*(1-sat)).clip(0,255)/255; a[...,:3]=(x**gam)*255*C(k)/255; return a
# ---- day, yard and roof: a heavy sunset
def day(n,sky=None,grassy=True):
    a=rd(n); o=a.copy(); h,S,v=hsv(a); H,W=v.shape; Y,X=np.mgrid[0:H,0:W]; hole=np.zeros((H,W))
    if n=='background3.jpg': hole=pool((lum(a)>249)&(X>250)&(X<976)&(Y>274)&(Y<442))
    g=grassmask(a)*(1 if n!='background3.jpg' else soft(1010-X,0,20)); blue=bl((h>180)&(h<250)&(S>.18)&(v>.45)&(Y<(np.where(X<206,330,230) if 'ground5' in n else 50 if n=='background3.jpg' else 84))&((n!='background3.jpg')|(X>1068)),1.4)
    if grassy: a=grass(a,g,'#6f8a35',150 if n!='background3.jpg' else 150)
    a=grade(a,'#e2c3b4',.72,1.12)
    grad=soft(Y,0,110 if 'ground5' not in n else 230)[...,None]; dusk=C('#6b3f6e')*(1-grad)+C('#e8814a')*grad; a[...,:3]=a[...,:3]*(1-blue[...,None])+(dusk*(.62+.38*lum(o)[...,None]/200)).clip(0,255)*blue[...,None]
    if 'background' in n:
        vg=np.hypot((X-W*.44)/(W*.62),(Y-H*.5)/(H*.72)); a[...,:3]*=(1-.42*soft(vg,.72,1.25))[...,None]
    a[...,:3]=a[...,:3]*(1-hole[...,None])+C('#86c4b8')*hole[...,None]; return a
for n in('background1.jpg','background3.jpg','sod1row.jpg','sod3row.jpg'): sv(day(n),n)
a=day('background1unsodded.jpg'); sv(a,'background1unsodded.jpg')
a=day('background5.jpg'); h,S,v=hsv(rd('background5.jpg')); H,W=v.shape; Y,X=np.mgrid[0:H,0:W]; tile=bl(((h<32)|(h>345))&(S>.45)&(Y>60)&(X>195),1.2)
a=tint(a,tile,'#8d4a3c',.72,120); a=tint(a,tile*soft(noise(v.shape,26,4),.6,.85),'#5c6b35',.6,110); sv(a,'background5.jpg')
# ---- night and fog: green moonlight, warm windows
for n in('background2.jpg','background4.jpg','background6boss.jpg'):
    a=rd(n); o=a.copy(); h,S,v=hsv(a); H,W=v.shape; Y,X=np.mgrid[0:H,0:W]; g=grassmask(a)*(1 if n!='background4.jpg' else soft(1010-X,0,20)); warm=bl(((h>20)&(h<70)&(v>.5)&(X<200)),1.5); hole=np.zeros((H,W))
    if n=='background4.jpg': hole=pool((abs(o[...,0]-115)<9)&(abs(o[...,2]-240)<12)&(X>250)&(X<976)&(Y>274)&(Y<442))
    a=grade(a,'#a9d6c6',.55,.98); a=tint(a,g,'#35604a',.75,70)
    if 'boss' in n: a=tint(a,bl((X>230)&(Y>95)&(h>250)&(h<345),1.3),'#6a3f5e',.6,70); a=tint(a,bl((X>230)&(Y>95)&(h>255)&(h<345),1)*soft(noise(v.shape,26,4),.62,.85)*(Y<545-.00045*(X-700)**2+30*0),'#3f6b45',.5,75)
    a[...,:3]=a[...,:3]*(1-warm[...,None])+(o[...,:3]*[1.08,.98,.72]).clip(0,255)*warm[...,None]; a[...,:3]+=bl(warm,26)[...,None]*C('#ffb040')*.22
    a[...,:3]=a[...,:3]*(1-hole[...,None])+C('#28566c')*hole[...,None]; sv(a,n)
for n,c,mid in(('pool.jpg','#3d8a78',150),('pool_base.jpg','#3c7f74',150),('pool_shading.jpg',None,0),('pool_night.jpg','#245a55',90),('pool_base_night.jpg','#21504f',90)):
    a=rd(n); sv(tint(a,np.ones(a.shape[:2]),c,.72,np.median(lum(a))) if c else a,n)
# ---- interface: mossy stone instead of wood
def stone(a,amt=1.0,seed=2,moss=.55,c='#5b5f78',keep=None):
    h,S,v=hsv(a); m=((h<42)|(h>345))&(S>.45)&(a[...,3]>0); 
    if keep is not None: m&=~keep
    mm=bl(m,.6)*(a[...,3]>0); b=a.copy(); a=tint(a,mm,c,amt,62,.85); H,W=v.shape; Y,X=np.mgrid[0:H,0:W]; d=np.minimum(np.minimum(X,W-1-X),np.minimum(Y,H-1-Y)); reach=3+16*noise(v.shape,22,seed)**2*1.6
    fine=noise(v.shape,3,seed+1); k=soft(reach-d,-1,5)*soft(fine,.25,.6); return tint(a,mm*k*moss*1.6,'#5d7d3a',.9,58,.85)
for n in('SeedBank.png','SunBank.png'):
    a=rd(n); Y,X=np.mgrid[0:a.shape[0],0:a.shape[1]]; sv(stone(a,keep=np.hypot(X-39,Y-33)<21),n)
for n in('ShovelBank.png','SeedChooser_Background.png','SeedChooser_Button.png'): sv(stone(rd(n)),n)
a=rd('SeedChooser_Button_Glow.png'); sv(tint(a,np.ones(a.shape[:2]),'#a8ff6a',.9,170),'SeedChooser_Button_Glow.png')
a=rd('FlagMeter.png'); h,S,v=hsv(a); sv(tint(a,(h>60)&(h<110)&(S>.4),'#b04ad8',1,150),'FlagMeter.png')
for n in('button_left','button_middle','button_right','button_down_left','button_down_middle','button_down_right'):
    a=rd(n+'.png'); h,S,v=hsv(a); sv(grade(a,'#c9d6bd',.45),n+'.png')
for n in('seeds.png','SeedPacket_Larger.png'):
    a=rd(n); h,S,v=hsv(a); sv(tint(a,bl((S>.12)&(a[...,3]>0),.5)*(a[...,3]>0),'#a7ad7c',.62,150),n)
a=rd('Tombstones.jpg'); a=grade(a,'#c2d2b8',.6); m=np.array(Image.open('iref/Tombstones_.png').convert('L'))>60; sv(tint(a,m*soft(noise(m.shape,12,8),.55,.8)*.7,'#5f8a3a',.9,110),'Tombstones.jpg')
a=rd('AwardScreen_Back.jpg'); sv(grade(a,'#a9bfae',.5,1.05),'AwardScreen_Back.jpg')
print(len(os.listdir('wnew')))
W=1500; o=Image.new('RGB',(W,1330),(120,120,120)); x=y=0
for n in('background1','background1unsodded','background2','background3','background4','background5','background6boss'):
    i=Image.open(f'wnew/{n}.jpg').resize((490,210)); 
    if x+490>W:x=0;y+=214
    o.paste(i,(x,y)); x+=497
o.paste(Image.open('wnew/AwardScreen_Back.jpg').resize((280,210)),(x,y)); x=0;y+=216;h=0
for n in('SeedBank.png','ShovelBank.png','FlagMeter.png','SunBank.png','seeds.png','SeedChooser_Button.png','button_left.png','button_middle.png','SeedPacket_Larger.png','pool.jpg','pool_night.jpg','SeedChooser_Background.png','Tombstones.jpg'):
    i=Image.open('wnew/'+n).convert('RGBA')
    if i.width>465: i=i.resize((465,i.height*465//i.width))
    if x+i.width>W:x=0;y+=h+4;h=0
    o.paste(i,(x,y),i); x+=i.width+8;h=max(h,i.height)
o.save('ui2.png')
