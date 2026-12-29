/* करणी माँ की चिरजाएँ — बिना नेट चलाने वाला काम (v43, v74). __V__, __CORE__, __JV__, __GHAR__ build.py भरता है।
   CORE  = रूप, कोड, सब चिरजाओं के बोल, /offline/ — जो 15 सेकंड रुके या दोबारा आए, उसके फ़ोन में (app.js swChalu)
   v140: "पूरी साइट फ़ोन में रखें" बंद; पुराना kc-pack भंडार activate में मिटता है
   kc-chitra = जो चित्र एक बार दिखे; kc-awaz = "आवाज़ फ़ोन में रखें" दबाने पर (नए संस्करण में भी नहीं मिटते)
   v74: हमारे बदलाव पर वही चीज़ उतरे जो सचमुच बदली. चित्र और PDF पहले GitHub वाली प्रति से (Firebase का महीने का 10 GB बचे).
        Firebase से गलती आए (लिमिट पार, सर्वर ठप) तो क्रम: फ़ोन की प्रति → GitHub की प्रति */
const V = "__V__", PG = "kc-pages", KEEP = "kc-keep", AWZ = "kc-awaz", CHI = "kc-chitra";
const CORE = __CORE__, JV = __JV__, GHR = "__GHAR__";
const HAD = 40; // v140: फ़ोन में सिर्फ़ आख़िरी 40 खोले हुए पेज; पूरी साइट कभी नहीं
const chhaanto = async c => { const k = await c.keys(); for (const r of k.slice(0, Math.max(0, k.length - HAD))) await c.delete(r); };
const PURANA = k => /^kc-[0-9a-f]{10}$/.test(k) && k !== V; // पिछले संस्करण का भंडार
const one = (c, u, o) => fetch(new Request(u, o)).then(r => { if (r.ok && !r.redirected) return c.put(u, r); }).catch(() => {});
const mohar = p => JV[p] || JV[p.replace(/[^/]*$/, "")]; // इस फ़ाइल या इसके फ़ोल्डर की आज की मुहर

/* v159: Firebase की बचत. भारी चीज़ (सब चिरजाओं के बोल, माँ का चित्र) पहले फ़ोन की अपनी याद से, फिर GitHub वाली प्रति से (मुहर मिलाकर), तब Firebase से */
const lao = async (c, u) => {
  const x = new URL(u, location.origin);
  if (/^\/(data\.json|img\/)/.test(x.pathname)) {
    const m = await fetch(u, { cache: "only-if-cached", mode: "same-origin" }).catch(() => null) ; if (m && m.ok) return c.put(u, m);
    const g = await dusra(x.pathname, 7000, x.searchParams.get("v")).catch(() => null); if (g) return c.put(u, g);
  }
  return one(c, u);
};

/* ---------- दूसरा घर: GitHub Pages पर इसी साइट की प्रति ---------- */
let GH = null; // app.js दिन में एक बार देखकर बताता है कि वहाँ पहुँच है या नहीं
const ghPadho = async () => { if (GH === null) { const m = await (await caches.open(KEEP)).match("/__gh"); GH = !!m && (await m.text()) === "1"; } return GH; };
const chhap = async b => [...new Uint8Array(await crypto.subtle.digest("SHA-1", await b.arrayBuffer())).slice(0, 4)].map(x => x.toString(16).padStart(2, "0")).join("");
const dusra = (p, ms, v) => new Promise((ok, no) => { // वहाँ की फ़ाइल; न मिले तो मना (404), मुहर v से अलग निकले यानी वह प्रति पुरानी है तो मना (409), अटके या पहुँच न हो तो मना (0)
  if (!GHR || navigator.onLine === false) return no(0);
  const t = setTimeout(() => no(0), ms || 5000);
  fetch(GHR + p, { mode: "cors", credentials: "omit" }).then(async r => {
    if (!r.ok) return no(r.status); const b = await r.blob(); if (v && await chhap(b) !== v) return no(409);
    clearTimeout(t); ok(new Response(b, { headers: { "Content-Type": r.headers.get("Content-Type") || "application/octet-stream" } }));
  }).catch(() => no(0));
});
const ghLikho = x => { GH = x; return caches.open(KEEP).then(c => c.put("/__gh", new Response(x ? "1" : ""))); };
const ghBand = async () => { if (!GH) return; await ghLikho(false); for (const c of await self.clients.matchAll()) c.postMessage({ gh: 0 }); }; // वहाँ अटका: कुछ घंटे सब अपनी जगह से (app.js दोबारा देखेगा)
const hamara = async r => r.ok || (r.status === 404 && (await r.clone().text()).includes('id="app"')); // हमारी अपनी साइट का जवाब ("पेज नहीं मिला" समेत), या Firebase की गलती?

self.addEventListener("install", e => {
  e.waitUntil((async () => {
    const c = await caches.open(V), P = [];
    for (const k of await caches.keys()) if (PURANA(k)) P.push(await caches.open(k));
    for (const o of P) for (const r of await o.keys()) { // जो पहले से फ़ोन में है और बदला नहीं, वह वहीं से
      const u = new URL(r.url), q = u.pathname + u.search;
      if (u.search && (CORE.includes(q) || u.pathname.startsWith("/samay/") || (mohar(u.pathname) && u.search === "?v=" + mohar(u.pathname)))) { const m = await o.match(r); if (m && !(await c.match(q))) await c.put(q, m); }
    }
    await Promise.all(CORE.map(async u => {
      if (u.includes("?") && await c.match(u)) return;
      await lao(c, u);
      if (!(await c.match(u))) for (const o of P) { const m = await o.match(u); if (m) { await c.put(u, m); break; } } // अभी नहीं उतरा तो पुरानी प्रति ही सही
    }));
    await self.skipWaiting();
  })());
});
self.addEventListener("activate", e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (![V, PG, KEEP, AWZ, CHI].includes(k)) await caches.delete(k);
    await self.clients.claim();
    const c = await caches.open(PG), ks = await c.keys();
    for (const r of ks.slice(0, Math.max(0, ks.length - HAD))) await c.delete(r); // पुराने देखे पेज, ताकि फ़ोन न भरे
    const ci = await caches.open(CHI), kc = await ci.keys(); for (const r of kc.slice(0, Math.max(0, kc.length - 700))) await ci.delete(r);
  })());
});
self.addEventListener("message", e => {
  const d = e.data || {};
  if (d.aw) e.waitUntil(awPadho());
  if (d.gh !== undefined) e.waitUntil(ghLikho(!!d.gh));
});

// फ़ोन में रखी आवाज़: प्लेयर जितना टुकड़ा माँगे उतना (Range) फ़ोन से; न रखी हो तो सीधे नेट से, बीच में नहीं आते
let AW = null;
const awPadho = () => caches.open(AWZ).then(c => c.keys()).then(k => { AW = new Set(k.map(r => { const u = new URL(r.url); return u.pathname + u.search; })); }).catch(() => { AW = new Set(); });
const awReady = awPadho();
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
async function page(e, r, u) { // पेज: नेट से ताज़ा, नहीं तो फ़ोन से, नहीं तो GitHub से
  const pata = u.pathname.endsWith("/") ? u.pathname : u.pathname + "/";
  const hit = (await caches.match(r, { ignoreSearch: true })) || (pata === u.pathname ? null : await caches.match(pata, { ignoreSearch: true }));
  const bacha = async () => (hit && hit.clone()) || (await dusra(pata).catch(() => null));
  const net = fetch(r.url, { cache: "no-cache", credentials: "same-origin" }).then(async res => {
    if (res.redirected) return Response.redirect(res.url, 302); // /c/6 → /c/6/ : पुराने पते भी खुलें
    if (res.ok) { // फ़ोन में वही रखो जो सचमुच हमारा पेज है (होटल के Wi-Fi या Firebase का संदेश नहीं)
      const c = res.clone(); e.waitUntil(c.text().then(t => t.includes('<div id="app">') && caches.open(PG).then(async x => { await x.delete(u.pathname); await x.put(u.pathname, new Response(t, { headers: { "Content-Type": "text/html; charset=utf-8" } })); await chhaanto(x); })).catch(() => {})); return res;
    }
    return (await hamara(res)) ? res : (await bacha()) || (await caches.match("/offline/")) || res; // Firebase बंद: साइट फिर भी चले
  });
  if (hit) { // कमज़ोर नेट: 3.5 सेकंड में न आए तो सेव की हुई प्रति
    net.catch(() => {});
    return Promise.race([net.catch(() => hit), wait(3500).then(() => hit)]);
  }
  const res = net.catch(async () => (await bacha()) || (await caches.match("/offline/")) || (await caches.match("/")) || Response.error());
  return res;
}
async function file(e, r, u, pakka) { // -b.webp = पूरे नाप का चित्र, वह फ़ोन में नहीं रखते; pakka = पते में मुहर है या चित्र/अक्षर: फ़ोन में हो तो वही; बाकी पहले नेट से
  const h = pakka && await caches.match(r); if (h) return h;
  const chi = /^\/img\//.test(u.pathname), js = /^\/[\w-]+\.json$/.test(u.pathname) && JV[u.pathname] === u.searchParams.get("v"); // v159: बड़ी सूचियाँ (खोज, कोश) भी वहीं से
  const rakho = res => { if (/-b\.webp$/.test(u.pathname)) return res; const c = res.clone(); e.waitUntil(caches.open(chi ? CHI : V).then(x => x.put(r, c)).catch(() => {})); return res; };
  if ((chi || js) && await ghPadho()) { const g = await dusra(u.pathname, 4000, u.searchParams.get("v")).catch(x => { if (x !== 404 && x !== 409) e.waitUntil(ghBand()); return null; }); if (g) return rakho(g); }
  try {
    const res = await fetch(r);
    if (res.ok) return res.redirected ? res : rakho(res);
    if (await hamara(res)) return res;
    return (await caches.match(r, { ignoreSearch: true })) || (await dusra(u.pathname).catch(() => null)) || res;
  } catch (x) {
    const z = (await caches.match(r, { ignoreSearch: true })) || (await dusra(u.pathname).catch(() => null)); if (z) return z; throw x;
  }
}
self.addEventListener("fetch", e => {
  const r = e.request; if (r.method !== "GET") return;
  const u = new URL(r.url); if (u.origin !== location.origin) return;
  if (u.pathname.startsWith("/audio/")) { const k = u.pathname + u.search; if (!AW || AW.has(k)) e.respondWith(awaz(r, k)); return; }
  if (u.pathname === "/version.json" || r.headers.has("range")) return;
  if (r.mode === "navigate") { if (!/\.[a-z0-9]+$/i.test(u.pathname)) e.respondWith(page(e, r, u)); return; }
  if (/\.pdf$/.test(u.pathname)) { e.respondWith(caches.match(r, { ignoreSearch: true }).then(async m => m || (await ghPadho() && await dusra(u.pathname, 20000).catch(() => null)) || fetch(r))); return; }
  e.respondWith(file(e, r, u, u.searchParams.has("v") || /\.(webp|png|jpg|svg|woff2)$/.test(u.pathname)));
});
