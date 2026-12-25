/* करणी माँ की चिरजाएँ — बिना नेट चलाने वाला काम (v43). __V__, __CORE__, __PAGES__ build.py भरता है।
   CORE  = रूप, कोड, 65 चिरजाओं के बोल, /offline/ — पहली बार साइट खुलते ही फ़ोन में
   PAGES = हरिरस, देवियांण, आरती, वांणी + जो पेज देखे गए
   kc-pack = "पूरी साइट फ़ोन में रखें" (v73): /pack/*.bin, हर बंडल में सैकड़ों पेज; पेज यहीं बनता है
   kc-chitra = जो चित्र एक बार दिखे; kc-awaz = "आवाज़ फ़ोन में रखें" दबाने पर (नए संस्करण में भी नहीं मिटते) */
const V = "__V__", PG = "kc-pages", KEEP = "kc-keep", AWZ = "kc-awaz", PCK = "kc-pack", CHI = "kc-chitra";
const CORE = __CORE__, PAGES = __PAGES__;
const one = (c, u, o) => fetch(new Request(u, o)).then(r => { if (r.ok && !r.redirected) return c.put(u, r); }).catch(() => {});
self.addEventListener("install", e => {
  e.waitUntil((async () => {
    const c = await caches.open(V);
    await Promise.all(CORE.map(u => one(c, u)));
    await self.skipWaiting();
  })());
});
self.addEventListener("activate", e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (![V, PG, KEEP, AWZ, PCK, CHI].includes(k)) await caches.delete(k);
    await self.clients.claim();
    const c = await caches.open(PG), ks = await c.keys();
    for (const r of ks.slice(0, Math.max(0, ks.length - 120))) await c.delete(r); // पुराने देखे पेज, ताकि फ़ोन न भरे
    const ci = await caches.open(CHI), kc = await ci.keys(); for (const r of kc.slice(0, Math.max(0, kc.length - 700))) await ci.delete(r);
    const sd = self.navigator.connection && self.navigator.connection.saveData;
    if (!sd) for (const u of PAGES) await one(c, u, { cache: "no-cache" });
  })());
});
// फ़ोन में रखी आवाज़: प्लेयर जितना टुकड़ा माँगे उतना (Range) फ़ोन से; न रखी हो तो सीधे नेट से, बीच में नहीं आते
let AW = null;
const awPadho = () => caches.open(AWZ).then(c => c.keys()).then(k => { AW = new Set(k.map(r => { const u = new URL(r.url); return u.pathname + u.search; })); }).catch(() => { AW = new Set(); });
const awReady = awPadho();
self.addEventListener("message", e => { if (e.data && e.data.aw) e.waitUntil(awPadho()); if (e.data && e.data.pk) { PK = PKL = null; } });
async function awaz(r, k) {
  await awReady; const m = AW.has(k) && await (await caches.open(AWZ)).match(k);
  if (!m) return fetch(r);
  const b = await m.blob(), n = b.size, R = /bytes=(\d+)-(\d*)/.exec(r.headers.get("range") || ""), H = { "Content-Type": m.headers.get("Content-Type") || "audio/webm", "Accept-Ranges": "bytes" };
  if (!R) return new Response(b, { headers: { ...H, "Content-Length": String(n) } });
  const a = +R[1], z = R[2] ? Math.min(+R[2], n - 1) : n - 1;
  if (a >= n) return new Response("", { status: 416, headers: { "Content-Range": `bytes */${n}` } });
  return new Response(b.slice(a, z + 1, H["Content-Type"]), { status: 206, headers: { ...H, "Content-Range": `bytes ${a}-${z}/${n}`, "Content-Length": String(z - a + 1) } });
}
// v73: फ़ोन में रखी पूरी साइट. suchi.json बताती है कौन-सा पता किस बंडल में; बंडल = gzip [[पता, शीर्षक, पेज का अंदर]]
let PK = null, PKL = null;
async function pkRow(p) {
  if (!self.DecompressionStream) return null;
  const c = await caches.open(PCK);
  if (!PK) { const s = await c.match("/pack/suchi.json"), M = {}; if (s) (await s.json()).p.forEach(x => x[2].forEach(u => { M[u] = x[0]; })); PK = M; }
  const f = PK[p]; if (!f) return null;
  if (!PKL || PKL[0] !== f) { const r = await c.match("/pack/" + f); if (!r) return null; PKL = [f, new Map(JSON.parse(await new Response(r.body.pipeThrough(new DecompressionStream("gzip"))).text()).map(x => [x[0], x]))]; }
  return PKL[1].get(p) || null;
}
async function packPage(u) {
  const x = await pkRow(u.pathname.endsWith("/") ? u.pathname : u.pathname + "/").catch(() => null), o = x && await caches.match("/offline/"); if (!o) return null;
  const s = await o.text(), a = s.indexOf('<div id="app">') + 14, b = s.lastIndexOf('<nav class="tabbar'), t = x[1].replace(/&/g, "&amp;").replace(/</g, "&lt;");
  return new Response((s.slice(0, a) + x[2] + "</div>" + s.slice(b)).replace(/<title>[^<]*<\/title>/, () => "<title>" + t + "</title>"), { headers: { "Content-Type": "text/html; charset=utf-8" } });
}
const packFile = async p => { const x = await pkRow(p).catch(() => null); return x && new Response(x[2], { headers: { "Content-Type": "application/json; charset=utf-8" } }); };
const wait = ms => new Promise(r => setTimeout(r, ms));
async function page(e, r, u) {
  const hit = (await caches.match(r, { ignoreSearch: true })) || (u.pathname.endsWith("/") ? null : await caches.match(u.pathname + "/", { ignoreSearch: true }));
  const net = fetch(r.url, { cache: "no-cache", credentials: "same-origin" }).then(res => {
    if (res.redirected) return Response.redirect(res.url, 302); // /c/6 → /c/6/ : पुराने पते भी खुलें
    if (res.ok) { const c = res.clone(); e.waitUntil(caches.open(PG).then(x => x.put(u.pathname, c)).catch(() => {})); }
    return res;
  });
  if (hit) { // कमज़ोर नेट: 3.5 सेकंड में न आए तो सेव की हुई प्रति
    net.catch(() => {});
    return Promise.race([net.catch(() => hit), wait(3500).then(() => hit)]);
  }
  const res = net.catch(async () => (await packPage(u)) || (await caches.match("/offline/")) || (await caches.match("/")) || Response.error());
  return Promise.race([res, wait(3500).then(() => packPage(u)).then(x => x || res)]);
}
self.addEventListener("fetch", e => {
  const r = e.request; if (r.method !== "GET") return;
  const u = new URL(r.url); if (u.origin !== location.origin) return;
  if (u.pathname.startsWith("/audio/")) { const k = u.pathname + u.search; if (!AW || AW.has(k)) e.respondWith(awaz(r, k)); return; }
  if (u.pathname === "/version.json" || u.pathname.startsWith("/pack/") || /-b\.webp$/.test(u.pathname) || r.headers.has("range")) return; // -b = पूरे नाप का चित्र, फ़ोन में नहीं रखते
  if (r.mode === "navigate") { if (!/\.[a-z0-9]+$/i.test(u.pathname)) e.respondWith(page(e, r, u)); return; }
  if (/\.pdf$/.test(u.pathname)) { e.respondWith(caches.match(r, { ignoreSearch: true }).then(m => m || fetch(r))); return; }
  e.respondWith(caches.match(r).then(m => m || fetch(r).then(res => {
    if (res.ok && !res.redirected) { const c = res.clone(); e.waitUntil(caches.open(u.pathname.startsWith("/img/") ? CHI : V).then(x => x.put(r, c)).catch(() => {})); }
    return res;
  }).catch(async x => (await caches.match(r, { ignoreSearch: true })) || (await packFile(u.pathname)) || Promise.reject(x))));
});
