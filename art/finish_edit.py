"""The rest of Overgrave's look: Zomboss, every remaining plant, almanac, shop and menus.
Edits the original pictures in all/ (extracted from main.pak); results go to fin/."""
import os,glob,fnmatch,re,io,math
import numpy as np, cairosvg
from PIL import Image,ImageFilter
from edit_lib import hsv,lum,C
import shutil; shutil.rmtree('fin',ignore_errors=True); os.makedirs('fin/images'); os.makedirs('fin/reanim')
done={f.lower() for d in('new','mnew') for f in os.listdir(d)}|{f.lower() for f in os.listdir('wnew')}
INK='#14160f'
def rd(p):
    i=Image.open('all/'+p)
    return np.array(i.convert('RGBA')).astype(float)
def sv(a,p):
    a=a.clip(0,255).astype('uint8'); os.makedirs(os.path.dirname('fin/'+p),exist_ok=True)
    Image.fromarray(a[...,:3]).save('fin/'+p,quality=94,subsampling=0) if p.endswith('jpg') else Image.fromarray(a,'RGBA').save('fin/'+p)
def tint(a,m,c,amt=1.,mid=None,k=.55):
    L=lum(a); m=np.asarray(m,float)*(a[...,3]>0)
    if mid is None: q=(m>.5)&(L>30); mid=np.median(L[q]) if q.any() else 128
    f=(L/max(mid,1))[...,None]; t=C(c)*np.minimum(f,1)+(255-C(c))*np.clip(f-1,0,1)*k
    a[...,:3]=a[...,:3]*(1-m[...,None]*amt)+t.clip(0,255)*m[...,None]*amt; return a
def noise(s,cell,seed): H,W=s; return np.array(Image.fromarray(np.random.RandomState(seed).randint(0,255,(H//cell+2,W//cell+2)).astype('uint8')).resize((W,H),Image.BICUBIC))/255.
def soft(x,lo,hi): return ((x-lo)/(hi-lo)).clip(0,1)
def moss(a,m,cell,amt,seed=7,lo=.6,hi=.8,c='#5d8a34'): s=m.shape; return tint(a,m*soft(noise(s,cell,seed),lo,hi)*soft(noise(s,max(2,cell//4),seed+1),.2,.5),c,amt,mid=np.median(lum(a)[m>.5]) if (m>.5).any() else 120)
def over(a,body):
    h,w=a.shape[:2]; o=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*4}" height="{h*4}" viewBox="0 0 {w} {h}">{body}</svg>'.encode()))).convert('RGBa').resize((w,h),Image.LANCZOS).convert('RGBA')
    i=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA'); i.alpha_composite(o); r=np.array(i).astype(float); r[...,3]=np.minimum(r[...,3],np.maximum(a[...,3],0)); return r
def stitch(x1,y1,x2,y2,n,w=4,l=12):
    dx,dy=x2-x1,y2-y1; q=math.hypot(dx,dy); nx,ny=-dy/q*l,dx/q*l; r=f'M{x1} {y1}L{x2} {y2}'
    for j in range(n): t=(j+.5)/n; x,y=x1+dx*t,y1+dy*t; r+=f'M{x-nx:.1f} {y-ny:.1f}L{x+nx:.1f} {y+ny:.1f}'
    return f'<path d="{r}" fill="none" stroke="{INK}" stroke-width="{w}" stroke-linecap="round"/>'
def each(d,*pats):
    for f in sorted(os.listdir('all/'+d)):
        if any(fnmatch.fnmatchcase(f,p) for p in pats) and f.lower() not in done and f.endswith(('png','jpg')): yield d+'/'+f,f[:-4]
# ---------------- Zomboss: a giant built of bone
for p,n in each('reanim','Zombie_boss*'):
    if re.search('fireball|iceball|icefire|flag|antenna|RVwheel|mouthglow_(red|blue)|eyeglow_(red|blue|black)|_$',n): continue
    a=rd(p); h,S,v=hsv(a); H,W=v.shape; t=n[12:]
    if 'driver' in n:
        g=(h>65)&(h<150)&(S>.1); w=(S<.14)&(v>.35); a=tint(a,g,'#8f9a7c',.5,115)
        if re.search('body|arm',n): a=tint(a,w,'#4b3a68',.9,165)
        sv(a,p); continue
    green=(h>62)&(h<150)&(S>.1)&(v>.1); blue=(h>200)&(h<250)&(S>.12)&(v>.1)&(v<.75); br=((h<25)|(h>335))&(S>.12)&(S<.5)&(v>.1)
    if t.startswith('rv'):
        w=(S<.2)&(v>.3); a=tint(a,w,'#3a3050',.95,225,.3); a=tint(a,(h>15)&(h<40)&(S>.35),'#cdbf92',.9,120); sv(a,p); continue
    if t in('eyeglow','mouthglow'): sv(tint(a,np.ones_like(v),'#a8f03a',1,215),p); continue
    big=green if re.search('head|jaw|arm|hand|finger|thumb',t) else green*0
    a=tint(a,big,'#cdbf96',.95,104); a=moss(a,big*1.,max(6,W//9),.8)
    if re.search('leg|lowerbody|foot',t): a=tint(a,blue,'#4a3670',.95,62); a=moss(a,blue*1.,max(6,W//8),.55,9,.68,.85)
    if t=='upperbody': a=tint(a,br&(lum(a)>14),'#4f5f38',.9,66)
    if re.match('head(_|$)',t): a=over(a,stitch(W*.3,H*.27,W*.47,H*.17,5,W/95,W/32)+stitch(W*.66,H*.86,W*.82,H*.74,4,W/95,W/36))
    if t.startswith('outerarm_hand') or t=='outerarm_lower': a=over(a,stitch(W*.2,H*.62,W*.42,H*.76,5,W/90,W/30))
    sv(a,p)
# ---------------- plants: dusk colours, faces untouched
PL='Blover* Cabbagepult* Cactus* Caltrop* Cattail* CherryBomb* Chomper* CobCannon* Coffeebean* Cornpult* DoomShroom* FumeShroom* GatlingPea* GloomShroom* GoldMagnet* Gravebuster* HypnoShroom* IceShroom* Imitater* Jalapeno* LilyPad* Magnetshroom* Melonpult* PeaShooter* Plantern* Pot_* PotatoMine* PuffShroom* ScaredyShroom* SeaShroom* SnowPea* SpikeRock* Spikerock* Squash* Starfruit* SunFlower* SunShroom* Tanglekelp* ThreePeater* Torchwood_body* Torchwood_mouth* TwinSunflower* Umbrellaleaf* Wallnut* WinterMelon* anim_sprout*'.split()
BANDS=((66,158,'#5f8f2e',.62),(38,68,'#d99a1e',.5),(14,40,'#8c5f3a',.45),(262,335,'#73357f',.55),(180,262,'#6e9fe0',.5),(335,374,'#a3192c',.55))
BROWN={'wallnut','potatomine','caltrop','torchwood','pot'}; MID={}
def band(h,S,lo,hi,e=8): x=np.where((hi>360)&(h<hi-360+e),h+360,h); return np.clip((x-lo)/e,0,1)*np.clip((hi-x)/e,0,1)*soft(S,.22,.4)
def mids(files):
    """brightness of each colour across a whole plant, so blinks and lips match the head they sit on"""
    V=[[] for _ in BANDS]
    for f in files:
        a=rd(f); h,S,v=hsv(a); L=lum(a)
        for i,b in enumerate(BANDS): q=(band(h,S,*b[:2])>.5)&(v>.12)&(a[...,3]>200); V[i].append(L[q])
    return [np.median(np.concatenate(x))*1.1 if sum(map(len,x))>40 else None for x in V]
def dusk(a,k=1.,key='misc'):
    o=a.copy(); h,S,v=hsv(o); mid=MID.get(key)
    for i,(lo,hi,col,amt) in enumerate(BANDS):
        m=band(h,S,lo,hi)*(v>.12); q=m>.5
        if not q.any(): continue
        if key in BROWN and i==1: col,amt='#8a6a42',.7
        t=mid[i] if mid else np.median(lum(o)[q])*1.1
        if t: a=tint(a,m,col,amt*k,t)
    return a
SKIP=re.compile(r'electric|shock|spark|smoke|exhaust|whitewater|foam|glow|water|shadow|light[12]$|fire|eyes?\d*$|lefteye|righteye|(left|right)mouth\d$|Jalapeno_mouth|SeaShroom_mouth|head_mouth')
G={}
for f in os.listdir('all/reanim'):
    if f.endswith('.png') and not SKIP.search(f[:-4]): G.setdefault(f[:-4].split('_')[0].lower(),[]).append('reanim/'+f)
for p,n in each('reanim',*PL):
    if SKIP.search(n): continue
    k=n.split('_')[0].lower()
    if k in('gatlingpea','threepeater','snowpea') and k!='snowpea': k='peashooter'
    if k=='twinsunflower': k='sunflower'
    if k not in MID: MID[k]=mids(G[k])
    a=dusk(rd(p),1.,k); H,W=a.shape[:2]; op=(a[...,3]>200)*1.
    if n in('Wallnut_body','Wallnut_cracked1','Wallnut_cracked2'): a=moss(a,op*(lum(a)>40)*(hsv(rd(p))[1]>.35),16,.85,3,.58,.75)
    if n=='PotatoMine_body': a=moss(a,op*(lum(a)>40),12,.7,5)
    if n in('CherryBomb_left1','CherryBomb_right1'): a=over(a,stitch(W*.3,H*.24,W*.52,H*.16,3,1.5,3.4))
    if n in('Squash_body','Melonpult_melon','WinterMelon_melon'): a=over(a,stitch(W*.62,H*.3,W*.78,H*.44,3,1.6,3.6))
    if n=='LilyPad_body' or n.startswith('Pot_top') or n=='Pot_bottom': a=moss(a,op*(lum(a)>40),10,.6,8)
    sv(a,p)
# ---------------- almanac, shop, awards, dialogs
def old(a,c='#8b8a72',amt=.8):
    h,S,v=hsv(a); pap=(h>14)&(h<52)&(S>.14)&(v>.06); return tint(a,pap*1.,c,amt,205,.35)
def stone(a,seed=2,c='#5b5f78'):
    h,S,v=hsv(a); m=(h>8)&(h<25)&(S>.58)&(v<.72)&(a[...,3]>0); m=np.array(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.7)))/255.; return tint(a,m,c,1,62)
def edge(a,amt=.9,seed=4):
    h,S,v=hsv(a); H,W=v.shape; al=a[...,3]>100; Y,X=np.mgrid[0:H,0:W]; d=np.minimum(np.minimum(X,W-1-X),np.minimum(Y,H-1-Y)); r=3+20*noise(v.shape,20,seed)**2
    return tint(a,al*soft(r-d,-1,5)*soft(noise(v.shape,3,seed+1),.25,.6),'#5d7d3a',amt,90)
for p,n in each('images','Almanac_*','Challenge_Background*','SeedChooser_Button*','Store_*Button*','Store_PriceTag*'):
    a=rd(p); h,S,v=hsv(a)
    if 'Ground' in n:
        g=(h>72)&(h<165)&(S>.38)
        if n.endswith(('Day','Ice')): a=tint(a,g*1.,'#6f8a35',.9,150); a[...,:3]*=C('#e2c3b4')/255*.95
        elif n.endswith('GroundPool'): a=tint(a,g*1.,'#6f8a35',.9,150); a=tint(a,((h>175)&(h<235)&(S>.1))*1.,'#3d8a78',.7,175)
        elif n.endswith('NightPool'): a=tint(a,(h>150)*1.,'#245a6a',.6,80)
        elif n.endswith('Night'): a=tint(a,np.ones_like(v),'#35604a',.6,62)
        elif n.endswith('Roof'): a=tint(a,np.ones_like(v),'#8d4a3c',.75,115); a=moss(a,np.ones_like(v),22,.6)
        sv(a,p); continue
    if n.startswith('Store_'):
        y=(h>30)&(h<62)&(S>.35); r=((h<12)|(h>345))&(S>.45); a=tint(a,y*1.,'#a9b07a',.85,190); a=tint(a,r*1.,'#5a3486',.95,62); sv(a,p); continue
    a=a if 'Close' in n else stone(a); a=old(a)
    if re.search('Back$|Background',n): a=edge(a)
    sv(a,p)
for p,n in each('images','Store_Background*','Store_Car*','Store_HatchbackOpen*','Store_Sign*','ConveyorBelt*','dialog_*','options_menuback.jpg','options_backtogame*','Challenge_Window*','coinbank*','fog.jpg','ZombieNote?.png','ZombieNote.jpg','ZombieNoteSmall.png','ZombieNoteHelp.png','pool_shading*','LoadBar_dirt*','LoadBar_grass*','Night_grave*','Shovel*','ice.png','ice_cap.png','packet_plants*','SeedPacketSilhouette*'):
    a=rd(p); h,S,v=hsv(a); H,W=v.shape; Y,X=np.mgrid[0:H,0:W]
    if n.endswith('_'): continue
    if n=='Store_Background':
        g=soft(Y,0,H*.8)[...,None]; sky=(((h>130)&(h<235)&(v>.55))|((S<.12)&(v>.85)))&(X>W*.36); d=C('#5b3768')*(1-g)+C('#e2814e')*g; m=np.array(Image.fromarray((sky*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)))[...,None]/255.; a[...,:3]=a[...,:3]*[.85,.72,.66]*(1-m)+d*(.7+.3*lum(a)[...,None]/220).clip(0,1.1)*m
    elif n=='Store_BackgroundNight': a[...,:3]*=[.9,1,.8]
    elif n.startswith('Store_Car') or 'Hatchback' in n: a=tint(a,((h>130)&(h<175)&(S>.2))*1.,'#54406f',.92,120); a=tint(a,((h>175)&(h<230)&(S>.2)&(v>.3)&('night' not in n))*1.,'#a5607a',.6,150)
    elif n=='Store_Sign': a=tint(a,((h<45)&(S>.3)&(v<.7))*1.,'#5b5f78',.9,80); a=tint(a,((h>38)&(h<70)&(v>.7))*1.,'#a6e03a',.7,200)
    elif n.startswith('Conveyor'): a=tint(a,(S<.35)*1.,'#5a5570',.6,np.median(lum(a)[a[...,3]>0])+8)
    elif n.startswith(('dialog','options')): a=moss(a,((a[...,3]>200)&(lum(a)>60))*1.,14,.8,6,.64,.82)
    elif n.startswith('Challenge_Window'): a=tint(a,((S<.12)&(v>.3))*1.,'#8f93ad',.75,180)
    elif n.startswith('coinbank'): a=stone(a)
    elif n=='fog': a=tint(a,np.ones_like(v),'#8fb0a0',.6,200)
    elif n.startswith('ZombieNote'): a=old(a,'#a7a88a',.7); a=tint(a,((S<.15)&(v>.75))*1.,'#c9c8ac',.6,235)
    elif n.startswith('LoadBar'): a=dusk(a)
    elif n=='packet_plants': a=dusk(a)
    elif n.startswith('ice'): a=tint(a,np.ones_like(v),'#a9c6e6',.45,225)
    else: a=dusk(a,.8)
    sv(a,p)
print(sum(len(f) for _,_,f in os.walk('fin')))
