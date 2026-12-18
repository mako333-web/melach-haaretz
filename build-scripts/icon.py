from PIL import Image, ImageDraw
import sys
out=sys.argv[1]
S=1024
im=Image.new('RGB',(S,S),'#cfe6ef'); d=ImageDraw.Draw(im)
# cream land blob
d.ellipse((150,190,880,920),fill='#f6f1e4',outline='#e9dcc0',width=14)
# orange roads
d.line((180,640,520,520,860,600),fill='#f2a24a',width=26,joint='curve')
d.line((470,900,520,520,610,210),fill='#f2a24a',width=22,joint='curve')
# map pin
cx,cy,r=512,400,190
d.ellipse((cx-r,cy-r,cx+r,cy+r),fill='#e4572e')
d.polygon([(cx-165,cy+95),(cx+165,cy+95),(cx,cy+360)],fill='#e4572e')
d.ellipse((cx-75,cy-75,cx+75,cy+75),fill='#f6f1e4')
# amber crown dot
d.ellipse((cx-30,cy-30,cx+30,cy+30),fill='#f2a900')
for n,s in [('icon-512.png',512),('icon-192.png',192),('apple-touch-icon.png',180)]:
    im.resize((s,s),Image.LANCZOS).save(f'{out}/{n}')
