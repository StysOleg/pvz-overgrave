import sys,os,glob
from PIL import Image
from reanim import load
def get(n,d):
    for dd in((d,'mref') if d else('mref',)):
        m={os.path.basename(p).lower():p for p in glob.glob(dd+'/*')}
        k='selectorscreen_'+n.lower()
        if k+'.png' in m: return Image.open(m[k+'.png']).convert('RGBA')
        if k+'.jpg' in m:
            i=Image.open(m[k+'.jpg']).convert('RGB')
            a=m.get(k+'_.png') or {os.path.basename(p).lower():p for p in glob.glob('mref/*')}.get(k+'_.png'); i=i.convert('RGBA')
            if a: i.putalpha(Image.open(a).convert('L'))
            return i
def menu(d,f=40,skip=()):
    _,T=load('SelectorScreen'); im=Image.new('RGBA',(800,600))
    for nm,fr in T:
        (x,y,kx,ky,sx,sy,fl,a),g=fr[f]
        if nm.startswith('Cloud'):
            v=[i for i,q in enumerate(fr) if q[0][6]>=0]; (x,y,kx,ky,sx,sy,fl,a),g=fr[v[len(v)//3]]
        if fl<0 or not g or nm in skip: continue
        p=get(g.replace('IMAGE_REANIM_SELECTORSCREEN_',''),d)
        if p is None: continue
        if d and g.endswith('SCREEN_BG'): sx=sy=1
        if (sx,sy)!=(1,1): p=p.resize((max(1,round(p.width*sx)),max(1,round(p.height*sy))),Image.BICUBIC)
        if abs(kx)>1: p=p.rotate(-kx,expand=True,resample=Image.BICUBIC)
        t=Image.new('RGBA',im.size); t.paste(p,(round(x),round(y))); im.alpha_composite(t)
    return im.convert('RGB')
if __name__=='__main__': menu(sys.argv[1] if len(sys.argv)>1 else None,skip=('SelectorScreen_StartAdventure_shadow','SelectorScreen_StartAdventure_button')).save('menu.png')
