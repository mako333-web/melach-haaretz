# App icon in the "game board" colours: sand land on the sea, coral roads, blue pin, yellow centre (same picture as the opening screen)
from PIL import Image, ImageDraw
import sys
out=sys.argv[1]
S=1024; k=S/120  # drawn on the opening screen's 120-unit grid
def P(*xy): return [v*k for v in xy]
im=Image.new('RGB',(S,S),'#8fd6ec'); d=ImageDraw.Draw(im)
# soft lighter sea in the middle
glow=Image.new('L',(S,S),0); ImageDraw.Draw(glow).ellipse(P(10,10,110,110),fill=255)
from PIL import ImageFilter
im.paste(Image.new('RGB',(S,S),'#b9e7f5'),(0,0),glow.filter(ImageFilter.GaussianBlur(120)))
d=ImageDraw.Draw(im)
c,r=60,44  # land circle, inside the iOS mask safe area
d.ellipse(P(c-r,c-r,c+r,c+r),fill='#fff6df',outline='#e1c98f',width=int(3*k))
d.line(P(19,74,60,64.5,101,71.5),fill='#ff8a5c',width=int(5.5*k),joint='curve')
d.line(P(53,103,58.5,66,65,17),fill='#ffae7f',width=int(4.5*k),joint='curve')
# pin: circle + point
cx,cy,pr=60,47,21
d.ellipse(P(cx-pr,cy-pr,cx+pr,cy+pr),fill='#2f5bff')
d.polygon([tuple(P(cx-18.6,cy+10)),tuple(P(cx+18.6,cy+10)),tuple(P(cx,cy+42))],fill='#2f5bff')
d.ellipse(P(cx-9.5,cy-9.5,cx+9.5,cy+9.5),fill='#fff')
d.ellipse(P(cx-4.5,cy-4.5,cx+4.5,cy+4.5),fill='#ffbf00')
for n,s in [('icon-512.png',512),('icon-192.png',192),('apple-touch-icon.png',180)]:
    im.resize((s,s),Image.LANCZOS).save(f'{out}/{n}')
