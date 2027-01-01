"""Overgrave sprites: edits of the ORIGINAL pngs (recolor by mask, keep shading, add details on top)."""
import cairosvg,io,os,glob,math,colorsys
import numpy as np
from PIL import Image,ImageFilter
os.makedirs('new',exist_ok=True)
for f in glob.glob('new/*'): os.remove(f)
ref={os.path.basename(f)[:-4]:Image.open(f).convert('RGBA') for f in glob.glob('ref/*.png')}
INK='#14160f'; k=f'stroke="{INK}" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"'; K=k.replace('1.5','2')
def C(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def arr(n): return np.array(ref[n]).astype(float)
def hsv(a):
    r,g,b=a[...,0]/255,a[...,1]/255,a[...,2]/255; mx=np.maximum(np.maximum(r,g),b); mn=np.minimum(np.minimum(r,g),b); d=mx-mn+1e-9
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60; return h,np.where(mx>0,(mx-mn)/(mx+1e-9),0),mx
def lum(a): return a[...,0]*.3+a[...,1]*.59+a[...,2]*.11
def tint(a,m,c,amt=1.0,mid=None,gain=1.0):
    """recolor pixels of mask m to colour c, keeping the original light and shadow"""
    L=lum(a); m=np.asarray(m,float)*(a[...,3]>0)
    if mid is None: mid=np.median(L[(m>.5)&(L>35)]) if ((m>.5)&(L>35)).any() else 128
    f=(L/mid)[...,None]*gain; t=C(c)*np.minimum(f,1)+ (255-C(c))*np.clip(f-1,0,1)*.55
    a[...,:3]=a[...,:3]*(1-m[...,None]*amt)+t.clip(0,255)*m[...,None]*amt; return a
def skinm(a): h,s,v=hsv(a); return (h>65)&(h<150)&(s>.1)&(v>.16)
def over(n,a,body='',under=''):
    w,h=ref[n].size; im=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA')
    def r(b): return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*8}" height="{h*8}" viewBox="0 0 {w} {h}">{b}</svg>'.encode()))).convert('RGBa').resize((w,h),Image.LANCZOS).convert('RGBA')
    if under: u=r(under); u.alpha_composite(im); im=u
    if body: im.alpha_composite(r(body))
    im.save(f'new/{n}.png')
def leaf(x,y,r,s=1,c='#6f9a34'): return f'<g transform="translate({x} {y}) rotate({r}) scale({s})"><path d="M0 2L0 -9" {k} fill="none"/><path d="M0 -4C-6 -5 -8 -10 -7 -12C-2 -12 0 -8 0 -4Z" fill="{c}" {k}/><path d="M0 -7C5 -7 7 -12 6 -14C1 -14 0 -10 0 -7Z" fill="#8fb84a" {k}/></g>'
SK='#8f9a7c'  # a slightly paler, older skin for everyone
def skin(a,amt=.55): return tint(a,skinm(a),SK,amt,mid=115)
# ---- common zombies: mossy coat, pale skin, sprouts
for n in ref:
    if n.startswith('Zombie_') and not any(t in n for t in('paper','jackbox','digger','screendoor','flag1','flag3','flagpole')) or n.startswith(('Zombie_innerarm_s','Zombie_outerarm_s')):
        a=arr(n); s=skinm(a); h,S,v=hsv(a); cloth=~s&(h<60)|~s&(h>330)
        a=skin(a)
        if ('arm' in n or n in('Zombie_body',)) : a=tint(a,(h<45)&(S>.18)&(v>.12),'#56613c',.9,mid=70)
        b=''; w,H=ref[n].size
        if n=='Zombie_tie': a=tint(a,np.ones_like(h),'#6f9a34',.9,mid=90)
        if n=='Zombie_hair': b=leaf(w*.45,H*.5,-14,.95)+leaf(w*.7,H*.62,28,.75)
        over(n,a,b)
# ---- Editor
for n in ref:
    if not n.startswith('Zombie_paper_'): continue
    a=arr(n); t=n[13:]; h,S,v=hsv(a); s=skinm(a); b=''
    a=skin(a)
    if t in('body',) or 'arm' in t: a=tint(a,~s&(S<.25)&(v<.5)&(v>.09),'#5b3b34',.95,mid=48)
    if t=='body': b=f'<path d="M14 14L19 12L23 32L19 40L14 34Z" fill="#b3262d" {k}/><path d="M36 38h9v10h-9Z" fill="#d9cfae" {k}/><path d="M39 40v-8M43 40v-7" stroke="#3f8f5a" stroke-width="2"/>'
    if t=='lowerbody1': a=tint(a,(S>.18)&((h>320)|(h<20)),'#2f6b47',1,mid=150)
    if t=='madhead':
        a=tint(a,s,'#a07a68',.55,mid=115); a=tint(a,(S>.12)&((h>330)|(h<15))&(v>.6),'#ff4a35',.6,mid=190); b=f'<path d="M3 19L15 25M44 14L28 24" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
    if t=='hairpiece': b=f'<path d="M20 12C12 9 4 13 1.5 21C10 22 20 21 30 16Z" fill="#3f8f5a" {k}/><path d="M5 18C10 14 15 13 20 13.5" stroke="#9bdcae" stroke-width="1.6" fill="none"/><path d="M18 14C28 9 40 9 50 15" fill="none" stroke="{INK}" stroke-width="5"/><path d="M18 14C28 9 40 9 50 15" fill="none" stroke="#3a3a3a" stroke-width="2.4"/>'
    if t.startswith('paper'):
        a=tint(a,(S<.3)&(v>.3),'#e0cf9c',.75,mid=185); b=''
    over(n,a,b)
# ---- Sapper
helmet=f'<path d="M9 19C8 3 28 -3 42 2C53 6 56 14 55 23C42 15 24 13 9 19Z" fill="#d0a32a" {K}/><path d="M14 9C20 4 28 3 34 4" stroke="#f3d77a" stroke-width="2.4" fill="none" stroke-linecap="round"/><path d="M6 20C22 12 42 14 58 24" fill="none" stroke="{INK}" stroke-width="4.4" stroke-linecap="round"/><path d="M6 20C22 12 42 14 58 24" fill="none" stroke="#a87f1c" stroke-width="1.8" stroke-linecap="round"/><circle cx="21" cy="10" r="5" fill="#fff3b0" {k}/>'
for n in ref:
    if not n.startswith('Zombie_jackbox_'): continue
    a=arr(n); t=n[15:]; h,S,v=hsv(a); s=skinm(a); b=''; a=skin(a)
    if 'arm' in t or t in('body1',): a=tint(a,~s&(S<.16)&(v>.3),'#b0602f',.95,mid=185)
    if 'leg' in t or t=='body2': a=tint(a,~s&(S<.16)&(v>.3),'#6a6d58',.95,mid=185)
    if t=='body1': b=''.join(f'<g transform="translate({x} {y}) rotate(-12)"><rect x="-3" y="-7" width="6" height="14" rx="1.6" fill="#cf3b2c" {k}/><path d="M-3 -2h6" stroke="#f0c9a0" stroke-width="1.4"/><path d="M0 -7c0 -3 2 -3 2 -5" fill="none" {k}/></g>' for x,y in((12,27),(19,26),(26,24)))
    if t.startswith('head'): b=helmet
    if t=='box':
        a=tint(a,(S>.2)&((h<25)|(h>320)),'#7d5a34',1,mid=65); a=tint(a,(S<.2)&(v>.7),'#f0c62e',1,mid=250); a=tint(a,(h>170)&(h<230)&(S>.2),'#3b2d1f',1,mid=170)
        b=f'<path d="M22 12C26 6 20 4 27 1.5" fill="none" stroke="{INK}" stroke-width="3.4"/><path d="M22 12C26 6 20 4 27 1.5" fill="none" stroke="#d9b98a" stroke-width="1.6"/>'
    if t=='box2': a=tint(a,(h>170)&(h<230)&(S>.2),'#7d5a34',1,mid=150); a=tint(a,(S>.4)&((h<20)|(h>340)),'#9a7040',.9)
    if t=='clownneck': a=tint(a,(S>.3),'#c9a86a',1,mid=90)
    if t=='handle': a=tint(a,(S>.3),'#a9aca0',1)
    if t=='clownhead':
        a=tint(a,(S<.22)&(v>.45),'#555b63',.95,mid=215); a=tint(a,((h>85)&(h<235))&(S>.3),'#c94a2b',1,mid=140);
        b=f'<path d="M30 9C31 4 35 6 36 3" fill="none" {K}/><path d="M36 -1l1.6 3.6 4.4 -.6 -2.6 3.4 2.6 3.2 -4.6 -.6 -2 3.4 -1.2 -3.8 -4.2 -.6 3.6 -2.8 -1 -3.8 3 1.4Z" fill="#ffc933" stroke="{INK}" stroke-width="1"/>'
    over(n,a,b)
# ---- Thief
for n in ref:
    if not n.startswith('Zombie_digger_'): continue
    a=arr(n); t=n[14:]; h,S,v=hsv(a); s=skinm(a); b=''; a=skin(a)
    if t=='body' or 'arm' in t: a=tint(a,(S>.4)&((h<20)|(h>335)),'#4b4a74',1,mid=52)
    if t=='body' or 'leg' in t: a=tint(a,(h>190)&(h<260)&(S>.15),'#2a2a33',.9,mid=42)
    if t=='body': b=f'<path d="M44 12C64 8 77 28 73 48C69 64 50 64 42 50Z" fill="#a07c48" {K}/><path d="M48 18C58 16 66 24 68 34" stroke="#c9a76e" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M46 46C52 54 62 54 68 46" stroke="#6f532c" stroke-width="2.4" fill="none"/><circle cx="58" cy="37" r="7" fill="#ffd84a" {k}/>'+''.join(f'<path d="M58 27.6v-2.6" stroke="#ffd84a" stroke-width="2.2" transform="rotate({q} 58 37)"/>' for q in range(0,360,45))
    if t in('head','head2'):
        H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; band=(Y>19)&(Y<42)&(a[...,3]>200); eye=((X-7.5)**2/30+(Y-30)**2/30<1)|((X-32)**2/62+(Y-28.5)**2/62<1)
        m=band&~eye; a=tint(a,m,'#23222e',.96,mid=120)
    if t.startswith('hardhat'): a=tint(a,(S<.2)&(v>.25),'#565a80',.95,mid=190)
    if t=='pickaxe': a=tint(a,(S<.2)&(v>.2),'#c9a642',.8,mid=110)
    over(n,a,b)
# ---- Commander flag
sk=lambda x,y,r,s=1:f'<g transform="translate({x} {y}) rotate({r}) scale({s})"><path d="M0 -12C-12 -12 -13 1 -8 6V13H8V6C13 1 12 -12 0 -12Z" fill="#efe6cb" {k}/><circle cx="-4.4" cy="-1" r="3.2" fill="{INK}"/><circle cx="4.4" cy="-1" r="3.2" fill="{INK}"/><path d="M0 3l-1.6 3h3.2ZM-3 9v4M1 9v4M4.6 9v4" fill="{INK}" stroke="{INK}" stroke-width="1"/></g>'
for n in('Zombie_flag1','Zombie_flag3'):
    a=arr(n); h,S,v=hsv(a); br=(h>12)&(h<45)&(S>.2)&(v>.3); a=tint(a,np.array(Image.fromarray((br*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))>0,'#c02420',1,mid=130)
    al=a[...,3].copy(); a=tint(a,np.ones_like(h),'#8e1f2c',.6,mid=80); over(n,a,sk(31,34,24,1.05))
    i=np.array(Image.open(f'new/{n}.png')); i[...,3]=np.minimum(i[...,3],al); Image.fromarray(i).save(f'new/{n}.png')
a=arr('Zombie_flagpole'); over('Zombie_flagpole',tint(a,a[...,3]>0,'#b08a3c',.8,mid=60))
# ---- Mirror: same door, glass instead of mesh, gold frame
for j in(1,2,3):
    n=f'Zombie_screendoor{j}'; a=arr(n); h,S,v=hsv(a); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]
    top=15+(X-10)*.22; bot=84+(X-10)*.235; inn=(X>11)&(X<49)&(Y>top)&(Y<bot)
    a=tint(a,(S<.25)&(v>.35)&~inn,'#d0ab52',.85,mid=205)
    g=np.array(Image.fromarray(((inn&(a[...,3]>0))*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))>0; g&=inn
    if j==3: g=inn&(np.array(ref[n].getchannel('A').filter(ImageFilter.MaxFilter(7)))>60)
    sh=(Y-top)/70; base=C('#b7dce6')[None,None]*(1-sh[...,None]*.38); st=((X*1.1+Y)%38<6)|(((X*1.1+Y)%38>9)&((X*1.1+Y)%38<11)); base=np.where(st[...,None],base*.5+127,base)
    L=lum(a); mesh=(a[...,3]/255*.16)[...,None]
    a[...,:3]=np.where(g[...,None],base*(1-mesh)+a[...,:3]*mesh,a[...,:3]); a[...,3]=np.where(g,245,a[...,3])
    b='' if j==1 else f'<path d="M30 20L25 42L36 56L27 78M25 42L13 50M36 56L48 52" fill="none" stroke="#24333a" stroke-width="1.5"/>'
    over(n,a,b)
# ---- Blood sunflower
a=arr('Marigold_petals'); h,S,v=hsv(a); a=tint(a,(v>.3),'#c4242c',1,mid=235); Y,X=np.mgrid[0:74,0:74]; r=np.hypot(X-36,Y-36); a=tint(a,(r<27)&(v>.3),'#7d1420',.8,mid=70)
ang=np.degrees(np.arctan2(Y-36,X-36)); a[...,:3]=np.where(((r>20)&(r<33)&((ang%40)<3))[...,None],a[...,:3]*.6,a[...,:3]); over('Marigold_petals',a)
for n in('Marigold_head','Marigold_blink1','Marigold_blink2'):
    a=arr(n); h,S,v=hsv(a); g=(h>75)&(h<170)&(S>.25); a=tint(a,~g&(S>.3),'#8f2f22',.95,mid=185); a=tint(a,g,'#ffcf3a',1,mid=70)
    over(n,a,f'<path d="M10 31v5M20 33v5M31 31v5" stroke="#d11f2b" stroke-width="3" stroke-linecap="round"/>' if n.endswith('head') else '')
over('Marigold_mouth',tint(arr('Marigold_mouth'),hsv(arr('Marigold_mouth'))[1]>.5,'#ff4a35',.7))
for n in('Marigold_eyebrow1','Marigold_eyebrow2'): a=arr(n); over(n,tint(a,hsv(a)[1]>.3,'#4a0d12',1,mid=110))
# ---- Debt-nut: garlic recoloured to a nut, chained
ch=lambda d:f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="5"/><path d="{d}" fill="none" stroke="#c3c9cc" stroke-width="2.3" stroke-dasharray="3.6 1.7"/>'
for j in(1,2,3):
    n=f'Garlic_body{j}'; a=arr(n); h,S,v=hsv(a); eye=((S<.12)&(v>.85))|((h>255)&(h<340)&(S>.12)); a=tint(a,~eye&(v>.2),'#b57a3c',.95,mid=205)
    over(n,a,ch('M3 44C16 52 44 52 57 44')+f'<path d="M26.5 47v-2c0 -5 8 -5 8 0V47" fill="none" {K}/><rect x="23.5" y="45.5" width="14" height="10" rx="2" fill="#dcae33" {k}/><circle cx="30.5" cy="50" r="1.6" fill="{INK}"/>')
for n in('Garlic_stem1','Garlic_stem2','Garlic_stem3'): a=arr(n); over(n,tint(a,a[...,3]>0,'#6b4524',.9,mid=90))
for n in('Garlic_blink1','Garlic_blink2'): a=arr(n); h,S,v=hsv(a); over(n,tint(a,~(((S<.12)&(v>.85))|((h>255)&(h<340)&(S>.12)))&(v>.2),'#b57a3c',.95,mid=205))
for j in(1,2,3,4): n=f'Garlic_stink{j}'; a=arr(n); a[...,3]=0; over(n,a)
# ---- Thorn-nut: same tall-nut, green husk tone and spikes
for n in('Tallnut_body','Tallnut_cracked1','Tallnut_cracked2','Tallnut_blink1','Tallnut_blink2'):
    a=arr(n); h,S,v=hsv(a); a=tint(a,(S>.3)&(h>25)&(h<62),'#77953a',.85,mid=112)
    if 'blink' in n: over(n,a); continue
    A=np.array(ref[n].getchannel('A'))>128; H,W=A.shape; sp=''; mid=''
    for y in range(12,H-10,13):
        xs=np.where(A[y])[0]
        for x,d in((xs[0],-1),(xs[-1],1)):
            if d>0 and 24<y<62: continue
            x=x+(7 if d<0 else -7); sp+=f'<path d="M{x} {y-5}L{max(1,min(W-1,x+d*15))} {y-1}L{x} {y+5}Z" fill="#c9d06a" {k}/>'
    for x,y in((30,24),(52,14),(26,58),(30,92),(52,84),(78,82),(40,118),(66,112),(84,110),(22,124),(60,134)):
        if A[min(y,H-1),x]: mid+=f'<path d="M{x-4} {y+2}L{x-1} {y-9}L{x+4} {y+2}Z" fill="#c9d06a" {k}/>'
    over(n,a,sp+mid)
# ---- Solar pumpkin: golden shell, light inside
for n in('Pumpkin_front','pumpkin_damage1','Pumpkin_damage2','Pumpkin_damage3'):
    a=arr(n); h,S,v=hsv(a); dark=(v<.45)&(a[...,3]>200)&(S>.3); a=tint(a,(S>.4)&(v>.45)&(h<50),'#f5b52a',.75,mid=150)
    H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; er=np.array(Image.fromarray((dark*255).astype('uint8')).filter(ImageFilter.MinFilter(3)))>0; glow=np.array(Image.fromarray((er*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.6)))/255.*((Y>22)&(Y<66)&(X>16)&(X<104))
    a[...,:3]=a[...,:3]*(1-glow[...,None])+C('#fff3a0')*glow[...,None]; over(n,a,''.join(f'<path d="M60 {27}v-4.5" stroke="#fff3a0" stroke-width="2.6" stroke-linecap="round" transform="rotate({q} 60 42)"/>' for q in(-50,-25,0,25,50)))
a=arr('Pumpkin_back'); h,S,v=hsv(a); over('Pumpkin_back',tint(a,(S>.4)&(h<50),'#e0a024',.7,mid=100))
# ---- Overheated pea (back head): same head, red-hot
a=arr('Splitpea_head'); h,S,v=hsv(a); Y,X=np.mgrid[0:50,0:55]; g=np.clip((X-8)/34,0,1)*((h>50)&(h<150)&(S>.3)); a=tint(a,g,'#f0642a',1,mid=165); over('Splitpea_head',a,f'<path d="M40 14c3 5 -1 8 2 13M47 18c2 4 0 7 1 10" fill="none" stroke="#ffd24a" stroke-width="2" stroke-linecap="round"/>')
# ==== day and night zombies, second batch
def red(a): h,S,v=hsv(a); return (S>.5)&((h<16)|(h>340))
def white(a,t=.55): h,S,v=hsv(a); return (S<.16)&(v>t)
# ---- cone: dark red warning cone with pale bands; bucket: rusty iron with rivets
for j in(1,2,3):
    n=f'Zombie_cone{j}'; a=arr(n); h,S,v=hsv(a); m=(S>.4)&(v>.3); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]
    a=tint(a,m,'#b5301f',1,mid=150); yy=Y+(X-30)**2*-.012; a=tint(a,m&(((yy>13)&(yy<20))|((yy>28)&(yy<36))),'#efe3bd',1,mid=95); over(n,a)
    n=f'Zombie_bucket{j}'; a=arr(n); h,S,v=hsv(a); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; m=white(a,.25)
    ns=np.array(Image.fromarray(np.random.RandomState(5).randint(0,255,(H//6,W//6)).astype('uint8')).resize((W,H),Image.BICUBIC))/255.
    a=tint(a,m,'#8f8a80',.8,mid=170); a=tint(a,m*((ns-.42)*4).clip(0,1),'#9a5428',.85,mid=130)
    over(n,a,''.join(f'<circle cx="{x}" cy="{y}" r="1.7" fill="#d8c9a8" {k.replace("1.5","1")}/>' for x,y in((20,15),(30,16.5),(40,16.5),(50,15)) if ref[n].getpixel((int(x),int(y)))[3]>200))
# ---- pole vaulter: purple kit, red band, bone pole
for n in ref:
    if not n.startswith('Zombie_polevaulter_'): continue
    a=arr(n); t=n[19:]; h,S,v=hsv(a); blue=(h>185)&(h<235)&(S>.4); yel=(h>35)&(h<62)&(S>.4)&(v>.3); r=red(a); w=white(a,.6)
    a=skin(a); a=tint(a,r,'#57307a',1,mid=70); a=tint(a,blue,'#c4302b',1,mid=130); a=tint(a,yel,'#d9d4c4',.9,mid=185)
    if t.startswith('pole'): a=tint(a,w,'#d9c590',.9,mid=225); a=tint(a,r,'#7a1f1c',1,mid=70)
    over(n,a)
# ---- football: black-violet armour, acid skulls, spikes
for n in ref:
    if not n.startswith('Zombie_football_'): continue
    a=arr(n); t=n[16:]; w=white(a,.5); h,S,v=hsv(a); r=red(a) if t=='head' else (S>=.16)&((h<22)|(h>335)); a=skin(a)
    a=tint(a,r,'#3d2b60',1,mid=75); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; b=''
    if t.startswith('helmet'):
        sk_=w&(((X>40)&(Y<34))|(Y<14)); a=tint(a,sk_,'#a6e03a',1,mid=235); a=tint(a,w&~sk_,'#b9a98a',.7,mid=190)
        b=''.join(f'<path d="M{x-3.6} {y+3}L{x+d} {y-8}L{x+3.6} {y+3}Z" fill="#d9cfae" {k} transform="rotate({q} {x} {y})"/>' for x,y,q,d in((21,6,-24,0),(34,3.5,2,0),(47,7,26,0),(57,17,52,0)))
    if t=='upperbody': sk_=w&(X<70)&(Y>46); a=tint(a,sk_,'#a6e03a',1,mid=235); a=tint(a,w&~sk_,'#a89c86',.8,mid=200)
    if t=='lowerbody' or 'leg_upper' in t: a=tint(a,w,'#8d8676',.85,mid=205)
    over(n,a,b)
# ---- dancer: a dancing healer in a teal suit with moss hair
cross=lambda x,y,s=1:f'<g transform="translate({x} {y}) scale({s})"><path d="M-1.8 -5.4h3.6v3.6h3.6v3.6h-3.6v3.6h-3.6v-3.6h-3.6v-3.6h3.6Z" fill="#f4f1e2" {k}/></g>'
for n in ref:
    if 'ackson_' not in n: continue
    a=arr(n); t=n[15:]; h,S,v=hsv(a); r=(S>.45)&((h<20)|(h>335)); mouth=(t=='head'); a=skin(a)
    if not mouth: a=tint(a,r,'#1f7f74',1,mid=52)
    if t=='hair': a=tint(a,np.ones_like(h),'#5f8a34',1,mid=34,gain=.9)
    if 'foot' in t or 'toe' in t: a=tint(a,r,'#1c2b27',1,mid=40)
    over(n,a,cross(46,31,1.15) if t=='body1' else '')
for n in ref:
    if not n.startswith('Zombie_dancer_'): continue
    a=arr(n); t=n[14:]; h,S,v=hsv(a); pur=(h>270)&(h<330)&(S>.25); cy=(h>155)&(h<190)&(S>.35); yel=(h>30)&(h<60)&(S>.4); r=red(a); bl=(h>190)&(h<225)&(S>.25); a=skin(a)
    a=tint(a,pur,'#e6e2d0',1,mid=110); a=tint(a,cy,'#1f9a86',1,mid=150); a=tint(a,bl,'#355b52',.9,mid=62)
    if t=='hair': a=tint(a,yel,'#7fa63a',1,mid=150); a=tint(a,r,'#efece0',1,mid=70)
    over(n,a,cross(28,35,.62).replace('#f4f1e2','#d02c2c') if t=='hair' else '')
# ==== pool and fog zombies, third batch
weed=lambda x,y,l,r=0,c='#3f7a3c':f'<path transform="translate({x} {y}) rotate({r})" d="M-1.5 0C-5 {l*.35} 3 {l*.55} -1.5 {l}C4 {l*.8} 5 {l*.4} 2 0Z" fill="{c}" {k.replace("1.5","1")}/>'
def cols(a): 
    h,S,v=hsv(a); return h,S,v,(S>.45)&((h<18)|(h>335))&(v>.12),(S>.4)&(h>38)&(h<65)&(v>.3)
def teeth(n,W): return False
for n in ref:
    # ---- snorkel: a drowned one, blue skin, water weeds, glowing mask
    if n.startswith('Zombie_snorkle_'):
        a=arr(n); t=n[15:]; h,S,v,r,y=cols(a); sk=skinm(a); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; w=(S<.2)&(v>.6)
        a=tint(a,sk,'#7c9f92',.68,mid=115); b=''
        if 'head' in t and t not in('head_jaw','headlips'):
            lens=(h>185)&(h<260)&(v<.62)&(S>.08)&(X<W*.66); a=tint(a,lens,'#35d6c4',.62,mid=75); a=tint(a,y,'#b9743a',.95,mid=170); a=tint(a,r&(X>W*.7),'#3a2f5e',1,mid=60)
            b=weed(W*.62,7,20,-38)+weed(W*.74,10,26,-22,'#5d8f3a')+weed(W*.52,5,13,30,'#5d8f3a')
        elif 'arm_upper' in t: a=tint(a,y,'#d0672a',.95,mid=185); a=tint(a,y&(abs(Y-H*.27)<H*.055),'#eee2c4',1,mid=130)
        elif t=='snorkle': a=tint(a,S>.2,'#3a2f5e',1,mid=45)
        elif t=='body1': a=tint(a,w,'#a9b59a',.9,mid=225); b=weed(22,8,26,-12)+weed(13,10,16,14,'#5d8f3a')
        elif t=='body2' or 'leg_upper' in t: a=tint(a,r,'#274a4a',1,mid=70); b=weed(W*.4,3,H*.75,0,'#5d8f3a') if t=='body2' else ''
        elif r.any(): a=tint(a,r,'#2c5a56',1,mid=38)
        over(n,a,b)
    # ---- dolphin rider: black wetsuit, a bone dolphin
    if n.startswith('Zombie_dolphinrider_'):
        a=arr(n); t=n[20:]; h,S,v,r,y=cols(a); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; b=''
        if 'dolphin' in t:
            w=(S<.12)&(v>.75)&(a[...,3]>200); red=r; a=tint(a,~w&~red,'#4b3a68',.9,mid=105); light=np.clip((lum(arr(n))-118)/40,0,1)*(~w); a=tint(a,light,'#d8cba6',.85,mid=150)
            rib=lambda x,y,q,l:f'<path transform="translate({x} {y}) rotate({q})" d="M0 0C4 {l*.3} 4 {l*.7} -1 {l}" fill="none" stroke="#14160f" stroke-width="4.2" stroke-linecap="round"/><path transform="translate({x} {y}) rotate({q})" d="M0 0C4 {l*.3} 4 {l*.7} -1 {l}" fill="none" stroke="#e5d9b8" stroke-width="2.3" stroke-linecap="round"/>'
            if t=='dolphinbody1': b=''.join(rib(x,y,q,l) for x,y,q,l in((42,40,8,14),(50,35,4,17),(58,31,0,18),(66,29,-5,16)))+'<circle cx="20.5" cy="60.5" r="2.1" fill="#ff4a2a"/>'
            if t=='dolphininwater': b=''.join(rib(x,y,q,l) for x,y,q,l in((60,17,14,11),(69,15,8,12),(78,15,4,11)))
        else: a=tint(a,skinm(a),'#7f9a8c',.6,mid=115); a=tint(a,r&~(np.full_like(r,t=='jaw')),'#27313f',1,mid=66); 
        if t=='head': b=''.join(f'<path d="M{x-3} {y+2}L{x+d} {y-7}L{x+3.5} {y+2}Z" fill="#35c9b4" {k.replace("1.5","1.1")}/>' for x,y,d in((27,8,1),(35,10,3),(41,16,5)))
        if t=='body1': b='<path d="M10 20C18 16 28 20 36 30" fill="none" stroke="#35c9b4" stroke-width="2.4"/>'
        over(n,a,b)
    # ---- zamboni: an ice hearse
    if n.startswith('Zombie_zamb'):
        a=arr(n); t=n.split('_',2)[2]; h,S,v,r,y=cols(a); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; blue=(h>205)&(h<240)&(S>.5); b=''
        if 'driver' in n:
            a=skin(a); jean=(h>195)&(h<230)&(S>.2)&(S<.62)
            if t=='beanie': a=tint(a,r,'#4a2f78',1,mid=85)
            if 'mullet' in t: a=tint(a,S>.4,'#8fc24a',1,mid=120)
            if t in('body','legs'): a=tint(a,jean,'#3b3550',.95,mid=62)
        else:
            if t.startswith('1'): a=tint(a,(S<.2)&(v>.3),'#a9c6d6',.85,mid=205); a=tint(a,r,'#5b2a86',1,mid=52); a=tint(a,S<.2,'#eef6fa',0); 
            if t.startswith('1'): tp=lambda x:int(np.where(a[:,x,3]>200)[0][0]); b=''.join(f'<path d="M{x-5} {tp(x-5)+4}L{x-1} {max(1,tp(x)-d)}L{x+6} {tp(x+6)+4}Z" fill="#d9f3ff" {k}/>' for x,d in((20,10),(33,12),(46,11),(59,10)))
            a=tint(a,blue,'#2f2946',1,mid=72)
            if 'wheel' in t: a=tint(a,(v>.55)&(S<.2),'#d8c9a0',.9,mid=205)
        over(n,a,b)
    # ---- bobsled team: frozen, ice-white suits
    if n.startswith('Zombie_bobsled_'):
        a=arr(n); t=n[15:]; h,S,v,r,y=cols(a); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; a=tint(a,skinm(a),'#86a9b8',.75,mid=115); b=''
        if t=='newhead':
            g=(h>20)&(h<45)&(S>.3)&(Y<H*.66); a=tint(a,g,'#8a58d0',.8,mid=150); a=tint(a,r&(Y<H*.66),'#2b4f78',1,mid=75)
            b=''.join(f'<path d="M{x-3} {y+2}L{x+d} {y-8}L{x+3.5} {y+2}Z" fill="#d9f3ff" {k.replace("1.5","1.1")}/>' for x,y,d in((22,6,-2),(31,5,0),(40,8,3),(46,15,6)))
        else:
            a=tint(a,r,'#8fb9cf' if not('foot' in t or 'hand' in t) else '#2b4f78',1,mid=62)
            if t=='body1': b='<path d="M8 20C17 14 27 18 33 30" fill="none" stroke="#2b4f78" stroke-width="4"/>'
        over(n,a,b)
    # ---- balloon: a violet balloon with a glowing eye, graveyard rags
    if n.startswith('Zombie_balloon_'):
        a=arr(n); t=n[15:]; h,S,v,r,y=cols(a); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; a=skin(a); b=''
        if t in('top','bottom','pop1','pop2'): a=tint(a,(S>.4),'#7a3fb0',1,mid=75 if t!='top' else 68)
        if t=='top': b='<ellipse cx="42" cy="26.5" rx="6.5" ry="8.5" fill="#d6ff5a" stroke="#14160f" stroke-width="2"/><ellipse cx="40.5" cy="27" rx="2.3" ry="4.6" fill="#14160f"/><path d="M6 26C10 18 14 13 20 9M8 21l4 2.5M12 15.5l4 3M17 10.5l3 3.6" fill="none" stroke="#14160f" stroke-width="1.8" stroke-linecap="round"/>'
        elif t=='hat': a=tint(a,r,'#4a2f78',1,mid=75); a=tint(a,(h>190)&(h<240)&(S>.4),'#a6e03a',1,mid=110)
        elif 'propeller' in t: a=tint(a,y,'#d9cfae',.9,mid=170)
        elif t=='body1' or 'arm_upper' in t: a=tint(a,(S<.14)&(v>.35)&~skinm(arr(n)),'#8a7f9c',.8,mid=160)
        elif 'leg' in t or t=='body2': a=tint(a,(h>185)&(h<230)&(S>.15),'#43453a',.9,mid=62)
        over(n,a,b)
    # ---- pogo: graveyard punk, acid mohawk, bone stick
    if n.startswith('Zombie_pogo_'):
        a=arr(n); t=n[12:]; h,S,v,r,y=cols(a); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; a=skin(a); b=''
        if t=='hair':
            a=tint(a,a[...,3]>0,'#8fd02f',1,mid=60); tp=lambda x:int(np.where(a[:,min(x,W-1),3]>200)[0][-1]) if (a[:,min(x,W-1),3]>200).any() else 9
            b=''.join(f'<path d="M{x-3} {tp(x)}L{x+d} 1L{x+3.5} {tp(x)}Z" fill="#a6e03a" {k.replace("1.5","1")}/>' for x,d in((int(W*.25),-1),(int(W*.38),0),(int(W*.51),2)))
        elif t.startswith('stick'): a=tint(a,r,'#d8c794',1,mid=76); a=tint(a,(S<.15)&(v>.4),'#6f4aa0',.75,mid=160)
        elif t=='body' or 'arm_upper' in t: a=tint(a,(h<400)&(S<.42)&(v<.4)&(v>.03)&~((h>60)&(h<150)&(S>.17)&(v>.2)),'#3d2456',.9,mid=34)
        elif 'leg' in t and 'foot' not in t: a=tint(a,(h>190)&(h<230)&(S>.25),'#4a2a2f',.9,mid=48)
        if t=='body': b='<g transform="translate(17 39) rotate(12)"><path d="M-6 -1C-6 -8 6 -8 6 -1C6 2 4 3 3.5 6H-3.5C-4 3 -6 2 -6 -1Z" fill="#d6ff5a" stroke="#14160f" stroke-width="1.2"/><circle cx="-2.4" cy="-.8" r="1.6" fill="#14160f"/><circle cx="2.4" cy="-.8" r="1.6" fill="#14160f"/></g>'
        over(n,a,b)
# ==== roof zombies and the yeti, fourth batch
def stitch(x1,y1,x2,y2,n=4,c='#1a1c14',w=1.5,l=3.4):
    dx,dy=x2-x1,y2-y1; q=math.hypot(dx,dy); nx,ny=-dy/q*l,dx/q*l; r=f'M{x1} {y1}L{x2} {y2}'
    for j in range(n): t=(j+.5)/n; x,y=x1+dx*t,y1+dy*t; r+=f'M{x-nx:.1f} {y-ny:.1f}L{x+nx:.1f} {y+ny:.1f}'
    return f'<path d="{r}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
def skull(x,y,s=1,c='#e6dcb8'): return f'<g transform="translate({x} {y}) scale({s})"><path d="M-10 -1C-10 -14 10 -14 10 -1C10 4 7 5 6 10H-6C-7 5 -10 4 -10 -1Z" fill="{c}" {K}/><circle cx="-4" cy="-1" r="2.9" fill="{INK}"/><circle cx="4.4" cy="-1" r="2.9" fill="{INK}"/><path d="M0 3v2.6M-2.6 7v3M2.6 7v3" stroke="{INK}" stroke-width="1.6"/></g>'
balls={}
for n in ref:
    # ---- bungee: a grave robber in a violet coat
    if n.startswith('Zombie_bungi_'):
        a=arr(n); t=n[13:]; h,S,v,r,y=cols(a); brown=(h>20)&(h<48)&(S>.45)&(v>.12); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; a=skin(a); b=''
        if 'head' not in t and t not in('jaw','tongue'): a=tint(a,r,'#4d3273',1,mid=62); a=tint(a,brown,'#3c4038' if 'body' not in t else '#565a4c',.9,mid=75)
        if t.startswith('head'): b=stitch(W*.3,H*.2,W*.5,H*.3,3,w=1.3,l=2.6)
        if t=='hair': a=tint(a,a[...,3]>0,'#8fd02f',.9,mid=50)
        over(n,a,b)
    # ---- ladder: a gravedigger with a bone ladder
    if n.startswith('Zombie_ladder_'):
        a=arr(n); t=n[14:]; h,S,v,r,y=cols(a); H,W=h.shape; a=skin(a); b=''
        if t[0].isdigit(): a=tint(a,(v>.22)&(a[...,3]>0),'#dccb9a',.92,mid=165)
        elif t!='head' and t!='jaw': a=tint(a,r,'#5f7f2b',1,mid=72); a=tint(a,(h>195)&(h<245)&(S>.2),'#46394f',.9,mid=62)
        over(n,a,b)
    # ---- catapult: an undertaker who throws skulls
    if n.startswith('Zombie_catapult_'):
        a=arr(n); t=n[16:]; h,S,v,r,y=cols(a); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; b=''
        ball=(h>12)&(h<32)&(S>.55)&(v>.28)
        if 'driver' in n: a=skin(a); a=tint(a,(h>200)&(h<250)&(S>.15),'#37304a',.95,mid=62); a=tint(a,(h>20)&(h<45)&(S>.25)&(v>.3)&('foot' in t),'#5a4a5f',.9,mid=130)
        elif t=='basketball': a[...,3]=0; b=skull(W/2,H/2,min(W,H)/24.5)
        elif 'withball' in t:
            m=ball&(X>W*.8); ys,xs=np.where(m); cx,cy=np.median(xs),np.median(ys); a=tint(a,m,'#cfc39a',1,mid=120); b=skull(cx,cy,.95)
        elif t in('siding','siding_damage'): a=tint(a,(h>90)&(h<150)&(S>.3),'#7a3fb0',1,mid=110)
        elif t in('body','body_overlay1','body_overlay2'): a=tint(a,(h<40)&(S>.2)&(v>.15)&~r,'#4c5a3c',.75,mid=62)
        elif t.startswith('manhole'): a=tint(a,v>.15,'#8f8a6c',.55,mid=95)
        elif t in('basket','basket_overlay'): a=tint(a,(v>.5)&(S<.2),'#c9bd98',.9,mid=215)
        if t.startswith('pole'): a=tint(a,(v>.6)&(S<.2)&(X>W*.68)&(X<W*.88),'#d8cba0',.9,mid=220); a=tint(a,(S<.25)&(v>.1)&(v<.5)&(X<W*.84),'#6d6553',.8,mid=62)
        over(n,a,b)
    # ---- gargantuar: a stitched giant with a glowing eye
    if n.startswith('Zombie_gargantuar_'):
        a=arr(n); t=n[18:]; h,S,v,r,y=cols(a); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; b=''
        if t=='telephonepole':
            wood=(h<45)&(S>.3)&(v>.15); a=tint(a,wood,'#5d5348',.9,mid=85); ns=np.array(Image.fromarray(np.random.RandomState(3).randint(0,255,(H//7+1,W//7+1)).astype('uint8')).resize((W,H),Image.BICUBIC))/255.; a=tint(a,wood*((ns-.5)*4).clip(0,1),'#5f8a34',.8,mid=85)
        elif t=='duckxing': a=tint(a,y,'#a6e03a',.9,mid=190)
        elif t=='zombie': a=skin(a)
        else:
            a=tint(a,skinm(a),'#6a8088',.75,mid=98); a=tint(a,(h<22)&(S>.12)&(S<.5)&(v<.5)|(h>335)&(S>.12)&(S<.5)&(v<.5),'#3a2b52',.95,mid=62) if t.startswith('body1') else a
            a=tint(a,(h>210)&(h<255)&(S>.2),'#2f3a2e',.9,mid=48)
            if t.startswith('head') and 'redeye' not in t:
                cy_,cx_=np.array(np.where((S<.35)&(v>.75)&(X>W*.42)&(Y<H*.72))).mean(1); rr=np.hypot(X-cx_,Y-cy_); g=(rr<W*.235)&(S<.4)&(v>.5); a=tint(a,g,'#d6ff5a',.9,mid=225)
            if t.startswith('head'): b=stitch(W*.3,H*.36,W*.46,H*.25,4)
            if t.startswith('outerarm_lower') : b=stitch(W*.25,H*.42,W*.5,H*.3,4)
            if t=='outerarm_upper': b=stitch(W*.35,H*.72,W*.68,H*.55,4)
        over(n,a,b)
    # ---- imp: the giant's little helper in acid and violet
    if n.startswith('Zombie_imp_'):
        a=arr(n); t=n[11:]; h,S,v,r,y=cols(a); a=tint(a,skinm(a),'#6a8088',.7,mid=105)
        if t in('body1','arm1','arm1_bone'): a=tint(a,r,'#6a3aa0',1,mid=75)
        over(n,a,stitch(13,15,21,10,3,w=1.2,l=2.2) if t=='head' else '')
    # ---- yeti: black as night, icy tips
    if n.startswith('Zombie_yeti_'):
        a=arr(n); t=n[12:]; h,S,v,r,y=cols(a); H,W=h.shape; Y,X=np.mgrid[0:H,0:W]; L0=lum(a); eye=(h>30)&(h<75)&(v>.75)&(t=='head')
        fur=((h>150)&(h<320)|(S<.1))&(v>.3)&~eye&~skinm(a); 
        if t=='head': fur&=~((np.hypot((X-W*.38)/(W*.3),(Y-H*.6)/(H*.2))<1)&(S<.14))
        a=tint(a,fur,'#4a3f6e',.95,mid=205); hi=((L0-222)/30).clip(0,1)*fur; a=tint(a,hi,'#9fe3f2',.8,mid=235)
        if t=='head': a=tint(a,eye,'#ff8a5a',.75,mid=235)
        a=tint(a,skinm(arr(n)),'#5f6f86',.7,mid=105); over(n,a)
print(len(os.listdir('new')),[n for n in os.listdir('new') if Image.open('new/'+n).size!=ref[n[:-4]].size])
