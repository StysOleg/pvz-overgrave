"""Drive the real game for testing: read/write its memory, click, take pictures."""
import subprocess,struct,time,os
os.environ['DISPLAY']=':77'
class G:
    def __init__(s):
        for p in os.listdir('/proc'):
            if p.isdigit():
                try: c=open(f'/proc/{p}/comm').read()
                except OSError: continue
                if c.startswith('PvZ Overgrave'): s.pid=int(p); break
        s.m=open(f'/proc/{s.pid}/mem','r+b',0)
        w=subprocess.run("xdotool search --name 'Plants'",shell=True,capture_output=True,text=True).stdout.split(); s.w=w[-1] if w else None
        g=subprocess.run(f'xdotool getwindowgeometry --shell {s.w}',shell=True,capture_output=True,text=True).stdout
        d=dict(l.split('=') for l in g.split()) if g else {'X':112,'Y':84}; s.x,s.y=int(d['X']),int(d['Y'])
    def r(s,a,n=4): s.m.seek(a); return s.m.read(n)
    def i(s,a): return struct.unpack('<i',s.r(a))[0]
    def u(s,a): return struct.unpack('<I',s.r(a))[0]
    def f(s,a): return struct.unpack('<f',s.r(a))[0]
    def w_(s,a,v): s.m.seek(a); s.m.write(struct.pack('<i',v) if isinstance(v,int) else v)
    @property
    def app(s): return s.u(0x6a9ec0)
    @property
    def board(s): return s.u(s.app+0x768)
    @property
    def user(s): return s.u(s.app+0x82c)
    def click(s,x,y,t=.4): subprocess.run(f'xdotool mousemove {s.x+x} {s.y+y} sleep 0.08 mousedown 1 sleep 0.06 mouseup 1',shell=True); time.sleep(t)
    def key(s,k,t=.3): subprocess.run(f'xdotool key {k}',shell=True); time.sleep(t)
    def shot(s,f): subprocess.run(f'import -window root -crop 800x600+{s.x}+{s.y} +repage {f}',shell=True)
    def speed(s,ms): s.w_(s.app+0x454,ms)
    def zombies(s):
        b=s.board; a=s.u(b+0x90); n=s.i(b+0x94); o=[]
        for k in range(n):
            z=a+0x15c*k
            if s.u(z+0x158)&0xffff0000 and not s.r(z+0xec,1)[0]: o.append(dict(a=z,t=s.i(z+0x24),row=s.i(z+0x1c),x=round(s.f(z+0x2c)),ph=s.i(z+0x28),hp=s.i(z+0xc8),arm=s.i(z+0xd0),sh=s.i(z+0xdc)))
        return o
    def plants(s):
        b=s.board; a=s.u(b+0xac); n=s.i(b+0xb0); o=[]
        for k in range(n):
            p=a+0x14c*k
            if s.u(p+0x148)&0xffff0000 and not s.r(p+0x141,1)[0]: o.append(dict(a=p,t=s.i(p+0x24),row=s.i(p+0x1c),col=s.i(p+0x28),hp=s.i(p+0x40)))
        return o
