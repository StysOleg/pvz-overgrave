import sys; from comp import *; from reanim import load
new=len(sys.argv)>1
def rng(n,a):
    for nm,fr in load(n)[1]:
        if nm==a: return [i for i,x in enumerate(fr) if x[0][6]>=0]
L=[]
for n,a,sz,of in(('Zombie_snorkle','anim_walk',(160,190),(30,35)),('Zombie_dolphinrider','anim_walkdolphin',(240,190),(80,40)),('Zombie_zamboni','anim_drive',(330,210),(110,50)),('Zombie_bobsled','anim_walk',(150,190),(30,35)),('Zombie_balloon','anim_idle',(160,250),(30,90)),('Zombie_balloon','anim_walk',(160,190),(30,40)),('Zombie_pogo','anim_pogo',(170,200),(30,40))):
    v=rng(n,a)
    if not v: print(n,[t[0] for t in load(n)[1] if t[0].startswith('anim_')]); v=[0]
    L.append(frame(n,v[len(v)//3],new,size=sz,off=of,S=2))
o=Image.new('RGB',(1500,960),(112,150,90)); x=y=h=0
for i in L:
    if x+i.width>1500: x=0;y+=h;h=0
    o.paste(i,(x,y),i); x+=i.width;h=max(h,i.height)
o.save('view5.png')
