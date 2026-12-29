/* v158: "आगे भेजिए": हर तरह के पेज का अपना संदेश और अपनी फ़ोटो. शेयर दबाने पर ही उतरता है. नियम और हर पेज का प्रॉम्प्ट: docs/share-prompt.md. K = app.js से मिले औज़ार */
window.__kcShare = function (K) {
  (function (c) { var s = document.createElement("style"); s.textContent = c; document.head.appendChild(s); })('.shr-2{padding-top:14px}.shr-t{display:flex;margin:12px 0 10px;border-bottom:1px solid var(--line)}.shr-t button{flex:1;height:44px;border:0;background:none;color:var(--mute);font:600 16px "Noto Sans Devanagari",system-ui,sans-serif;cursor:pointer;border-bottom:3px solid transparent}.shr-t .on{color:var(--mar);border-color:var(--mar)}.shr-v{height:min(50vh,440px);overflow:auto;display:flex;justify-content:center;align-items:flex-start}.shr-v .fotai{height:100%;max-height:none;width:auto;margin:0;border-radius:8px;box-shadow:0 4px 16px rgba(40,15,5,.25)}.shr-v .qrb{height:100%;width:auto;background:#fff;border-radius:8px}.shr-r{align-self:center;color:var(--mute)}.shr-m{width:100%;box-sizing:border-box;padding:12px 14px;border-radius:4px 14px 14px 14px;background:#E3F7D6;color:#13240F;font-size:15.5px;line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere}.shr-m u{color:#0B5CAD}.shr-w{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;height:56px;margin:14px 0 6px;border:0;border-radius:14px;background:#0F7A3D;color:#fff;font:700 18px "Noto Sans Devanagari",system-ui,sans-serif;cursor:pointer}.shr-w .ic{width:26px;height:26px;stroke:none;fill:currentColor}.shr-w:disabled{opacity:.55}.shr-n{display:block;text-align:center;color:var(--mute);font-size:13.5px;line-height:1.45;min-height:39px}.shr-o{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;margin-top:6px}.shr-o button{display:flex;flex-direction:column;align-items:center;gap:5px;padding:8px 2px;border:0;background:none;color:inherit;font:500 13px/1.3 "Noto Sans Devanagari",system-ui,sans-serif;cursor:pointer}.shr-o .ic{width:23px;height:23px;color:var(--mar)}html.bw .shr-w{background:#000}html.bw .shr-m{background:#fff;color:#000;border:2px solid #000}'); // इसी काम की शैली, ताकि app.css हल्की रहे
  var ic = K.ic, toast = K.toast, copyText = K.copyText, store = K.store, ga = K.ga, SITE = "https://karni-chirja.web.app"; // प्रीव्यू से भेजा लिंक भी असली साइट पर जाए
  /* हर तरह के पेज: [लिंक के ऊपर की पंक्ति, आख़िर की बात, फ़ोटो पर नीचे] */
  var KISM = {
    chirja: ["पूरी चिरजा, गायकों की आवाज़ के साथ", "जागरण के ग्रुप में भेजिए। सब अपने फ़ोन में देखकर साथ गाएँ।", "पूरी चिरजा खोलिए, साथ गाइए"],
    saath: ["गायक गाए और पंक्ति साथ-साथ चले", "जागरण के ग्रुप में भेजिए। सब अपने फ़ोन में देखकर साथ गाएँ।", "गायक गाए, पंक्ति साथ चले"],
    chhand: ["पूरी रचना यहाँ पढ़िए", "जिन्हें अपने पुराने साहित्य से प्रेम है, उन तक यह छंद पहुँचाइए।", "पूरी रचना पढ़िए"],
    rachna: ["पूरी रचना यहाँ पढ़िए", "पुरखों की यह वाणी एक और घर तक पहुँचाइए।", "पूरी रचना पढ़िए"],
    arth: ["पूरी रचना, सरल हिंदी अर्थ के साथ", "पुरखों की यह वाणी एक और घर तक पहुँचाइए।", "पूरी रचना, सरल अर्थ के साथ"],
    kavi: ["इनका जीवन और रचनाएँ यहाँ पढ़िए", "इनका नाम और इनकी वाणी आगे पहुँचाइए।", "जीवन और रचनाएँ पढ़िए"],
    kalakar: ["इनकी गाई चिरजाएँ एक जगह सुनिए", "माँ के भक्तों तक इनकी आवाज़ पहुँचाइए।", "सब चिरजाएँ एक जगह सुनिए"],
    maa: ["माँ की चिरजाएँ, बोल और वीडियो एक जगह", "माँ के हर भक्त तक पहुँचाइए।", "माँ की सब चिरजाएँ खोलिए"],
    special: ["खोलिए, चलाइए और साथ गाइए", "जो गाना सीख रहे हैं, उन्हें ज़रूर भेजिए।", "चलाइए और साथ गाइए"],
    jagran: ["यही सूची अपने फ़ोन में खोलिए", "जागरण में आने वाले सब भाई-बहनों को भेज दीजिए।", "जागरण की सूची खोलिए"],
    aarti: ["घर बैठे दर्शन कीजिए", "जो धाम तक नहीं पहुँच पाते, उन तक पहुँचाइए।", "घर बैठे दर्शन कीजिए"],
    suno: ["यहाँ सुनिए", "घर के बड़ों और बच्चों के साथ बैठकर सुनिए।", "घर बैठे सुनिए"],
    gaon: ["अपने गाँव का नाम लिखकर देखिए", "गाँव के ग्रुप में भेजिए। नाम छूटा हो तो हमें बताइए।", "अपना गाँव खोजिए"],
    tasveer: ["बड़ी और साफ़ तस्वीर यहाँ देखिए", "घर के बच्चों को दिखाइए, पुरखों को पहचानें।", "बड़ी तस्वीर देखिए"],
    vishay: ["सब रचनाएँ यहाँ पढ़िए", "जिन्हें अपने साहित्य से प्रेम है, उन्हें भेजिए।", "सब रचनाएँ पढ़िए"],
    lekh: ["पूरा लेख यहाँ पढ़िए", "जानने लायक़ बात है, आगे भेजिए।", "पूरा लेख पढ़िए"],
    parcha: ["माँ के सब परचे यहाँ पढ़िए", "माँ के हर भक्त तक पहुँचाइए।", "माँ के परचे पढ़िए"],
    home: ["यहाँ खोलिए, पूरी तरह निःशुल्क", "अपने जागरण और परिवार के ग्रुप में भेजिए।", "खोलिए और साथ गाइए"],
    page: ["यहाँ खोलिए", "अपनों तक पहुँचाइए।", "यहाँ खोलिए"]
  };
  var IMO = /[\u{1F000}-\u{1FAFF}\u2600-\u27BF\uFE0F]/gu;
  function q1(s) { return document.querySelector(s); }
  function txt(s) { var x = q1(s); return x ? x.textContent.replace(/\s+/g, " ").trim() : ""; }
  function lns(el, sel) { return [].filter.call(el.querySelectorAll(sel), function (x) { var g = x.closest(".gu"), v = x.closest("[data-lp]"); v = v ? v.getAttribute("data-lp") : "d"; return g ? v === "g" : !(v === "g" && x.closest(".dv")); }).map(function (x) { var c = x.cloneNode(true); [].forEach.call(c.querySelectorAll("sup"), function (y) { y.remove(); }); return c.textContent.replace(/\s+/g, " ").trim(); }).filter(Boolean); }
  function vakya(x, n) { x = String(x || "").replace(/\s+/g, " ").trim(); if (x.length <= n) return x; var c = x.slice(0, n), i = Math.max(c.lastIndexOf("।"), c.lastIndexOf("?")); return i > n * .4 ? c.slice(0, i + 1) : c.slice(0, c.lastIndexOf(" ")) + "…"; }
  function bhav(gc) { for (var n = gc.nextElementSibling; n && !n.classList.contains("gc") && !/^H\d/.test(n.tagName); n = n.nextElementSibling) if (n.matches("p.mtl:not(.sr-s)")) { var t = n.textContent.replace(/\s+/g, " ").trim(); if (/^(कठिन|शब्दार्थ)/.test(t)) continue; return t.replace(/^(सरल\s+)?(भावार्थ|अर्थ|भाव|हिंदी अर्थ)\s*[:：\-–]+\s*/, ""); } return ""; }
  function kism(u) {
    if (u === "/") return "home"; if (/^\/c\/\d+\//.test(u)) return "chirja"; if (/^\/mata\/[^\/]+\/(charitra\/)?#/.test(u)) return "parcha"; if (/^\/mata\/./.test(u)) return "maa"; if (/^\/kalakar\/./.test(u)) return "kalakar";
    if (/^\/special\//.test(u)) return "special"; if (/^\/jagran\//.test(u)) return "jagran"; if (/^\/aarti-darshan\//.test(u)) return "aarti"; if (/^\/sahitya\/suno\//.test(u)) return "suno"; if (/^\/samaj\/gaon\//.test(u)) return "gaon"; if (/^\/samaj\/tasveer\//.test(u)) return "tasveer"; if (/^\/vishay\/./.test(u)) return "vishay";
    if (/^\/(kosh\/kavi|sahitya)\/[^\/]+\/(#|$)/.test(u)) return "kavi"; if (/^\/(sahitya\/[^\/]+\/.|kosh\/r\/)/.test(u)) return "rachna"; return "page";
  }
  /* it = {u: पता, k: किस्म, t: नाम, by: किसकी, jh: मन खींचने वाली बात, v: [मूल पंक्तियाँ], ar: भाव, n: गिनती/परिचय, full: पूरा पाठ} */
  function banao(u, st, sx) { // पेज में लिखे data-st, data-sx से
    var P = String(st || "").replace(IMO, "").split(/ — /), it = { u: u, t: P[0].trim(), by: P.slice(1).join(" — ").trim(), v: [] }, k = kism(u), A = String(sx || "").replace(IMO, "").split("\n").map(function (z) { return z.trim(); }), i = A.indexOf("");
    if (k === "jagran" && u.indexOf("l=") > 0) { it.jh = ""; it.full = it.v = A.filter(Boolean); }
    else if (k === "kavi") { A = A.filter(Boolean); it.jh = A[0] || ""; it.n = A.slice(1).join("\n"); }
    else { it.jh = (i < 0 ? A : A.slice(0, i)).join(" ").trim(); it.v = i < 0 ? [] : A.slice(i).filter(Boolean); }
    if (k === "gaon") it.t = "चारणों के गाँव"; if (it.jh.indexOf(it.t + ": ") === 0) it.jh = it.jh.slice(it.t.length + 2);
    if (k === "tasveer" && !it.jh && location.pathname === u) it.jh = [].map.call((q1(".tdw p:not(.tch)") || { childNodes: [] }).childNodes, function (z) { return z.textContent.trim(); }).filter(Boolean).join(" · ");
    if (k === "maa" && it.v.length) it.n = it.v.pop();
    if (k === "rachna") {
      if (location.pathname === u) { // पेज खुला है: वही छंद पूरा, और अर्थ है या नहीं
        var G = [].slice.call(document.querySelectorAll(".ptx .gc, .rread .gc")), j = it.v[0] && it.v[0].slice(0, 22), g = G.filter(function (x) { return j && lns(x, ".ln").some(function (l) { return l.indexOf(j) === 0; }); })[0] || (it.v[0] ? null : G[0]);
        if (g) { var L = lns(g, ".ln"), s = j ? L.map(function (l) { return l.indexOf(j) === 0; }).indexOf(true) : 0; s = Math.max(0, Math.min(s, L.length - 2)); it.v = L.slice(s, s + (L.length - s > 5 ? 4 : 5)); }
        if (q1(".ptx .mtl, .rread .mtl, .rread .arth, .artg")) k = "arth";
      }
      if (!it.v.length) k = "lekh";
    }
    it.k = k; return it;
  }
  function chirja(n) {
    var c = K.D()[n - 1], tr = K.terOf(c), F = c.s.filter(function (s) { return s !== tr; })[0], v = (tr ? tr.l : []).concat(F ? F.l : []);
    return { u: "/c/" + n + "/", k: c.sy ? "saath" : "chirja", t: c.t, by: "चिरजा " + n + " · " + c.tags.map(K.dn).join(", "), jh: "", v: v.slice(0, 9), tr: tr ? tr.l.length : 0, tg: c.tags[0], num: n, full: c.s.map(function (s) { return s.l.join("\n"); }).join("\n\n") };
  }
  function lekhArt(a) { // ग्रंथ का एक छंद (हरिरस, देवियांण …)
    var n = +a.getAttribute("data-n"); if (n && K.D()) return chirja(n);
    var L = lns(a, ".st.mool .ln"); if (!L.length) L = lns(a, ".st .ln");
    return { u: a.getAttribute("data-u") || location.pathname, k: "chhand", t: (a.querySelector(".ctitle") || { textContent: "" }).textContent.trim(), by: txt(".top .hsub") || txt(".top h1"), v: L, ar: ((a.querySelector(".arth .vy .tx, .arth p") || {}).textContent || "").trim() };
  }
  function itemOf(b) {
    var x = b && b.closest && b.closest(".rc");
    if (x) { var a = x.querySelector(".rcn"); return { u: a.getAttribute("href"), k: "chhand", t: a.querySelector("b").textContent, by: txt(".binfo h2"), v: lns(x, ".ln") }; }
    if (x = b && b.closest && b.closest(".gc")) return { u: location.pathname + "#" + x.id, k: "chhand", t: txt(".binfo h2") || txt(".top h1"), by: ((q1(".kby > span:last-of-type") || { firstChild: {} }).firstChild.textContent || "").trim(), v: lns(x, ".ln"), ar: bhav(x) };
    if (x = b && b.closest && b.closest("[data-su]")) return banao(x.getAttribute("data-su"), x.getAttribute("data-st"), x.getAttribute("data-sx"));
    if (x = b && b.closest && b.closest("article")) return lekhArt(x);
    var p = location.pathname, m = p.match(/^\/c\/(\d+)\/?$/); if (m && K.D() && K.D()[+m[1] - 1]) return chirja(+m[1]);
    if (x = q1("article .st.mool")) return lekhArt(x.closest("article"));
    if (x = q1(".binfo [data-su], .mshare[data-su], .ksh[data-su], .pts[data-su], [data-home][data-su]")) return banao(x.getAttribute("data-su"), x.getAttribute("data-st"), x.getAttribute("data-sx"));
    var h = txt(".top h1") || document.title.split(" | ")[0], s = txt(".top .hsub"); return banao(p, h + (s ? " — " + s : ""), (q1('meta[name="description"]') || {}).content || "");
  }
  /* संदेश: नाम → मन की बात → मूल पंक्तियाँ → भाव → एक ही लिंक → एक बात. इतना छोटा कि WhatsApp में "और पढ़ें" के पीछे लिंक न छिपे */
  function patra(it, pura) {
    var M = KISM[it.k] || KISM.page, o = ["🙏 *" + it.t.trim().replace(/\*/g, "") + "*" + (it.by ? "\n" + it.by : "")], v = (it.v || []).slice(0, it.k === "jagran" ? 60 : 9);
    if (it.jh) o.push(vakya(it.jh, 260));
    if (pura && it.full && typeof it.full === "string") o.push(it.full); else if (v.length) o.push(v.join("\n") + (it.v.length > v.length ? "\n…" : ""));
    if (it.ar) o.push("*भाव:* " + vakya(it.ar, pura ? 900 : 260));
    if (it.n) o.push(it.n);
    o.push(M[0] + ":\n👉 " + SITE + it.u); o.push(M[1]); o.push("— संकलन एवं सेवा: विक्रम चारण, 9509553600");
    return o.join("\n\n");
  }
  function whatsapp(t) { copyText(t); toast("WhatsApp खुल रहा है…"); location.href = "https://wa.me/?text=" + encodeURIComponent(t); }
  /* ---------- फ़ोटो ---------- */
  var QRQ = null;
  function loadQR(cb) {
    if (window.qrcode) return cb(); if (QRQ) { QRQ.push(cb); return; }
    QRQ = [cb]; var sc = document.createElement("script"); sc.src = K.uv("/qr.js"); sc.onload = function () { var q = QRQ; QRQ = null; q.forEach(function (f) { f(); }); }; sc.onerror = function () { QRQ = null; toast("QR नहीं बना, नेट जाँचें"); }; document.head.appendChild(sc);
  }
  function qrOf(url) { var q = qrcode(0, "M"); q.addData(url); q.make(); return q; }
  function chitr(u, cors) { return new Promise(function (ok) { var i = new Image(); if (cors) i.crossOrigin = "anonymous"; i.onload = function () { ok(i.naturalWidth > 130 ? i : null); }; i.onerror = function () { ok(null); }; i.src = u; setTimeout(function () { ok(null); }, 6000); }); }
  var W = 1080, H = 1350;
  function foto(it) { // → Promise(blob)
    var k = it.k, M = KISM[k] || KISM.page, F = getComputedStyle(document.body).fontFamily, Y = "Yatra," + F, url = SITE + it.u;
    var maaK = /^(chirja|saath|maa|home|special|jagran|aarti|parcha)$/.test(k), pic = null;
    if (maaK) pic = K.getJ("/mata.json").then(function (R) { var t = it.tg && R[it.tg] ? it.tg : Object.keys(R).filter(function (x) { return it.u.indexOf("/mata/" + R[x][0] + "/") === 0; })[0] || "करणी"; return Promise.all([chitr(R[t][3]), chitr(K.uv("/img/jharokha.svg")), R[t]]); });
    else if (location.pathname === it.u.split("#")[0] && k !== "gaon") { // इसी पेज की अपनी तस्वीर: कवि की फ़ोटो, पुरखों की तस्वीर, कलाकार का थंबनेल
      var im = k === "tasveer" ? q1(".tdw img") : k === "kavi" ? q1(".ptb img[src*='/img/purani/'], .binfo img[src*='/img/purani/']") : k === "kalakar" ? q1(".ksh img") : null;
      if (im) pic = chitr((im.currentSrc || im.src).replace("/mqdefault", "/hqdefault"), im.src.indexOf(location.origin) !== 0).then(function (i) { return [i]; });
    }
    var font = document.fonts && document.fonts.load ? document.fonts.load("50px Yatra", "माँ").catch(function () {}) : 0;
    return Promise.all([Promise.resolve(pic).catch(function () { return null; }), font, new Promise(function (ok) { loadQR(ok); })]).then(function (R) {
      var cv = document.createElement("canvas"), x = cv.getContext("2d"), g, i, P = R[0] || []; cv.width = W; cv.height = H; x.textAlign = "center";
      function tod(s0, f, mx) { x.font = f; var o = [], ln = ""; String(s0).split(/\s+/).forEach(function (w) { var z = ln ? ln + " " + w : w; if (ln && x.measureText(z).width > mx) { o.push(ln); ln = w; } else ln = z; }); if (ln) o.push(ln); return o; }
      function daag(X, Yy, r, cl) { g = x.createRadialGradient(X, Yy, 0, X, Yy, r); g.addColorStop(0, cl); g.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = g; x.fillRect(X - r, Yy - r, 2 * r, 2 * r); }
      function ladi(X, Yy, w, h, r) { var G = x.createLinearGradient(X, Yy, X + w, Yy + h); ["#FFF0BC", "#D9A640", "#9A6518", "#F3D27E", "#B47C22", "#7E4F10"].forEach(function (c0, n) { G.addColorStop(n / 5, c0); }); x.strokeStyle = G; x.lineWidth = r; x.strokeRect(X, Yy, w, h); x.lineWidth = 2; x.strokeRect(X + r * 1.3, Yy + r * 1.3, w - r * 2.6, h - r * 2.6); }
      function dhal(C, a, b) { g = x.createLinearGradient(0, 0, W * .55, H); g.addColorStop(0, C[0]); g.addColorStop(.5, C[1]); g.addColorStop(1, C[2]); x.fillStyle = g; x.fillRect(a || 0, a || 0, W - 2 * (a || 0), H - 2 * (b || a || 0)); }
      /* लिखाई: जितनी जगह, उतने बड़े अक्षर. B = [पाठ, नाप, रंग, yatra?, मोटाई, ऊपर की जगह, तोड़ना मना?] */
      function bharo(B, y0, y1, w, bada) {
        var s, L, h, mx = bada || 1.5;
        for (s = mx; s >= .5; s -= .04) {
          L = []; h = 0; var ok = true;
          B.forEach(function (b, n) { var z = b[1] * s, f = (b[4] || (b[3] ? 400 : 500)) + " " + z + "px " + (b[3] ? Y : F), T = tod(b[0], f, w); if (b[6] && T.length > 1 && s > .74) ok = false; if (n) h += (b[5] || 0) * Math.min(s, 1.15); T.forEach(function (t) { h += z * 1.46; L.push([t, f, b[2], h - z * .42]); }); });
          if (ok && h <= y1 - y0) break;
        }
        var o = y0 + Math.max(0, (y1 - y0 - h) / 2); L.forEach(function (l) { x.font = l[1]; x.fillStyle = l[2]; x.fillText(l[0], W / 2, o + l[3]); }); return o + h;
      }
      function neeche(rg, rg2) { // QR और बुलावा
        var q = qrOf(url), n = q.getModuleCount(), S = 196, X = W - S - 70, Q = H - S - 66, ce = Math.floor((S - 16) / n), o = (S - ce * n) / 2, r, c; x.fillStyle = "#fff"; x.fillRect(X, Q, S, S); x.fillStyle = "#2A0F08"; for (r = 0; r < n; r++) for (c = 0; c < n; c++) if (q.isDark(r, c)) x.fillRect(X + o + c * ce, Q + o + r * ce, ce, ce);
        x.textAlign = "left"; var z = 48; x.font = "400 48px " + Y; while (x.measureText(M[2]).width > X - 110 && z > 30) x.font = "400 " + (z -= 2) + "px " + Y; x.fillStyle = rg; x.fillText(M[2], 74, Q + 62); x.fillStyle = rg2; x.font = "600 38px " + F; x.fillText("karni-chirja.web.app", 74, Q + 122); x.font = "500 28px " + F; x.fillText("कैमरे से QR खोलिए · संकलन: विक्रम चारण", 74, Q + 174); x.textAlign = "center";
      }
      function jai(cl, y) { x.font = "400 34px " + Y; x.fillStyle = cl; x.fillText("जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़", W / 2, y); }
      var V = (it.v || []).slice(0, k === "jagran" ? 8 : 9), nam = it.t, B = [];
      if (maaK) { // माँ: गेरू की दीवार, झरोखे में माँ, नीचे टेर
        var jh = V.length > 5 || V.length > 3 && it.jh ? 500 : 600, jw = Math.round(jh * 390 / 242), jx = (W - jw) / 2, y0 = 92; x.fillStyle = "#8C2F1B"; x.fillRect(0, 0, W, H); daag(W / 2, 330, 640, "rgba(255,196,120,.22)"); jai("#F9D9A6", 62);
        var bx = jx + jw * .096, bw = jw * .808, by = y0 + jh * .06, bh = jh * .94, im0 = P[0];
        if (im0) { var s0 = Math.max(bw / im0.width, bh / im0.height); x.save(); x.beginPath(); x.rect(bx, by, bw, bh); x.clip(); x.drawImage(im0, bx + (bw - im0.width * s0) / 2, by + (bh - im0.height * s0) / 2, im0.width * s0, im0.height * s0); x.restore(); }
        if (P[1]) x.drawImage(P[1], jx, y0, jw, jh);
        if (P[2] && P[2][4]) { x.font = "400 20px " + F; x.fillStyle = "#E9BFA6"; x.fillText(P[2][4].replace(" ()", ""), W / 2, y0 + jh + 28); }
        B.push([it.num ? P[2] ? P[2][2] : it.by : nam, 58, "#FFCF3F", 1]);
        if (V.length && it.num) { V.slice(0, 5).forEach(function (l, n) { B.push([l, 44, n < it.tr ? "#FFE9A8" : "#FFFDF8", 0, 600, n === 0 ? 14 : n === it.tr ? 16 : 0, 1]); }); }
        else { if (it.by) B.push([it.by, 40, "#F9D9A6", 1]); if (it.jh) B.push([vakya(it.jh, 170), 40, "#FFFDF8", 0, 500, 12]); V.forEach(function (l, n) { B.push([l, 42, "#FFE9A8", 0, 600, n ? 0 : 16]); }); }
        bharo(B, y0 + jh + 44, H - 296, W - 120, 1.2); if (it.num) nam = "चिरजा " + it.num; neeche("#FFCF3F", "#FFFDF8");
      } else if (k === "chhand") { // एक छंद: पत्र पर बड़े अक्षर, नीचे भाव
        dhal(["#C9764A", "#96482A", "#6E3018"]); daag(W * .2, 0, 700, "rgba(255,214,170,.32)"); g = x.createRadialGradient(W / 2, 520, 60, W / 2, 520, 900); g.addColorStop(0, "#FFF6DC"); g.addColorStop(1, "#ECCF8C"); x.fillStyle = g; x.fillRect(44, 104, W - 88, H - 104 - 300); ladi(44, 104, W - 88, H - 404, 12); jai("#F6DFA8", 66);
        B.push([nam, 46, "#8C2F1B", 1]); if (it.by) B.push([it.by, 34, "#7A5A2E", 1]);
        V.forEach(function (l, n) { B.push([l, 46, "#33140A", 0, 600, n ? 0 : 26, 1]); }); if (it.ar) B.push([vakya(it.ar, 200), 34, "#6A3A1C", 0, 500, 28]);
        bharo(B, 132, H - 322, W - 170, 1.5); neeche("#F5CE6E", "#FFF6E0");
      } else { // पोथी, कवि (ताम्रपत्र) और कलाकार (नीलम)
        var ks = k === "kalakar", ph, z = nam.length > 40 ? 52 : nam.length > 22 ? 66 : 86, T, y = 122, tasv = P[0];
        dhal(ks ? ["#12707A", "#0B4560", "#0A2644"] : ["#C9764A", "#96482A", "#6E3018"]); daag(W * .2, 0, 700, ks ? "rgba(120,232,226,.3)" : "rgba(255,214,170,.32)"); if (!ks) { daag(0, H, 420, "rgba(70,150,130,.4)"); daag(W, 0, 300, "rgba(70,150,130,.3)"); }
        ladi(26, 26, W - 52, H - 52, 11); jai("#F6DFA8", 92);
        if (tasv) { var th = k === "tasveer" ? 560 : ks ? 270 : 430, r0 = tasv.width / tasv.height, tw = Math.min(W - 180, th * Math.max(r0, k === "kalakar" ? 1.6 : 0)); if (k === "kalakar") { // hqdefault के ऊपर-नीचे की काली पट्टी नहीं
            var sh = tasv.width * 9 / 16; th = tw * 9 / 16; x.drawImage(tasv, 0, Math.max(0, (tasv.height - sh) / 2), tasv.width, Math.min(sh, tasv.height), W / 2 - tw / 2, y, tw, th); } else { if (tw < th * r0) th = tw / r0; tw = th * r0; x.drawImage(tasv, W / 2 - tw / 2, y, tw, th); }
          ladi(W / 2 - tw / 2 - 4, y - 4, tw + 8, th + 8, 9); y += th + 34; z = Math.min(z, 62); }
        T = tod(nam, "400 " + z + "px " + Y, W - 280).slice(0, 3); ph = Math.max(tasv ? 124 : 210, T.length * z * 1.35 + (tasv ? 54 : 110));
        for (i = 2; i >= 0; i--) { x.fillStyle = ["#E9C873", "#C9962F", "#8E6216"][i]; x.fillRect(90 + i * 7, y + i * 11, W - 180 - i * 14, ph); }
        g = x.createRadialGradient(W / 2, y + ph / 2, 40, W / 2, y + ph / 2, 480); g.addColorStop(0, "#FFF8DF"); g.addColorStop(1, "#F0D592"); x.fillStyle = g; x.fillRect(108, y + 16, W - 216, ph - 32); ladi(102, y + 11, W - 204, ph - 22, 11);
        x.font = "400 " + z + "px " + Y; x.fillStyle = "#5E1D0E"; T.forEach(function (t, n) { x.fillText(t, W / 2, y + ph / 2 - (T.length - 1) * z * .675 + z * .33 + n * z * 1.35); });
        y += ph + 44; var tal = H - 290;
        if (it.by) B.push([it.by, 42, "#F5CE6E", 1]); if (it.jh) B.push([vakya(it.jh, 230), 42, "#FFF6E0", 0, 500, 8]); String(it.n || "").split("\n").filter(Boolean).slice(0, 3).forEach(function (l, n) { B.push([l, 36, "#F3DDB4", 0, 500, n ? 6 : 14]); });
        if (V.length) { V = V.slice(0, 5); // मूल पंक्तियाँ अपने पन्ने पर
          var vz = ks ? 38 : 50, ch; x.font = "600 " + vz + "px " + F; while (vz > 26 && V.some(function (l) { return x.measureText(l).width > W - 210; })) x.font = "600 " + (vz -= 1) + "px " + F; ch = V.length * vz * 1.55 + 54;
          y = B.length ? bharo(B, y, tal - ch - 26, W - 160, 1.25) : y; var cy = B.length ? tal - ch : y + (tal - y - ch) / 2; x.fillStyle = "#FBF0D3"; x.fillRect(74, cy, W - 148, ch); ladi(74, cy, W - 148, ch, 6); x.font = "600 " + vz + "px " + F; x.fillStyle = "#7A2412"; V.forEach(function (l, n) { x.fillText(l, W / 2, cy + 27 + vz * 1.1 + n * vz * 1.55); });
        } else if (B.length) bharo(B, y, tal, W - 170, 1.6);
        neeche("#F5CE6E", "#FFF6E0");
      }
      return new Promise(function (ok, no) { cv.toBlob(function (b) { b ? ok(b) : no(); }, "image/jpeg", .9); });
    });
  }
  /* ---------- शेयर-पत्र: फ़ोटो · संदेश · QR ---------- */
  function band() { var w = document.getElementById("shs"); if (w) w.remove(); document.documentElement.classList.remove("shsopen"); K.ovShut(band); }
  function open(it) {
    band(); var w = document.createElement("div"), F = null, Fu = "", tab = "f", t = patra(it), url = SITE + it.u, cj = /^\/c\/(\d+)\/$/.exec(it.u); w.id = "shs"; w.className = "shs noprint"; w.setAttribute("role", "dialog"); w.setAttribute("aria-label", "आगे भेजिए");
    function bt(k, i, n) { return '<button type="button" data-o="' + k + '">' + ic(i) + '<span>' + n + '</span></button>'; }
    w.innerHTML = '<div class="shb shr-2"><button class="mb shx" type="button" aria-label="बंद करें">✕</button><div class="shh">आगे भेजिए</div><div class="shr-t" role="tablist"><button type="button" role="tab" data-t="f">फ़ोटो</button><button type="button" role="tab" data-t="m">संदेश</button><button type="button" role="tab" data-t="q">QR</button></div><div class="shr-v"></div><button type="button" class="shr-w" data-o="go">' + ic("wa") + '<span></span></button><small class="shr-n"></small><div class="shr-o">' + bt("cl", "link", "लिंक कॉपी") + bt("ct", "copy", "पूरा पाठ कॉपी") + bt("sv", "image", "फ़ोटो सेव") + (cj ? bt("jg", "list", "जागरण सूची में") : navigator.share ? bt("ns", "share", "दूसरे ऐप") : "") + '</div></div>';
    document.body.appendChild(w); document.documentElement.classList.add("shsopen"); K.ovOpen(band);
    var V = w.querySelector(".shr-v"), go = w.querySelector(".shr-w"), nt = w.querySelector(".shr-n");
    function dikhao() {
      [].forEach.call(w.querySelectorAll("[data-t]"), function (b) { var on = b.getAttribute("data-t") === tab; b.classList.toggle("on", on); b.setAttribute("aria-selected", on); });
      go.disabled = false; go.lastChild.textContent = tab === "f" ? "फ़ोटो भेजें" : tab === "m" ? "WhatsApp पर भेजें" : "लिंक भेजें"; nt.textContent = tab === "f" ? "WhatsApp चुनिए, फिर ग्रुप या “मेरा स्टेटस”। फ़ोटो के साथ संदेश और लिंक भी जाएगा।" : tab === "m" ? "यही संदेश जाएगा।" : "सामने वाला अपने फ़ोन के कैमरे से खोल ले।";
      if (tab === "m") { V.innerHTML = '<div class="shr-m"></div>'; V.firstChild.innerHTML = K.esc(t).replace(/\*([^*\n]+)\*/g, "<b>$1</b>").replace(/(https:\S+)/, '<u>$1</u>'); }
      else if (tab === "q") { V.innerHTML = '<div class="qrb"></div>'; loadQR(function () { var q = V.querySelector(".qrb"); if (q) q.innerHTML = qrOf(url).createSvgTag({ cellSize: 6, margin: 2, scalable: true }); }); }
      else if (Fu) V.innerHTML = '<img class="fotai" src="' + Fu + '" alt="भेजने वाली फ़ोटो">';
      else { V.innerHTML = '<div class="shr-r">फ़ोटो बन रही है…</div>'; go.disabled = true; }
    }
    dikhao();
    foto(it).then(function (b) { try { F = new File([b], "karni-chirja.jpg", { type: "image/jpeg" }); } catch (e) {} Fu = URL.createObjectURL(b); if (tab === "f") dikhao(); }).catch(function () { if (tab === "f") { tab = "m"; dikhao(); } });
    function sev() { if (!Fu) return; var a = document.createElement("a"); a.href = Fu; a.download = "karni-chirja.jpg"; document.body.appendChild(a); a.click(); a.remove(); }
    w.addEventListener("click", function (e) {
      if (e.target === w || e.target.closest(".shx")) return band(); var b = e.target.closest("[data-t]"); if (b) { tab = b.getAttribute("data-t"); return dikhao(); }
      var o = e.target.closest("[data-o]"); if (!o) return; var k = o.getAttribute("data-o");
      if (k === "jg") { var n = +cj[1], J = null; try { J = JSON.parse(store.get("jagran", "null")); } catch (x) {} J = J && J.l ? J : { n: "", l: [] }; if (J.l.indexOf(n) < 0) J.l.push(n); store.set("jagran", JSON.stringify(J)); band(); toast("✓ सूची में जुड़ी (" + J.l.length + ")", "सूची देखें", function () { K.goTo("/jagran/"); }); return; }
      ga("share", { method: k === "go" ? { f: "photo", m: "whatsapp", q: "link" }[tab] : { cl: "link", ct: "text", sv: "photo_save", ns: "apps" }[k], item_id: it.u });
      if (k === "go" && tab === "f") { if (F && navigator.canShare && navigator.canShare({ files: [F] })) navigator.share({ files: [F], text: t }).catch(function () {}); else { sev(); toast("फ़ोटो फ़ोन में सेव हो गई, अब WhatsApp में भेजिए"); } }
      else if (k === "go") whatsapp(tab === "m" ? t : "🙏 *" + it.t + "*\n" + url);
      else if (k === "cl") copyText(url).then(function () { toast("लिंक कॉपी हो गया"); }, function () { toast("कॉपी नहीं हो पाया"); });
      else if (k === "ct") copyText(patra(it, 1)).then(function () { toast("पाठ और लिंक कॉपी हो गया, कहीं भी पेस्ट करें"); }, function () { toast("कॉपी नहीं हो पाया"); });
      else if (k === "sv") sev(); else if (k === "ns") navigator.share({ text: t }).catch(function () {});
    });
  }
  return { open: open, band: band, itemOf: itemOf, chirja: chirja, patra: patra, whatsapp: whatsapp };
};
