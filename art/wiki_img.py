"""Character previews for the wiki, assembled from the edited parts."""
import os,sys; from comp import *; from reanim import load
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
LOW.update({os.path.basename(f)[:-4].upper():f for f in glob.glob('leg/*.png')})
nd=('Zombie_duckytube','Zombie_mustache','anim_tongue','anim_screendoor','Zombie_innerarm_screendoor','Zombie_innerarm_screendoor_hand','Zombie_outerarm_screendoor')
def rng(n,a):
    for nm,fr in load(n)[1]:
        if nm==a: return [i for i,x in enumerate(fr) if x[0][6]>=0]
def z(k,*h,**a): return frame('Zombie',k,1,hide=('Zombie_duckytube','Zombie_mustache','anim_tongue')+h,**a)
def an(n,a,sz=(330,330),of=(110,100)): v=rng(n,a); return frame(n,v[len(v)//3],1,size=sz,off=of)
fh='Zombie_flaghand'
def pea():
    im=None
    for k in(10,40,90): im=frame('SplitPea',k,1,size=(130,120),off=(25,15),base=im)
    return im
def flag():
    b=dict(size=(230,210),off=(95,45)); im=frame('Zombie_FlagPole',0,1,**b); return frame('Zombie',60,1,hide=('Zombie_duckytube','Zombie_mustache','anim_tongue')+nd+('anim_cone','anim_bucket','anim_innerarm1','anim_innerarm2','anim_innerarm3'),base=im,**b)
L={'zombie':z(50,*nd,fh,'anim_cone','anim_bucket'),'cone':z(50,*nd,fh,'anim_bucket','anim_hair'),'bucket':z(50,*nd,fh,'anim_cone','anim_hair'),
'flag':flag(),
'mirror':z(50,fh,'anim_cone','anim_bucket','Zombie_outerarm_hand','Zombie_outerarm_upper','Zombie_outerarm_lower','anim_innerarm1','anim_innerarm2','anim_innerarm3'),
'editor':frame('Zombie_paper',30,1),'editor_mad':frame('Zombie_paper',150,1,swap={'ZOMBIE_HEAD':'ZOMBIE_PAPER_MADHEAD'}),'sapper':frame('Zombie_jackbox',55,1),'thief':frame('Zombie_digger',70,1),
'debtnut':frame('Garlic',8,1,size=(75,110),off=(0,15)),'thornnut':frame('Tallnut',22,1,size=(110,175),off=(0,35)),'pumpkin':frame('Pumpkin',2,1,size=(130,110),off=(10,20)),'blood':frame('Marigold',8,1,size=(95,110),off=(5,10)),'hotpea':pea()}
for k,n,a in(('pole','Zombie_polevaulter','anim_run'),('football','Zombie_football','anim_walk'),('dancer','Zombie_Jackson','anim_walk'),('snorkel','Zombie_snorkle','anim_walk'),('dolphin','Zombie_dolphinrider','anim_walkdolphin'),('hearse','Zombie_zamboni','anim_drive'),('bobsled','Zombie_bobsled','anim_walk'),('balloon','Zombie_balloon','anim_idle'),('pogo','Zombie_pogo','anim_pogo'),('bungee','Zombie_bungi','anim_idle'),('ladder','Zombie_ladder','anim_ladderwalk'),('catapult','Zombie_catapult','anim_idle'),('gargantuar','Zombie_gargantuar','anim_walk'),('imp','Zombie_imp','anim_walk'),('yeti','Zombie_yeti','anim_walk')): L[k]=an(n,a)
for k,i in L.items():
    i=i.crop(i.getbbox()); i=i.resize((i.width*2//3,i.height*2//3),Image.LANCZOS); i.save(f'{OUT}/{k}.png',optimize=True); print(k,i.size,end='; ')
