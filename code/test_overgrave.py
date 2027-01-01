import struct,random,sys
from unicorn import *; from unicorn.x86_const import *
import build_overgrave as bo
new=open('out/PvZ Overgrave.exe','rb').read(); old=open(__import__("os").environ["PVZ_DIR"]+"/PlantsVsZombies.exe",'rb').read()
R={n:globals()['UC_X86_REG_'+n.upper()] for n in 'eax ebx ecx edx esi edi ebp esp eip'.split()}
RET=0x10000000; H=0x20000000
class M:
    def __init__(s,img=new):
        u=s.u=Uc(UC_ARCH_X86,UC_MODE_32); u.mem_map(0x400000,0x400000); u.mem_write(0x400000,img[:0x2a7000])
        u.mem_map(0x30000000,0x100000); u.mem_map(H,0x400000); u.mem_map(RET&~0xfff,0x1000); u.mem_map(0,0x1000)
        s.stubs={}; s.calls=[]; u.hook_add(UC_HOOK_CODE,s.code)
    def code(s,u,a,n,_):
        if a in s.stubs:
            pop,fn=s.stubs[a]; sp=u.reg_read(R['esp']); ra=s.g(sp); args=[s.g(sp+4+4*i) for i in range(pop//4)]
            s.calls.append((a,args)); r=fn(s,args) if fn else None
            if r is not None: u.reg_write(R['eax'],r&0xffffffff)
            u.reg_write(R['esp'],sp+4+pop); u.reg_write(R['eip'],ra)
    def g(s,a): return struct.unpack('<I',s.u.mem_read(a,4))[0]
    def gi(s,a): return struct.unpack('<i',s.u.mem_read(a,4))[0]
    def gf(s,a): return struct.unpack('<f',s.u.mem_read(a,4))[0]
    def p(s,a,v): s.u.mem_write(a,struct.pack('<I',v&0xffffffff))
    def pf(s,a,v): s.u.mem_write(a,struct.pack('<f',v))
    def run(s,a,until,stack=(),**r):
        sp=0x30080000; 
        for i,v in enumerate(stack): s.p(sp+4*i,v)
        s.u.reg_write(R['esp'],sp)
        for k,v in r.items(): s.u.reg_write(R[k],v)
        s.calls.clear(); s.u.emu_start(a,until,count=3_000_000); assert s.u.reg_read(R['eip'])==until,hex(s.u.reg_read(R['eip'])); return s.u.reg_read(R['eax'])
BD,APP,PL,Z,Z2,PT,PR,USR=[H+0x20000*i for i in range(1,9)]
ok=lambda n,c:(print(('PASS ' if c else 'FAIL ')+n),c or sys.exit(1))
# rewards
m=M(); got={L:m.run(0x453a90,RET,[RET],eax=L) for L in range(1,51)}
aw=[got[L] for L in range(1,51) if L%5 or L%10==0 or L%10==5]
m.p(APP+0x82c,USR)
def avail(L):
    m.p(USR+0x24,L); k=m.run(0x453ac0,RET,[RET],eax=APP)
    def has(s): return m.run(0x453c17,RET,[0,RET],ebx=s,edi=APP)&0xff
    return {s for s in range(40) if has(s)}
have={0}; good=True
for L in range(1,50):
    a=avail(L); good&=(a==have) or print(L,a^have) is None and False
    if L%10 not in (4,9): have.add(got[L])
ok('rewards match unlocked seeds on every level',good); ok('blood sunflower after level %d'%[L for L in got if got[L]==38 and L%10 not in(4,9)][0],True)
# award screen (profile level is already the next one), preloader, random picks
scr=True
for L in range(1,50):
    b=M(); b.p(PR+0x90,APP); b.p(APP+0x82c,USR); b.p(USR+0x24,L+1); b.run(0x4066bd,0x4066fa,esi=PR); scr&=b.u.reg_read(R['edi'])==got[L]
    b=M(); b.p(PR,APP); b.p(PR+4,BD); b.p(APP+0x82c,USR); b.p(BD+0x5550,L); b.p(0x30090008,PR); b.run(0x439708,0x439761,ebp=0x30090000); scr&=b.u.reg_read(R['esi'])==got[L]
ok('new-plant screen and preloader show the real reward on all levels',scr)
pick=True
for L in (2,6,12,30,48):
    have_=avail(L)
    for va,end in((0x423564,0x423569),(0x485a37,0x485a3c)):
        for j in range(len(have_)):
            b=M(); b.stubs={0x5af400:(0,lambda s,_,j=j:j)}; pick&=b.run(va,end,eax=len(have_)) in have_
ok('random picks give unlocked plants only',pick)
# seed bar on levels without a chooser
bar=True
for L in range(1,11):
    a=avail(L); n=min(len(a),10); got_bar=[]
    b=M(); b.stubs={0x489b50:(0,lambda s,_:got_bar.append(s.u.reg_read(R['edi'])))}; b.p(BD+0x144,PL); b.p(PL+0x24,n)
    b.run(0x40b8b3,0x40b8e5,ebp=BD); bar&=set(got_bar)<=a and len(set(got_bar))==n
    if L<8: print('   bar on level',L,got_bar)
ok('seed bar holds exactly the unlocked plants',bar)
# mowers
m=M(); m.p(BD+0x8c,APP); m.p(Z,1)
for L,t in((5,0x40bcff),(10,0x40bcff),(11,0x40bd18)):
    m.p(BD+0x5550,L); m.run(0x40bcfa,t,ebp=BD,ebx=Z,ecx=APP)
ok('mowers only in zone 1',True)
# sapper
m=M(); m.p(Z+0x24,15); m.p(Z+0xba,1); m.p(Z+0x28,15); m.p(Z+0x68,999)
m.run(0x531783,0x5317a9,ebp=Z); ok('sapper fuse starts, stays alive',m.gi(Z+0xc8)==1 and m.gi(Z+0x68)==0)
m.p(Z+0xc8,-50); m.p(Z+0x28,16); m.run(0x531783,0x5317a9,ebp=Z); ok('sapper cannot be stopped while fused',m.gi(Z+0xc8)==1)
m.p(Z+0xc8,0); m.p(Z+0x24,0); m.run(0x531783,0x53179d,ebp=Z); ok('normal zombie still dies',m.gi(Z+0xc8)==0)
def head(t,ph,h=1):
    m=M(); m.p(Z+0x24,t); m.p(Z+0x28,ph); m.p(Z+0xba,h); m.p(Z+0x68,700); stop=0x529aae if (t!=15 or ph not in(15,16)) and h else 0x529edc
    m.run(0x529aa1,stop,ebx=Z); return m.gi(Z+0x68)
ok('sapper keeps his head and lights the fuse, others lose theirs',(head(15,15),head(15,16),head(0,0),head(15,0),head(15,15,0))==(0,700,700,700,700))
# thief
def bite(t,sun,hp=300,pt=0,ph=0,n=None):
    m=M(); m.p(Z+0x24,t); m.p(Z+0x28,ph); m.p(PT+0x24,pt); m.p(Z+0xc8,270); m.p(Z+4,BD); m.p(BD+0x5560,sun); m.p(PT+0x40,hp)
    for _ in range(n or hp//4): m.run(0x52fcf0,0x52fcf7,esi=PT,ebp=Z)
    bite.z=m.gi(Z+0xc8); return m.gi(BD+0x5560),m.gi(PT+0x40),m.u.reg_read(R['ecx'])
print('   thief eats sunflower: 500 ->',bite(17,500)[0]); ok('thief steals, never below 0',bite(17,500)[0]==400 and bite(17,30)[0]==0 and bite(0,500)[:2]==(500,0))
ok('bite power: calm 4, rage 20, football 12, dolphin 8',[4000-bite(a,0,4000,0,b,1)[1] for a,b in((5,0),(5,0x1f),(7,0),(14,0))]==[4,20,12,8])
bite(0,0,8000,23,0,300); ok('thorn-nut wounds but never kills',bite.z==20); ok('solar pumpkin pays about 310',300<=bite(0,0,4000,30)[0]<=320)
m=M(); m.p(Z+0xac,500); m.run(0x525d1e,0x525d25,ebp=Z); ok('editor rage: 900 hp, chill gone',(m.gi(Z+0xc8),m.gi(Z+0xcc),m.gi(Z+0xac),m.gi(Z+0x28))==(900,900,0,0x1f))
m.p(Z+0x24,5); m.run(0x530953,0x5309e9,eax=Z); m.stubs={0x531990:(0,None)}; m.p(Z+0x28,0); m.run(0x530953,0x53095c,eax=Z); ok('only the raging editor ignores cold',True)
# eaten plants
def eaten(zt,pt,sun=300,hyp=0):
    m=M(); m.stubs={0x40ddc0:(8,lambda s,a:Z2),0x4679b0:(4,None)}; m.p(Z+0x24,zt); m.p(Z+4,BD); m.p(Z+0xb8,hyp); m.p(PT+0x24,pt); m.p(PT+0x1c,3); m.p(PT+8,280); m.p(BD+0x5560,sun)
    m.run(0x52fd54,0x52fd5a,esi=PT,ebp=Z); ok('  stack ok',m.u.reg_read(R['esp'])==0x30080000); return m.gi(BD+0x5560),[(hex(a),x) for a,x in m.calls],m.gf(Z2+0x2c)
a=eaten(0,36); ok('debt nut costs 100',a[0]==200 and len(a[1])==1); ok('debt nut floor 0',eaten(0,36,40)[0]==0)
a=eaten(26,3); ok('gardener: wall-nut becomes nut zombie in row 3 at plant x',a[1][0]==('0x40ddc0',[27,3]) and a[2]==280.0); ok('gardener ignores pots',len(eaten(26,33)[1])==1)
# mirror
def pea(zt,shield,pt):
    m=M(); m.p(APP+0x8c5,1); m.p(Z,APP); m.p(Z+0x24,zt); m.p(Z+0xd8,shield); m.p(Z+0xdc,1100); m.p(Z+0xe0,1100); m.p(PR+0x5c,pt); hit=[]
    m.stubs={0x46dd30:(4,None)}
    try: m.run(0x46e000,RET,[RET],ecx=PR,eax=Z)
    except (UcError,AssertionError): pass
    return m.g(PR+0x5c),m.g(PR+0x58),m.gi(Z+0xdc),any(c[0]==0x46dd30 for c in m.calls)
a=pea(6,1,0); print('   ',a); ok('mirror turns pea around, door takes 20',a==(13,6,1080,False)); ok('fire pea and open mirror are normal',pea(6,1,6)[3] and pea(6,0,0)[3] and pea(0,0,0)[3])
# commander
def walk(row,hyp=0,dead=0):
    m=M(); m.p(Z+4,BD); m.p(Z+0xc8,270); m.p(Z+0x1c,2); m.p(BD+0x90,Z2); m.p(BD+0x94,3); z=Z2+0x15c; m.p(z+0x158,0x10001); m.p(z+0x24,1); m.p(z+0x1c,row); m.p(z+0xc8,270); m.p(z+0xb8,hyp); m.p(z+0xec,dead)
    m.stubs={0x52bee0:(0,lambda s,a:0)}; m.run(0x52ab16,0x52ab1d,[0,0,struct.unpack('<I',struct.pack('<f',.5))[0]],esi=Z); return round(m.gf(0x30080008),3)
ok('commander +30% in his row only',(walk(2),walk(1),walk(2,1),walk(2,0,1))==(.65,.5,.5,.5))
def own(t,hat,hp,ph):
    m=M(); m.p(Z+4,BD); m.p(Z+0x24,t); m.p(Z+0xc4,hat); m.p(Z+0xc8,hp); m.p(Z+0x28,ph); m.stubs={0x52bee0:(0,lambda s,a:0)}; m.run(0x52ab16,0x52ab1d,[0,0,0x3f000000],esi=Z); return round(m.gf(0x30080008),3)
ok('own speeds: cone lost, bucket on, one arm, after jump, calm',[own(2,0,270,0),own(4,2,270,0),own(0,0,100,0),own(3,0,500,13),own(0,0,270,0)]==[.9,.4,.7,.75,.5])
m=M(); m.p(Z+4,BD); m.p(Z+0xc8,100); m.p(Z+0xcc,270); m.p(Z+0x24,7); m.p(BD+0x90,Z2); m.p(BD+0x94,1); m.p(Z2+0x158,0x10001); m.p(Z2+0x24,8); m.p(Z2+0xc8,500); m.stubs={0x52bee0:(0,lambda s,a:0)}
for i in range(80): m.p(Z+0x60,i); m.run(0x52ab16,0x52ab1d,[0,0,0x3f000000],esi=Z)
ok('dancer heals his lane, +10 in 80 ticks',m.gi(Z+0xc8)==110)
# pogo and balloon on foot
ok('pogo and balloon run once on foot',[own(18,0,500,0),own(18,0,500,20),own(18,0,500,28),own(16,0,270,0x4b),own(16,0,270,0x49)]==[.8,.5,.5,.8,.5])
# ice hearse
def hearse(hyp=0,obj=0,full=0):
    m=M(); m.stubs={0x40ddc0:(8,lambda s,a:0 if full else Z2)}; m.p(Z+4,BD); m.p(Z+0x24,12); m.p(Z+0x1c,2); m.p(Z+8,400); m.p(Z+0xc8,-5); m.p(Z+0xb8,hyp); m.p(Z+0xbc,obj); m.p(Z+0xec,1)  # the game marks it dead just before
    m.run(0x531783,0x53179d,ebp=Z); n=[c[1] for c in m.calls]; m.run(0x531783,0x53179d,ebp=Z); return n,len(m.calls),m.gf(Z2+0x2c),m.u.reg_read(R['esp'])-0x30080000
ok('hearse lets one conehead out, once',hearse()==([[2,2]],0,450.0,-4)); ok('charmed hearse is empty, full board is safe',hearse(1)[0]==[] and hearse(0,0,1)[1]==0)
# gargantuar
def garg(hp):
    m=M(); m.p(Z+0xbc,1); m.p(Z+0xcc,3000); m.p(Z+0xc8,hp); e=0x527207 if hp<2250 else 0x527242; m.run(0x5271f4,e,ebx=Z); return True
ok('gargantuar throws below 75% health',garg(2249) and garg(2250))
# undertaker
def cata(pl):
    m=M(); g=[0]
    def nxt(s,a):
        p=s.u.reg_read(R['esi']); g[0]+=1
        if g[0]>len(pl): return 0
        s.p(p,PT+0x200*(g[0]-1)); return 1
    def at(s,a):
        col,row=a; o=s.u.reg_read(R['ebx']); [s.p(o+4*k,0) for k in range(4)]
        for k,(t,c) in enumerate(pl):
            if c==col: s.p(o+8,PT+0x200*k)
    m.stubs={0x41c950:(0,nxt),0x453840:(0,lambda s,a:0),0x40d2a0:(8,at)}; m.p(Z+4,BD); m.p(Z+8,700); m.p(Z+0x1c,1)
    for k,(t,c) in enumerate(pl): q=PT+0x200*k; m.p(q+0x24,t); m.p(q+0x28,c); m.p(q+8,40+80*c); m.p(q+0x1c,1)
    r=m.run(0x525890,RET,[RET,Z]); return pl[(r-PT)//0x200] if r else None
a=[cata([(1,0),(39,2),(3,4)]),cata([(3,4),(1,0),(39,2)]),cata([(1,3),(1,1),(1,5)]),cata([])]; print('   ',a); ok('undertaker picks the dearest plant, leftmost on a tie',a==[(39,2),(39,2),(1,1),None])
# balloon pairs
def spawn(t):
    m=M(); m.stubs={0x40ddc0:(8,lambda s,a:Z),0x40dc50:(4,lambda s,a:3)}; m.run(0x413056,0x41305e,[1],esi=t,edi=BD); return [(hex(a),x) for a,x in m.calls],m.u.reg_read(R['esp'])-0x30080000
ok('balloons come in pairs, others do not',spawn(16)==([('0x40ddc0',[16,1]),('0x40dc50',[16]),('0x40ddc0',[16,3])],4) and spawn(2)==([('0x40ddc0',[2,1])],4))
# grave robber
def rob(sun): m=M(); m.p(Z+4,BD); m.p(BD+0x5560,sun); m.run(0x524dca,0x524dd4,edi=Z,esi=PT); return m.gi(BD+0x5560),m.g(PT+0x134)
ok('grave robber takes 50 sun with the plant',rob(200)==(150,2) and rob(20)==(0,2))
# sun collects itself
def sun(t,age,got=0):
    m=M(); m.stubs={0x432060:(0,None),0x430ac0:(4,None),0x430e40:(0,None)}; m.p(PT+0x58,t); m.p(PT+0x4c,age); m.p(PT+0x50,got); m.run(0x43158b,0x4315a0,ebx=PT); return [c[0] for c in m.calls],m.u.reg_read(R['esp'])-0x30080000
ok('all three suns collect themselves after a second',all(sun(t,100)==([0x432060],0) and sun(t,99)==([0x430ac0],0) and sun(t,100,1)==([0x430e40],0) for t in(4,5,6))); ok('coins and seed packets wait for a click',all(sun(t,500)==([0x430ac0],0) for t in(1,2,3,7,16)))
# blood sunflower
m=M(); m.stubs={0x40cb10:(16,None),0x4679b0:(4,None)}; m.p(PT+0x40,300); m.p(PT+4,BD); n=[]
for i in range(4): m.run(0x45faf5,0x45fb64 if i==3 else 0x45fb22,eax=0x26,edi=PT); n.append([c[0] for c in m.calls])
ok('blood sunflower: 2 suns x4 then dies',[len(x) for x in n]==[2,2,2,3] and m.u.reg_read(R['esp'])==0x30080000)
# overheated pea
m=M(); m.stubs={0x45ef10:(8,lambda s,a:1)}; m.p(PT+0x24,0x1c); m.p(PT+0x5c,150); rates=[]
for i in range(11): m.p(PT+0x58,140); m.run(0x45f8e4,0x45f91c,eax=0x1c,esi=PT); rates.append((m.gi(PT+0x5c),m.gi(PT+0x58)))
print('   ',rates); ok('overheated pea speeds up then cools',rates[9][0]==50 and rates[10]==(150,1000))
# waves
def waves(img,L):
    m=M(img); random.seed(L); m.u.reg_write(UC_X86_REG_FPCW,0x37f)
    m.stubs={0x5af400:(0,lambda s,a:random.randrange(max(1,s.u.reg_read(R['eax']))))}
    m.p(0x6a9ec0,APP); m.p(APP+0x82c,USR); m.p(USR+0x24,L); m.p(BD+0x8c,APP); m.p(BD+0x5550,L); m.p(APP+0x768,BD); m.p(BD+0x160,PL)
    for t in range(33): m.u.mem_write(BD+0x54d4+t,bytes([m.run(0x40d660,RET,[RET],eax=t,edx=L)&1]))
    return m
if __name__=='__main__':
    allowed={L:[t for t in range(33) if waves(new,L).u.mem_read(BD+0x54d4+t,1)[0]] for L in range(1,51)}
    bad=[L for L,z in bo.LEVELS.items() if not set(z)<=set(allowed[L])]
    ok('every planned zombie can spawn on its level',not bad)
    for L in (3,6,12,21,31,41,49): print('   level',L,allowed[L])

    def gen(img,L):
        m=waves(img,L); m.run(0x4092e0,RET,[RET],edi=BD); n=m.gi(BD+0x5564); w=[]
        for i in range(n):
            r=[]
            for j in range(50):
                v=m.gi(BD+0x6b4+200*i+4*j)
                if v<0: break
                r.append(v)
            w.append(r)
        return w
    from collections import Counter
    val=lambda img,t:struct.unpack_from('<i',img,0x29da88+28*t)[0]
    for L in range(1,51):
        o,n=gen(old,L),gen(new,L); c=Counter(x for r in n for x in r); hp=lambda q:sum(map(len,q))
        bad={t for t in c}-set(allowed[L])-{1,20,24,23}-({25} if L==50 else set())
        assert not bad,(L,bad); assert all(len(r)<50 for r in n) and len(n)>0
        if L%5: assert set(bo.LEVELS[L])-{9,24}<=set(c),(L,'missing',set(bo.LEVELS[L])-set(c))
        if L in(1,2,3,4,5,6,7,8,9,10,12,19,21,29,33,39,41,49,50): print(f'   L{L}: waves {len(o)}->{len(n)}, zombies {hp(o)}->{hp(n)}',dict(sorted(c.items())))
    ok('waves generate on all 50 levels',True)
