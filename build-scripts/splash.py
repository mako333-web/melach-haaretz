"""Opening screen for the iPhone app.

Usage: python splash.py <app folder>
Adds to <app folder>/index.html (again safe to run twice):
  * an in-page splash that is painted first and fades out once the game is ready,
    so the half-built page is never seen while the big file loads;
  * apple-touch-startup-image links, so iOS shows the same picture instead of a
    blank screen while it opens the app.
Writes the startup PNGs to <app folder>/splash/ (needs Playwright + Chromium).
"""
import sys, os, re, base64, json, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = base64.b64encode(open(os.path.join(HERE, 'splash-title.woff2'), 'rb').read()).decode()

# iPhones in portrait: CSS width, height, pixel ratio
DEVICES = [
    (440, 956, 3),  # 16/17 Pro Max
    (402, 874, 3),  # 16/17 Pro, 17
    (420, 912, 3),  # Air
    (430, 932, 3),  # 14 Pro Max, 15 Plus/Pro Max, 16 Plus
    (393, 852, 3),  # 14 Pro, 15, 15 Pro, 16, 16e
    (428, 926, 3),  # 12/13 Pro Max, 14 Plus
    (390, 844, 3),  # 12, 13, 14, 12/13 Pro
    (375, 812, 3),  # X, XS, 11 Pro, 12/13 mini
    (414, 896, 3),  # XS Max, 11 Pro Max
    (414, 896, 2),  # XR, 11
    (414, 736, 3),  # 6+/7+/8 Plus
    (375, 667, 2),  # 6/7/8, SE 2/3
    (320, 568, 2),  # SE 1
]

CSS = '''@font-face{font-family:"Melach Title";src:url(data:font/woff2;base64,%s) format("woff2");font-display:block}
#splash{position:fixed;inset:0;z-index:2147483000;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:0;padding:env(safe-area-inset-top) 24px env(safe-area-inset-bottom);background:radial-gradient(120%% 80%% at 50%% 42%%,#c9eef9 0%%,#a6e0f1 45%%,#8fd6ec 100%%);color:#16213e;text-align:center;transition:opacity .4s ease,visibility 0s .4s;-webkit-user-select:none;user-select:none}
#splash.out{opacity:0;visibility:hidden}
#splash .spB{width:148px;height:148px;filter:drop-shadow(0 10px 18px rgba(22,33,62,.16))}
#splash .spPin{transform-origin:60px 92px;animation:spDrop .7s cubic-bezier(.3,1.5,.5,1) both .1s}
#splash h2{margin:22px 0 0;font:400 46px/1.1 "Melach Title","Secular One",Rubik,system-ui,sans-serif;letter-spacing:.5px}
#splash p{margin:8px 0 0;font:500 16px/1.4 Heebo,Rubik,system-ui,sans-serif;color:#3d4a6b}
#splash .spBar{position:relative;width:116px;height:5px;margin-top:34px;border-radius:9px;background:rgba(22,33,62,.12);overflow:hidden}
#splash .spBar i{position:absolute;top:0;bottom:0;width:40%%;border-radius:9px;background:#2f5bff;animation:spRun 1.15s ease-in-out infinite}
#splash.still .spBar{visibility:hidden}
#splash.out .spPin{transform:translateY(-6px);transition:transform .4s ease}
@keyframes spDrop{0%%{transform:translateY(-34px) scale(.9);opacity:0}100%%{transform:none;opacity:1}}
@keyframes spRun{0%%{right:-40%%}100%%{right:100%%}}
@media (prefers-reduced-motion:reduce){#splash .spPin,#splash .spBar i{animation:none}#splash .spBar i{right:30%%}}''' % FONT

BADGE = '''<svg class="spB" viewBox="0 0 120 120" aria-hidden="true">
<circle cx="60" cy="60" r="54" fill="#fff6df" stroke="#e1c98f" stroke-width="3"/>
<path d="M9 74 60 62l50 9" fill="none" stroke="#ff8a5c" stroke-width="5.5" stroke-linecap="round"/>
<path d="M50 113 58 64 67 7" fill="none" stroke="#ffae7f" stroke-width="4.5" stroke-linecap="round"/>
<g class="spPin"><ellipse cx="60" cy="93" rx="11" ry="3.2" fill="#16213e" opacity=".18"/>
<path d="M60 92C51 78 37 64 37 47a23 23 0 0 1 46 0c0 17-14 31-23 45z" fill="#2f5bff"/>
<circle cx="60" cy="47" r="10.5" fill="#fff"/><circle cx="60" cy="47" r="5" fill="#ffbf00"/></g>
</svg>'''

DIV = ('<div id="splash" aria-hidden="true">' + BADGE +
       '<h2>מלח הארץ</h2><p>כובשים את הארץ, יישוב אחרי יישוב</p><div class="spBar"><i></i></div></div>')

# fade out once the page (and its fonts, for up to 1.2 s more) is ready; never stay longer than 15 s
JS = '''<script>(function(){var s=document.getElementById('splash'),d=0;function go(){if(d)return;d=1;s.classList.add('out');setTimeout(function(){s.remove()},450)}
addEventListener('load',function(){var f=document.fonts&&document.fonts.ready;Promise.race([f||0,new Promise(function(r){setTimeout(r,1200)})]).then(function(){requestAnimationFrame(function(){requestAnimationFrame(go)})})});setTimeout(go,15000)})();</script>'''

S0, S1 = '<!--SPLASH-->', '<!--/SPLASH-->'
H0, H1 = '<!--SPLASH-HEAD-->', '<!--/SPLASH-HEAD-->'


def links():
    out = []
    for w, h, r in DEVICES:
        out.append('<link rel="apple-touch-startup-image" media="(device-width: %dpx) and (device-height: %dpx) and (-webkit-device-pixel-ratio: %d) and (orientation: portrait)" href="splash/%dx%d.png">'
                   % (w, h, r, w * r, h * r))
    return '\n'.join(out)


def strip(s, a, b):
    return re.sub(re.escape(a) + '.*?' + re.escape(b) + r'\n?', '', s, flags=re.S)


def inject(path):
    s = open(path, encoding='utf-8').read()
    s = strip(strip(s, S0, S1), H0, H1)
    head = H0 + '\n' + links() + '\n<style>' + CSS + '</style>\n' + H1 + '\n'
    i = s.index('<link rel="manifest"')  # early in <head>, before the big stylesheet
    s = s[:i] + head + s[i:]
    assert s.count('<body>') == 1
    s = s.replace('<body>', '<body>\n' + S0 + DIV + JS + S1, 1)
    open(path, 'w', encoding='utf-8').write(s)


def images(folder):
    os.makedirs(os.path.join(folder, 'splash'), exist_ok=True)
    page = ('<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8"><style>' + CSS +
            '#splash *{animation:none!important}</style></head><body style="margin:0">' +
            DIV.replace('id="splash"', 'id="splash" class="still"') + '</body></html>')
    tmp = tempfile.mkdtemp()
    open(os.path.join(tmp, 'p.html'), 'w', encoding='utf-8').write(page)
    js = '''const {chromium}=require('playwright');const [page,out,devs]=process.argv.slice(2);
(async()=>{const b=await chromium.launch();for(const [w,h,r] of JSON.parse(devs)){
const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:r});await p.goto('file://'+page);
await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:out+'/'+(w*r)+'x'+(h*r)+'.png'});await p.close()}
await b.close()})();'''
    open(os.path.join(tmp, 'shot.js'), 'w').write(js)
    subprocess.run(['node', os.path.join(tmp, 'shot.js'), os.path.join(tmp, 'p.html'),
                    os.path.abspath(os.path.join(folder, 'splash')), json.dumps(DEVICES)], check=True)
    from PIL import Image  # 256 colours with dithering: ~0.3 MB a picture instead of ~2 MB
    for w, h, r in DEVICES:
        f = os.path.join(folder, 'splash', '%dx%d.png' % (w * r, h * r))
        Image.open(f).convert('RGB').quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(f)


if __name__ == '__main__':
    folder = sys.argv[1]
    inject(os.path.join(folder, 'index.html'))
    images(folder)
