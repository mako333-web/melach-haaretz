import sys,hashlib
src,out=sys.argv[1],sys.argv[2]
s=open(src,encoding='utf-8').read()
head='''<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="מלח הארץ">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="theme-color" content="#cfe6ef">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="icon" type="image/png" href="icon-192.png">'''
old='<meta name="viewport" content="width=device-width, initial-scale=1">'
assert s.count(old)==1; s=s.replace(old,head)
reg='''<script>if('serviceWorker' in navigator&&isSecureContext){addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))}</script>
</body>'''
assert s.count('</body>')==1; s=s.replace('</body>',reg)
open(out+'/index.html','w',encoding='utf-8').write(s)
ver=hashlib.sha1(s.encode()).hexdigest()[:8]
open(out+'/sw.js','w').write('''const C='melach-%s';
const CORE=['./','index.html','manifest.webmanifest','apple-touch-icon.png','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;
 const u=new URL(r.url);
 if(u.origin===location.origin&&r.mode==='navigate'){ // network first, so updates arrive; cache when offline
  e.respondWith(fetch(r).then(res=>{const cp=res.clone();caches.open(C).then(c=>c.put('index.html',cp));return res}).catch(()=>caches.match('index.html')));return}
 // fonts and files: cache first
 e.respondWith(caches.match(r).then(hit=>hit||fetch(r).then(res=>{if(res.ok||res.type==='opaque'){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}return res})))});
'''%ver)
open(out+'/manifest.webmanifest','w',encoding='utf-8').write('''{
 "name":"מלח הארץ","short_name":"מלח הארץ","lang":"he","dir":"rtl",
 "start_url":"./","scope":"./","display":"standalone","orientation":"portrait",
 "background_color":"#cfe6ef","theme_color":"#cfe6ef",
 "icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}]
}''')
