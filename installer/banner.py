"""Draws the installer banner. Usage: python3 banner.py GrenzeGotisch.ttf Rubik.ttf"""
import cairosvg,io,random,sys
from PIL import Image,ImageDraw,ImageFont
W,H=620,150; random.seed(4)
def g(x,y,s,c='#8d90a6'): return f'<g transform="translate({x} {y}) scale({s})"><path d="M-17 30V0C-17 -23 17 -23 17 0V30Z" fill="{c}" stroke="#14160f" stroke-width="2.4"/><path d="M-6 0L-2 -5L1 2L6 -4" fill="none" stroke="#14160f" stroke-width="1.8"/></g>'
st=''.join(f'<circle cx="{random.randint(0,W)}" cy="{random.randint(0,80)}" r="{random.choice((.7,1,1.3))}" fill="#e9dfbe" opacity=".8"/>' for _ in range(46))
gr=''.join(f'<path d="M{x-4} 152L{x+random.randint(-4,4)} {random.randint(122,134)}L{x+4} 152Z" fill="{random.choice(("#39541f","#466628","#2f471a"))}"/>' for x in range(0,W+6,4))
leaf='<g transform="translate(529 106)"><path d="M0 34V4" stroke="#14160f" stroke-width="8" stroke-linecap="round"/><path d="M0 34V4" stroke="#a6e03a" stroke-width="4.4" stroke-linecap="round"/><path d="M0 7C-11 7 -17 0 -17 -9C-6 -9 0 -3 0 7ZM0 7C11 7 17 0 17 -9C6 -9 0 -3 0 7Z" fill="#a6e03a" stroke="#14160f" stroke-width="2.4" stroke-linejoin="round"/></g>'
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><defs><linearGradient id="a" x2="0" y2="1"><stop stop-color="#1d1530"/><stop offset=".6" stop-color="#4a2f5e"/><stop offset="1" stop-color="#b9634f"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#a)"/>{st}<circle cx="545" cy="42" r="25" fill="#f0e6c4"/><circle cx="537" cy="36" r="4.5" fill="#d8cca0"/><circle cx="553" cy="51" r="3.4" fill="#d8cca0"/>{g(470,112,1.25)}{g(588,118,.95,"#7d8096")}{g(414,122,.8,"#7d8096")}{leaf}{gr}</svg>'
i=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=W*2))).convert('RGB'); d=ImageDraw.Draw(i)
f=ImageFont.truetype(sys.argv[1],128); r=ImageFont.truetype(sys.argv[2],30)
try: f.set_variation_by_axes([800]); r.set_variation_by_axes([600])
except Exception: pass
d.text((48,-4),'Overgrave',font=f,fill='#e9dfbe',stroke_width=7,stroke_fill='#14160f'); d.text((52,178),'Plants vs. Zombies mod by Sunless Team',font=r,fill='#e9dfbe',stroke_width=3,stroke_fill='#1d1530')
i.resize((W,H),Image.LANCZOS).save('banner.bmp')
