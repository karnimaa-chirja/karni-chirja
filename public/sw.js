const V = "kc-157078de9d", PG = "kc-pages", KEEP = "kc-keep", AWZ = "kc-awaz";
const CORE = ["/", "/offline/", "/manifest.webmanifest", "/icon-192.png", "/app.css?v=ddaba70f", "/app.js?v=ddaba70f", "/data.json?v=ddaba70f-a7da1d90", "/fonts/yatra.woff2", "/img/j/asli-karni-1-640x460-e90e2.webp", "/chirja/"], PAGES = ["/sahitya/isardas-ji/hariras/", "/sahitya/isardas-ji/deviyaan/", "/sahitya/mahadan-ji/isardas-aarti/", "/sahitya/mahadan-ji/isardas-vani/", "/jagran/"];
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
for (const k of await caches.keys()) if (![V, PG, KEEP, AWZ].includes(k)) await caches.delete(k);
await self.clients.claim();
const c = await caches.open(PG), ks = await c.keys();
for (const r of ks.slice(0, Math.max(0, ks.length - 120))) await c.delete(r); // पुराने देखे पेज, ताकि फ़ोन न भरे
const sd = self.navigator.connection && self.navigator.connection.saveData;
if (!sd) for (const u of PAGES) await one(c, u, { cache: "no-cache" });
})());
});
let AW = null;
const awPadho = () => caches.open(AWZ).then(c => c.keys()).then(k => { AW = new Set(k.map(r => { const u = new URL(r.url); return u.pathname + u.search; })); }).catch(() => { AW = new Set(); });
const awReady = awPadho();
self.addEventListener("message", e => { if (e.data && e.data.aw) e.waitUntil(awPadho()); });
async function awaz(r, k) {
await awReady; const m = AW.has(k) && await (await caches.open(AWZ)).match(k);
if (!m) return fetch(r);
const b = await m.blob(), n = b.size, R = /bytes=(\d+)-(\d*)/.exec(r.headers.get("range") || ""), H = { "Content-Type": m.headers.get("Content-Type") || "audio/webm", "Accept-Ranges": "bytes" };
if (!R) return new Response(b, { headers: { ...H, "Content-Length": String(n) } });
const a = +R[1], z = R[2] ? Math.min(+R[2], n - 1) : n - 1;
if (a >= n) return new Response("", { status: 416, headers: { "Content-Range": `bytes */${n}` } });
return new Response(b.slice(a, z + 1, H["Content-Type"]), { status: 206, headers: { ...H, "Content-Range": `bytes ${a}-${z}/${n}`, "Content-Length": String(z - a + 1) } });
}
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
return net.catch(async () => (await caches.match("/offline/")) || (await caches.match("/")) || Response.error());
}
self.addEventListener("fetch", e => {
const r = e.request; if (r.method !== "GET") return;
const u = new URL(r.url); if (u.origin !== location.origin) return;
if (u.pathname.startsWith("/audio/")) { const k = u.pathname + u.search; if (!AW || AW.has(k)) e.respondWith(awaz(r, k)); return; }
if (u.pathname === "/version.json" || r.headers.has("range")) return;
if (r.mode === "navigate") { if (!/\.[a-z0-9]+$/i.test(u.pathname)) e.respondWith(page(e, r, u)); return; }
if (/\.pdf$/.test(u.pathname)) { e.respondWith(caches.match(r, { ignoreSearch: true }).then(m => m || fetch(r))); return; }
e.respondWith(caches.match(r).then(m => m || fetch(r).then(res => {
if (res.ok && !res.redirected) { const c = res.clone(); e.waitUntil(caches.open(V).then(x => x.put(r, c)).catch(() => {})); }
return res;
}).catch(async x => (await caches.match(r, { ignoreSearch: true })) || Promise.reject(x))));
});
