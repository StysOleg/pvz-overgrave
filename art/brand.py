import glob,os
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
def ttf(p,o):
    f=TTFont(glob.glob(p,recursive=True)[0]); f.flavor=None; f.save(o)
ttf('f/**/grenze-gotisch-latin-800-normal.woff2','gg.ttf'); ttf('f/**/rubik-latin-800-normal.woff2','rb.ttf')
U=__import__('os').environ['PVZ_DIR']+'/images/'; os.makedirs('img',exist_ok=True)
i=Image.open(U+'PopCap_Logo.jpg').convert('RGB'); d=ImageDraw.Draw(i)
d.text((150,272),'Overgrave',font=ImageFont.truetype('gg.ttf',27),fill='#f1ecd0',anchor='mm'); d.text((150,291),'mod by Sunless Team',font=ImageFont.truetype('rb.ttf',12),fill='#ffd84a',anchor='mm')
i.save('img/PopCap_Logo.jpg',quality=95)
t=Image.open(U+'titlescreen.jpg').convert('RGB'); d=ImageDraw.Draw(t)
d.text((285,172),'Overgrave',font=ImageFont.truetype('gg.ttf',74),fill='#f1ecd0',anchor='mm',stroke_width=6,stroke_fill='#14180f')
d.text((285,218),'mod by Sunless Team',font=ImageFont.truetype('rb.ttf',19),fill='#ffd84a',anchor='mm',stroke_width=3,stroke_fill='#14180f')
t.save('img/titlescreen.jpg',quality=95)
v=t.copy(); v.paste(Image.open(U+'PvZ_Logo.jpg').convert('RGB'),(50,20),Image.open(U+'PvZ_Logo_.png').convert('L'))
o=Image.new('RGB',(1420,600)); o.paste(i.resize((600,600)),(0,0)); o.paste(v,(620,0)); o.save('brand.png')
