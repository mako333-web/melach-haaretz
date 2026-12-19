const C='melach-b3e71cc2';
const CORE=['./','index.html','manifest.webmanifest','apple-touch-icon.png','icon-192.png','icon-512.png','fb.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;
 const u=new URL(r.url);
 if(u.origin!==location.origin&&!/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname))return;
 if(u.origin===location.origin&&r.mode==='navigate'){ // network first, so updates arrive; the saved copy after 2.5 s or when offline
  e.respondWith(new Promise(ok=>{let d=0;const give=x=>{if(!d&&x){d=1;ok(x)}};
   const t=setTimeout(()=>caches.match('index.html').then(give),2500);
   fetch(r).then(res=>{clearTimeout(t);if(res.ok){const cp=res.clone();caches.open(C).then(c=>c.put('index.html',cp))}give(res)})
    .catch(()=>{clearTimeout(t);caches.match('index.html').then(h=>give(h||Response.error()))})}));return}
 // fonts and files: cache first
 e.respondWith(caches.match(r).then(hit=>hit||fetch(r).then(res=>{if(res.ok||res.type==='opaque'){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}return res})))});
