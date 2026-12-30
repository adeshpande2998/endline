const V="endline-v3.24a";const FILES=["./","./index.html","./manifest.webmanifest","./icon-192.png","./icon-512.png"];
/* install: "reload" so the new cache never takes the browser's 10-minute HTTP-cached (stale) copy of the page */
self.addEventListener("install",e=>{e.waitUntil(caches.open(V).then(c=>Promise.all(FILES.map(f=>fetch(f,{cache:"reload"}).then(r=>{if(!r.ok)throw new Error(f);return c.put(f,r)})))).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V&&x!==V+"-media").map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
/* voice notes and photos (media/): stale-while-revalidate, and byte ranges are answered from the cache (Safari asks for them when playing audio) */
async function media(e){
  const req=e.request,url=req.url.split("#")[0],c=await caches.open(V+"-media");
  let r=await c.match(url);
  const refresh=fetch(url).then(n=>{if(n.ok&&n.status===200)return c.put(url,n.clone()).then(()=>n);return n}).catch(()=>null);
  if(!r){const n=await refresh;if(!n||!n.ok)return n||new Response("",{status:504});r=await c.match(url)||n}
  else e.waitUntil(refresh);
  const rg=req.headers.get("range");
  if(rg){const m=/bytes=(\d*)-(\d*)/.exec(rg),b=await r.clone().blob(),st=m&&m[1]?+m[1]:0,en=m&&m[2]?Math.min(+m[2],b.size-1):b.size-1;
    return new Response(b.slice(st,en+1),{status:206,headers:{"Content-Type":r.headers.get("Content-Type")||"audio/mpeg","Content-Range":"bytes "+st+"-"+en+"/"+b.size,"Content-Length":String(en-st+1)}})}
  return r;
}
self.addEventListener("fetch",e=>{const u=new URL(e.request.url);if(u.origin!==location.origin||e.request.method!=="GET")return;
 if(u.pathname.indexOf("/media/")>=0){e.respondWith(media(e));return}
 e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)))});
