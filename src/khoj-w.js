/* खोज का दिमाग (v197): सारा भारी काम Web Worker में, ताकि स्क्रीन कभी न अटके. build.py इसे /khojw.js बनाता है और __SANJHA__ की जगह
   app.js का साझा हिस्सा (rk, qk, find, search, Pothi) ज्यों का त्यों रखता है, इसलिए चाबी दोनों जगह एक ही रहती है.
   क्रम (docs/KHOJ-PROMPT.md): पूरा नाम → शुरू के शब्द → बीच का शब्द → मिलती वर्तनी; एक ही दर्जे में WT: माँ, कवि, ग्रंथ, चिरजा, गायक, गाँव, बाकी.
   संदेश: {shuru}, {id, q}, {id, pura}, {id, bol: [अनुमान]}, {id, lao: "v"|"c", L}. जिस फ़ोन में Worker न हो, app.js इसी फ़ाइल को सीधे चलाता है (window.__kcKH) */
(function (S) {
  var D = null, IDX = [], st = { tag: "" }, VJ = { j: {} }, VER = "", PGH = "", SX = {}, bhej = null, ab = null, kram = 0;
  function inTag() { return true; }
  function verLao() { return Promise.resolve(VJ); }
  function uv(u) { return u + "?v=" + (VJ.j[u] || VJ.j[u.replace(/[^\/]*$/, "")] || VER); }
  function getJ(u) { return (PGH ? fetch(PGH + u, { credentials: "omit" }).then(function (r) { if (!r.ok) throw 0; return r; }).catch(function () { return fetch(uv(u)); }) : fetch(uv(u))).then(function (r) { if (!r.ok) throw 0; return r.json(); }); }
  /*__SANJHA__*/

  /* ---------- नाम की चाबियाँ ---------- */
  qk("क"); // STOP तैयार
  var HON = {}, GW = /^(?:गाँव|गांव|ग्राम|gaon|gaanv|village)$/i, WT = { maa: 9, sant: 8, book: 7, ch: 6, hub: 5.5, kal: 5, adh: 4.5, gaon: 4, kavi: 3, page: 2, tas: 1 };
  "महात्मा महाकवि ठाकुर कविराजा भक्तिमति जनकवि स्वामी कवि डॉ ठा स्व कविवर भगत बापू जी सा श्रीमती".split(" ").forEach(function (w) { HON[rk(w)] = 1; });
  function roop(t) { return String(t).normalize("NFD").replace(/[\u0a80-\u0aff]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) - 0x180); }).replace(/[\u093c\u0901-\u0903\u200c\u200d]/g, "").replace(/ी/g, "ि").replace(/ू/g, "ु").replace(/[शष]/g, "स").replace(/ण/g, "न").replace(/ळ/g, "ल").replace(/व/g, "ब").replace(/([\u0915-\u0939])\u094d\1/g, "$1").replace(/[^\u0900-\u097f0-9]/g, ""); }
  function chabi(W) { var t = W.join(" "), j = rk(t, 0).replace(/ /g, ""), o = { w: " " + rk(t) + " ", p: " " + rk(t, 0) + " ", j: j, r: roop(t), q: " " + W.map(roop).join(" ") + " ", b: {} }, z = 0; o.p.trim().split(" ").forEach(function (w) { o.b[z += w.length] = 1; }); if (/[\u095c\u095d]|[डढ]\u093c/.test(t)) { o.p2 = " " + rk(t, 1) + " "; o.j2 = o.p2.replace(/ /g, ""); } return o; }
  function naam(t) { // → {f: पूरा नाम, s: "जी", "श्री", "महात्मा", "रा" जैसे शब्द हटाकर}
    var W = String(t).replace(/[“”‘’"'।,:;!?\/|–—-]+/g, " ").trim().split(/\s+/).filter(Boolean);
    var F = W.filter(function (w) { var k = rk(w); return k && !STOP[k] && !HON[k]; }), f = chabi(W); return { f: f, s: F.length && F.length < W.length ? chabi(F) : f, n: F.length || W.length };
  }
  function khoji(k, nm, ur, x, o) { // k = किस्म, nm = नाम, ur = दूसरे नाम, x = दिखाने की चीज़
    var p = /\(([^)]*)\)/.exec(nm), e = { k: k, x: x, o: o, N: [naam(nm.replace(/\([^)]*\)/g, " "))] }; if (p) ur = (ur || "") + " " + p[1]; if (ur && ur.trim()) e.u = " " + rk(ur) + " "; return e;
  }
  /* दर्जा: 4 = ठीक वही नाम, 3.7 = वही पर वर्तनी अलग, 3.3 = नाम इसी से शुरू, 2.9 = दूसरा नाम, 2.8 = अधूरा लिखा शब्द, 2.5 = नाम के बीच में, 2 = सब शब्दों की शुरुआत मिली */
  function paasRoop(a, b) { var h = a.length > 7 ? 3 : a.length > 4 ? 2 : 1; return doori(a, b, h) <= h; } // चाबी एक, पर अक्षर बहुत अलग ("आरती", "राठी"): वही नाम नहीं
  function ek(a, n) { // a, n = चाबी
    var j = a.j, v = 0; if (!j) return 0;
    if (a.r && a.r === n.r) return 4;
    if (a.r && j.length < 3) return a.r.length < 2 ? 0 : n.q.indexOf(a.q) === 0 ? 3.45 : n.q.indexOf(a.q) > 0 ? 2.75 : n.r.indexOf(a.r) === 0 ? 2.8 : 0; // "आढ़ा", "राव": चाबी एक-दो अक्षर की, इसलिए असली अक्षर मिलाओ
    if (j === n.j || j === n.j2 || a.j2 && a.j2 === n.j) return a.r ? paasRoop(a.r, n.r) ? 3.7 : 2.2 : 3.8;
    if (j.length < 2) return 0;
    if (n.p.indexOf(a.p) === 0 || n.p2 && n.p2.indexOf(a.p) === 0 || a.p2 && n.p.indexOf(a.p2) === 0) v = 3.3;
    else if (n.j.indexOf(j) === 0 || n.j2 && n.j2.indexOf(j) === 0) v = n.b[j.length] ? 3.3 : j.length > 2 ? 2.8 : 2.1; // "narayan dan" = "नारायणदान": शब्द जहाँ पूरा हो
    else if (n.w.indexOf(a.p) >= 0 || n.p2 && n.p2.indexOf(a.p) >= 0) v = 2.6;
    else if (j.length > 5 && n.j.indexOf(j) > 0) v = 2.3;
    if (v && a.r) { if (n.r.indexOf(a.r) >= 0) v += .15; else if (v > 2.2 && v !== 2.6 && !paasRoop(a.r, n.r.slice(0, a.r.length))) v = 2.1; } return v;
  }
  function sabShabd(T, w) { for (var i = 0, m = 1; i < T.length; i++) { if (w.indexOf(" " + T[i] + " ") >= 0) continue; if (T[i].length > 2 && w.indexOf(" " + T[i]) >= 0) { m = .7; continue; } return 0; } return m; }
  function darja(e, Q) {
    var v = 0, i, n, z; for (i = 0; i < e.N.length; i++) { n = e.N[i]; v = Math.max(v, ek(Q.a.s, n.s) - Q.kam, ek(Q.a.f, n.f)); }
    if (v < 2.9 && e.u && Q.a.f.j.length > 1) { if (e.u.indexOf(Q.a.f.p) >= 0 || Q.a.f.p2 && e.u.indexOf(Q.a.f.p2) >= 0) v = Math.max(v, 2.9); else if (e.u.indexOf(Q.a.s.p) >= 0) v = Math.max(v, 2.85 - Q.kam); }
    if (v < 2.4 && Q.T.length > 1) { z = sabShabd(Q.T, e.N[0].f.w); if (z) v = Math.max(v, 1.7 + z * .7); else if (e.u && (z = sabShabd(Q.T, e.N[0].f.w + e.u))) v = Math.max(v, 1.2 + z * .7); }
    if (e.k === "gaon") {
      if (Q.T.length > 1 && v < 3.7) for (i = 0; i < e.N.length; i++) { n = e.N[i].s.p; if (Q.a.s.p.indexOf(n) === 0 && sabShabd(Q.a.s.p.slice(n.length).trim().split(" "), e.j)) v = 3.9; } // "धारोई बाड़मेर"
      if (Q.g && v >= 2) v += 1.5;
    }
    return e.k === "adh" && v ? v - .15 : v;
  }
  function doori(a, b, had) { // कितने अक्षर का फ़र्क़; had से ज़्यादा हो तो had + 1
    if (Math.abs(a.length - b.length) > had) return had + 1; var P = [], i, j, C, m; for (j = 0; j <= b.length; j++) P[j] = j;
    for (i = 1; i <= a.length; i++) { C = [i]; m = i; for (j = 1; j <= b.length; j++) { C[j] = Math.min(P[j] + 1, C[j - 1] + 1, P[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); if (C[j] < m) m = C[j]; } if (m > had) return had + 1; P = C; } return P[b.length];
  }
  function sawal(q) { // लिखी हुई बात → चाबियाँ
    var W = q.split(/\s+/), g = 0, X = W.filter(function (w) { return !GW.test(w); }); if (X.length && X.length < W.length) { g = 1; W = X; }
    var t = W.join(" "), a = naam(t), k = qk(t), s = a.s; return { q: t, a: a, k: k, g: g, T: s.p.trim().split(" ").filter(Boolean), kam: a.f.p.trim().split(" ").some(function (w) { return HON[w] && w !== "j" && w !== "ji"; }) ? s.j.length < 4 ? 1.2 : .4 : 0 };
  }

  /* ---------- सामान: छोटी सूचियाँ पहले, हर एक टुकड़ों में तैयार ताकि बीच में लिखी खोज न रुके ---------- */
  var E = { ent: [], gaon: [], ch: [], kal: [] }, HO = {}, KUL = 6, BAD = 0;
  function dheere(L, f, ho) { var i = 0; (function chal() { var t = Date.now(); while (i < L.length && Date.now() - t < 12) { f(L[i], i); i++; } if (i < L.length) setTimeout(chal, 0); else ho(); })(); }
  function aaya(k) { HO[k] = 1; if (ab) dhoondo(ab, 1); if (intezar.length && taiyar()) intezar.splice(0).forEach(function (f) { f(); }); }
  var intezar = [];
  function taiyar() { return HO.ent && HO.gaon && HO.ch && HO.kal && HO.kosh; }
  function bigda(k) { return function () { BAD = 1; SX[k] = SX[k] || []; aaya(k); }; }
  function shuru(d) {
    if (E.on) return; E.on = 1; VJ = { j: d.j || {} }; VER = d.ver || ""; PGH = d.gh || "";
    getJ("/search-ent.json").then(function (a) {
      SX.ent = a; dheere(a, function (x, i) { var k = x[0]; if (k === "sant" && x[1].indexOf("/samaj/") === 0) k = "tas"; if (k === "book" && /\/k\/\d+\/$/.test(x[1])) k = "adh"; var e = khoji(k, x[2], k === "hub" ? "" : x[4], x, i); if (k === "hub") { e.x = ["page", x[1], x[2], x[3]]; e.N = e.N.concat(x[4].split("|").map(naam)); } E.ent.push(e); }, function () { aaya("ent"); });
    }).catch(bigda("ent"));
    getJ("/gaon-khoj.json").then(function (d) { // {t: तहसीलें, z: जिले, g: [[नाम, तहसील, जिला, पेज या 0, दूसरे नाम]]}
      d.j.forEach(function (x, i) { E.ent.push({ k: "page", o: 9000 + i, x: ["page", "/samaj/gaon/#j" + x[1], x[0] === "पाकिस्तान" ? x[0] : "जिला " + x[0], x[2] + " चारण गाँव"], N: [naam(x[0])] }); });
      dheere(d.g, function (x, i) { var t = d.t[x[1]] || "", z = d.z[x[2]] || "", al = x[4] || [], e = { k: "gaon", o: i, x: [al.length && x[5] ? al[0] : x[0], t === z ? "" : t, z, x[3] || 0, i] }; e.N = x[0].split(/\s*[\/(]\s*/).map(function (y) { return y.replace(")", ""); }).filter(function (y) { return y.trim(); }).concat(al).map(naam); e.j = " " + rk(t + " " + z) + " "; E.gaon.push(e); }, function () { aaya("gaon"); });
    }).catch(bigda("gaon"));
    getJ("/data.json").then(function (d) {
      var L = []; d.forEach(function (c) { var e = khoji("ch", c.t, "", c, c.n); E.ch.push(e); c.s.forEach(function (s, si) { s.l.forEach(function (l, li) { L.push([c, s, si, l, li]); }); }); });
      var o = 0, ti = {}; dheere(L, function (z) { var c = z[0], e = mk(z[3]); if (!ti[c.n]) ti[c.n] = rk(c.t).slice(0, 12); e.n = c; e.si = z[2]; e.li = z[4]; e.t = z[3]; e.o = o++; e.top = z[1].k === "टेर" || e.w.trim().indexOf(ti[c.n]) === 0; e.ini = skel(z[3]).split(" ").map(function (w) { return w[0] || ""; }).join(""); IDX.push(e); }, function () { D = d; aaya("ch"); });
    }).catch(bigda("ch"));
    getJ("/kalakar.json").then(function (a) { SX.kn = {}; dheere(a, function (x, i) { SX.kn[x[0]] = x[1]; var e = khoji("kal", x[1], x[0] + " " + (x[2] || ""), x, i); E.kal.push(e); }, function () { aaya("kal"); }); }).catch(bigda("kal"));
    getJ("/kosh.json").then(function (a) { var O = []; dheere(a, function (x, i) { var e = mk(x[0] + " " + x[1]); e.x = x; e.o = i; O.push(e); }, function () { SX.kosh = O; aaya("kosh"); }); }).catch(bigda("kosh"));
  }

  /* ---------- खोज ---------- */
  var VDK = Pothi("/vid/"), CHH = Pothi("/chh/"), KVK = Pothi("/kvk/"), SAH = Pothi("/sah/");
  function halka(c) { var v = (c.yv || []), o = { n: c.n, t: c.t, tags: c.tags, yv: v.slice(0, 1), nv: v.length }; if (c.sy) o.sy = { v: c.sy.v.slice(0, 1) }; return o; } // चिरजा की पंक्ति जितना ही
  function upar(Q) { // सबसे सटीक: हर किस्म एक ही तराज़ू पर → [{v, k, x}]
    var R = [], dekha = {}; function dalo(e, v, r) { R.push({ v: v, k: e.k, x: e.x, o: e.o, r: r }); }
    ["ent", "gaon", "kal"].forEach(function (k) { E[k].forEach(function (e) { var v = darja(e, Q); if (v >= 1.8) dalo(e, v); }); });
    var KL = R.filter(function (r) { return r.k === "kal"; }), sk = KL.reduce(function (m, r) { return Math.max(m, r.v); }, 0); // "नारायणदान": उसी नाम का कम जाना गायक नहीं, भजन-सम्राट पहले
    if (sk >= 3.7) R.forEach(function (r) { if (r.v >= 3.2 && r.v < sk && (r.k === "sant" || r.k === "kal" && r.x[3] >= 40)) r.v = sk; });
    var j = Q.a.f.j, lam = Q.T.length > 1 || j.length > 6; // चिरजा: नाम से, या आधी पंक्ति से
    E.ch.forEach(function (e) { var v = darja(e, Q); if (v >= 1.8) dekha[e.x.n] = { v: v }; });
    if (lam && j.length > 3) IDX.forEach(function (e) { var i = e.j.indexOf(j), v = i === 0 ? 3.2 : i > 0 && (e.w.indexOf(Q.a.f.p) >= 0 || j.length > 7) ? 2.6 : 0, b; if (!v) return; if (e.top) v += .05; b = dekha[e.n.n]; if (!b || b.v < v || !b.e && b.v <= v) dekha[e.n.n] = { v: v, e: e }; });
    E.ch.forEach(function (e) { var b = dekha[e.x.n]; if (b) dalo(e, b.v, b.e ? [b.e.si, b.e.li, b.e.t] : null); });
    if (!R.some(function (r) { return r.v >= 2.5; }) && j.length > 3) { // मिलती वर्तनी: मात्रा छोड़कर, फिर एक-दो अक्षर का फ़र्क़
      var c = cons(Q.a.s.j), h = Q.a.s.j.length > 8 ? 2 : 1;
      ["ent", "gaon", "ch", "kal"].forEach(function (k) { E[k].forEach(function (e) { for (var i = 0, v = 0; i < e.N.length; i++) { var n = e.N[i].s; if (c.length > 2 && cons(n.j) === c) v = 1.75; else { var d = doori(Q.a.s.j, n.j, h); if (d <= h) v = Math.max(v, 1.65 - d * .2); else if (n.j.length > Q.a.s.j.length && Q.a.s.j.length > 4 && doori(Q.a.s.j, n.j.slice(0, Q.a.s.j.length), 1) <= 1) v = Math.max(v, 1.3); } } if (v) dalo(e, v); }); });
    }
    return R.sort(function (a, b) { return b.v - a.v || WT[b.k] - WT[a.k] || a.o - b.o; });
  }
  function rup(r) { return r.k === "ch" ? { k: "ch", c: halka(r.x), r: r.r } : { k: r.k, x: r.x }; }
  function eksaath(R) { // एक ही चीज़ दो सूचियों से आई हो तो एक बार
    var S = {}; return R.filter(function (r) { var u = r.k + "|" + (r.k === "ch" ? r.x.n : r.k === "gaon" ? r.x[4] : r.k === "kal" ? r.x[0] : r.x[1]); if (S[u]) return false; return S[u] = 1; });
  }
  function granth(u, S) { return E.ent.filter(function (e) { return e.k === "book" && e.x[1].indexOf(u) === 0 && !S[e.x[1]]; }).sort(function (a, b) { return (b.x[5] || 0) - (a.x[5] || 0) || a.o - b.o; }); }
  function ankWali(q) { // नंबर वाली खोज: "12", "चिरजा १२", "हरिरस 5"
    var q1 = q.replace(/[०-९]/g, function (c) { return c.charCodeAt(0) - 0x966; }), m = q1.match(/(?:^|\D)(\d{1,3})\D{0,3}$/); if (!m || q1.replace(/\d/g, "").trim().length >= 16) return null;
    return { n: +m[1], q: q1, c: /^\s*(?:चिरजा|चिरजाएँ|chirja|नंबर|number|no\.?|#)?\s*\d+\s*$/i.test(q1) };
  }
  function dhoondo(q, dobara) { // हर हिस्सा तैयार होते ही भेजो; नई खोज आए तो पुरानी वहीं रुके
    var id = q.id, me = ++kram, t = q.q, n = ankWali(t), Q = sawal(t), long = Q.k.j.length > 1; ab = q;
    function b(p, d) { if (me !== kram) return; d = d || {}; d.id = id; d.p = p; bhej(d); }
    function aage(f) { setTimeout(function () { if (me === kram) f(); }, 0); }
    if (n) {
      var T = D && n.c && n.n >= 1 && n.n <= D.length ? [{ k: "num", c: halka(D[n.n - 1]) }] : [], sh = []; if (!n.c) { T = eksaath(upar(Q).filter(function (r) { return r.v >= 3.3; }).concat(upar(sawal(n.q.replace(/\d+/g, " ").trim())).filter(function (r) { return r.v >= 3.7; }))).slice(0, 4).map(rup); } b("top", { R: T });
      var wn = rk(n.q, 0).split(" ").filter(function (w) { return !/^\d+$/.test(w) && !STOP[w]; }); // "हरिरस 5", "देवियांण भुजंगी 3"
      E.ent.forEach(function (e) { (e.x[6] || []).forEach(function (r) { var nm = " " + rk(e.x[2] + " " + r[0], 0) + " ", p = n.n - r[1]; if (p >= 0 && p < r[3] && sh.length < 12 && wn.every(function (w) { return nm.indexOf(" " + w) >= 0; })) sh.push([e.x[1] + (r[2] + p) + "/", e.x[2], r[0] + " " + n.n, "छंद खोलिए"]); }); });
      b("sh", { R: sh, n: sh.length }); ["ch", "vd", "gn", "ka", "kh", "kv"].forEach(function (p) { b(p, { R: [], n: 0 }); }); b("end", { ho: taiyar(), bad: BAD, kuch: T.length + sh.length, num: 1 }); return;
    }
    var R = eksaath(upar(Q)), had = R.length ? R[0].v >= 3.3 ? 2.75 : Math.max(1.2, R[0].v - 1) : 0, U = [], S = {}, pj = 0, G = {};
    R.forEach(function (r) { if (r.v < had || U.length >= 7 || (G[r.k] = (G[r.k] || 0) + 1) > (r.k === "ch" || r.k === "gaon" ? 4 : 3)) return; var u = r.x[1]; if (r.k !== "ch" && r.k !== "kal" && r.k !== "gaon") { if (S[u]) return; S[u] = 1; } U.push(rup(r)); r.lag = 1;
      if (r.k === "sant" && r.v >= 2.8 && !pj) { pj = 1; granth(u, S).slice(0, 4).forEach(function (e) { S[e.x[1]] = 1; U.push({ k: "book", x: e.x, a: 1 }); }); } }); // कवि के ठीक नीचे उनके बड़े ग्रंथ
    var sure = R.length > 0 && R[0].v >= 3.3; b("top", { R: U, ho: taiyar() ? 1 : 0 });
    function baki(k, h) { return R.filter(function (r) { return r.k === k && !r.lag && r.v >= h; }); }
    aage(function () {
      var ch = D ? search(Q.q, sure) : [], bk = baki("kal", 2), bg = baki("gaon", Q.g ? 2 : 2.3); b("ch", { R: ch.map(function (r) { return { c: halka(r.c), r: [r.si, r.li, r.t] }; }), n: ch.length });
      b("ka", { R: bk.slice(0, 40).map(function (r) { return r.x; }), n: bk.length }); b("gn", { R: bg.slice(0, 30).map(function (r) { return r.x; }), n: bg.length });
      aage(function () {
        aage(function () {
          var kh = long && SX.kosh ? find(SX.kosh, Q.k, 0, sure) : [], kuch = U.length + ch.length + kh.length; b("kh", { R: kh.slice(0, 40).map(function (r) { return r.e.x; }), n: kh.length });
          if (taiyar() && !U.length && !ch.length) b("paas", { R: paas(Q) }); else b("paas", { R: [] });
          b("adha", { ho: taiyar() && !long, bad: BAD, kuch: kuch });
          if (!long || !taiyar()) return; // वीडियो और कवि कोश के टुकड़े तभी उतरें जब लिखना रुके
          setTimeout(function () { if (me !== kram) return; var z = 3; function ho() { if (!--z) b("end", { ho: 1, bad: BAD, kuch: kuch }); }
            VDK.khojo(Q.k, sure).then(function (r) { return VDK.lao(r.L.slice(0, 12)).then(function (x) { kuch += r.n; b("vd", { R: x.map(vd), n: r.n, L: r.L.slice(0, 60) }); }); }).catch(function () { BAD = 1; b("vd", { R: [], n: 0 }); }).then(ho);
            SAH.khojo(Q.k, sure).then(function (r) { return SAH.lao(r.L.slice(0, 24)).then(function (x) { kuch += r.n; b("sh", { R: x, n: r.n }); }); }).catch(function () { b("sh", { R: [], n: 0 }); }).then(ho);
            KVK.khojo(Q.k, sure).then(function (r) { return KVK.lao(r.L.slice(0, 12)).then(function (x) { x = x.filter(function (y) { return !y[3]; }); kuch += x.length; b("kv", { R: x, n: r.n }); }); }).catch(function () { b("kv", { R: [], n: 0 }); }).then(ho);
          }, dobara ? 0 : 300);
        });
      });
    });
  }
  function vd(x) { x = x.slice(); x[5] = (SX.kn || {})[x[2]] || ""; return x; }
  function bigr(x) { var o = {}, i; for (i = 0; i < x.length - 1; i++) o[x.slice(i, i + 2)] = 1; return o; }
  function paas(Q) { // कुछ न मिले तो सबसे मिलते-जुलते नाम (दो-दो अक्षर के जोड़ मिलाकर)
    var j = Q.a.s.j, a = bigr(j), n = Object.keys(a).length, o = {}; if (n < 1) return [];
    ["ent", "gaon", "ch", "kal"].forEach(function (k) { E[k].forEach(function (e) { var b = e.N[0].s.bg || (e.N[0].s.bg = bigr(e.N[0].s.j)), c = 0, m = 0, x, v; for (x in b) { m++; if (a[x]) c++; } v = 2 * c / (n + m); if (v > .34) { var nm = k === "ent" ? e.x[2] : k === "ch" ? e.x.t : k === "kal" ? e.x[1] : e.x[0]; if (!(o[nm] >= v)) o[nm] = v; } }); });
    return Object.keys(o).sort(function (x, y) { return o[y] - o[x]; }).slice(0, 6);
  }

  /* ---------- पूरे पाठ की खोज: /khoj/<दो अक्षर>.json (tools/khoj.py), सिर्फ़ माँगे शब्द का टुकड़ा ---------- */
  var KHP = null, KHS = {};
  function khLao(k) {
    var need = {}, W = [k].concat(k.alt || []); W.forEach(function (q) { q.t.forEach(function (t) { t.split(" ").forEach(function (x) { if (x.length > 1 && !(x.slice(0, 2) in KHS)) need[x.slice(0, 2)] = 1; }); }); });
    var L = Object.keys(need).map(function (a) { return fetch(uv("/khoj/" + a + ".json")).then(function (r) { if (r.status === 404) return {}; if (!r.ok) throw 0; return r.json(); }).then(function (d) { KHS[a] = d; }); });
    if (!KHP) L.push(getJ("/khoj/p.json").then(function (d) { KHP = d; })); return Promise.all(L);
  }
  function khMila(q) { // [[पेज, अंक, 1 = हर शब्द पूरा मिला]]: हर शब्द जिस पेज पर हो; पूरा शब्द = 3, शब्द की शुरुआत = 1; शीर्षक में हो तो और ऊपर
    var R = null, N = 0, T = q.t.join(" ").split(" ").filter(function (x) { return x.length > 1; });
    T.forEach(function (t) {
      var S = KHS[t.slice(0, 2)] || {}, m = {}, a, ek = S[t] !== undefined; if (ek) khPata(S[t]).forEach(function (i) { m[i] = 3; });
      if (t.length > 2) for (a in S) if (a !== t && a.indexOf(t) === 0) khPata(S[a]).forEach(function (i) { if (!m[i]) m[i] = 1; });
      if (!ek && t.length < 3 && !Object.keys(m).length) return; // बहुत आम छोटा शब्द, सूची में रखा ही नहीं
      N++; if (!R) R = m; else { var n = {}; for (a in R) if (m[a]) n[a] = R[a] + m[a]; R = n; }
    });
    return Object.keys(R || {}).map(function (i) { return [+i, R[i] + (sco(mk(KHP[i][1]), q) ? 4 : 0), R[i] >= 3 * N ? 1 : 0]; });
  }
  function pura(d) {
    var k = qk(d.pura), sure = E.ent.some(function (e) { return darja(e, sawal(d.pura)) >= 3.3; });
    khLao(k).then(function () {
      var B = {}; [k].concat(k.alt || []).forEach(function (x) { khMila(x).forEach(function (r) { var o = B[r[0]] || [0, 0]; B[r[0]] = [Math.max(o[0], r[1]), Math.max(o[1], r[2])]; }); });
      var L = Object.keys(B).map(function (i) { return [+i, B[i][0], B[i][1]]; }).sort(function (a, b) { return b[2] - a[2] || b[1] - a[1] || a[0] - b[0]; }), P = L.filter(function (r) { return r[2]; }), J = P.length ? L.slice(P.length) : []; if (P.length) L = P;
      function p(r) { return KHP[r[0]]; } bhej({ id: d.id, p: "full", R: L.slice(0, 200).map(p), n: L.length, J: J.slice(0, 100).map(p) }); // J = मिलते-जुलते शब्द वाले, मुड़े हुए
      return CHH.khojo(k, sure).then(function (r) { return CHH.lao(r.L.slice(0, 15)).then(function (x) { bhej({ id: d.id, p: "chh", R: x, n: r.n, L: r.L.slice(0, 60) }); }); });
    }).catch(function () { bhej({ id: d.id, p: "full", bad: 1 }); });
  }

  /* ---------- आवाज़: Google के पाँच अनुमान, जो अपनी सामग्री से सबसे अच्छा मिले वही (v145) ---------- */
  function bolo(d) {
    function chuno() {
      Promise.all(d.bol.map(function (a, i) {
        if (/^\s*(?:चिरजा|नंबर)?\s*[\d०-९]+\s*$/.test(a)) return 30 - i * .8; var Q = sawal(a), v = 0, R, c, o; if (Q.k.j.length < 2) return -9;
        R = upar(Q); if (R.length) v = R[0].v * 4 + WT[R[0].k] * .1; c = search(a); if (c.length) v = Math.max(v, c[0].s * .7); v += Math.min(Q.T.length, 5) * .4 - i * .8;
        if (R.length && R[0].v >= 2.5) return v; o = SX.kosh ? find(SX.kosh, Q.k, 0) : []; if (o.length) v = Math.max(v, o[0].s * .6 - i * .8);
        return Q.T.length < 2 ? v : SAH.khojo(Q.k, 1).then(function (r) { return r.n ? Math.max(v, 8 + Math.min(Q.T.length, 5) * .4 - i * .8) : v; }, function () { return v; }); // हरिरस, देवियांण के छंद की पंक्ति बोली हो
      })).then(function (V) { var m = 0; V.forEach(function (v, i) { if (v > V[m]) m = i; }); bhej({ id: d.id, bol: d.bol[m] }); });
    }
    if (taiyar()) chuno(); else intezar.push(chuno);
  }
  function kaam(d) {
    if (d.shuru) return shuru(d.shuru); if (d.bol) return bolo(d); if (d.pura) return pura(d);
    if (d.lao) return (d.lao === "v" ? VDK : CHH).lao(d.L).then(function (x) { bhej({ id: d.id, R: d.lao === "v" ? x.map(vd) : x }); }, function () { bhej({ id: d.id, bad: 1 }); });
    if (d.q) return dhoondo(d); ab = null; kram++;
  }
  if (typeof window === "undefined") { bhej = function (d) { S.postMessage(d); }; S.onmessage = function (e) { kaam(e.data); }; }
  else window.__kcKH = function (cb) { bhej = cb; return kaam; };
})(self);
