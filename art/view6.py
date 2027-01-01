import sys; from comp import *; from reanim import load
new=len(sys.argv)>1
def rng(n,a):
    for nm,fr in load(n)[1]:
        if nm==a: return [i for i,x in enumerate(fr) if x[0][6]>=0]
L=[]
for n,a,sz,of in(('Zombie_bungi','anim_idle',(190,200),(40,40)),('Zombie_ladder','anim_ladderwalk',(190,200),(50,40)),('Zombie_catapult','anim_idle',(330,230),(120,90)),('Zombie_yeti','anim_walk',(200,210),(40,50)),('Zombie_gargantuar','anim_walk',(330,300),(90,90)),('Zombie_imp','anim_walk',(150,160),(30,30))):
    v=rng(n,a)
    if not v: print(n,[t[0] for t in load(n)[1] if t[0].startswith('anim_')]); v=[0]
    L.append(frame(n,v[len(v)//3],new,size=sz,off=of,S=2))
o=Image.new('RGB',(1500,960),(112,150,90)); x=y=h=0
for i in L:
    if x+i.width>1500: x=0;y+=h;h=0
    o.paste(i,(x,y),i); x+=i.width;h=max(h,i.height)
o.save('view6.png')
