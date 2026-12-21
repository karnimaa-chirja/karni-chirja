/* करणी माँ की चिरजाएँ — app.js (no libraries, works offline) */
(function () {
  var VER = ((document.currentScript && document.currentScript.src) || "").split("v=")[1] || "";
  "use strict";
  var MYGEN = window.__kcGen = (window.__kcGen || 0) + 1; // v24: साथ चलते प्लेयर के लिए app.js बिना रीलोड दोबारा चलता है — पुरानी पीढ़ी चुप
  function live() { return window.__kcGen === MYGEN; }
  function docOn(t, f, o) { document.addEventListener(t, function (e) { if (live()) return f.call(this, e); }, o); }
  function winOn(t, f, o) { window.addEventListener(t, function (e) { if (live()) return f.call(this, e); }, o); }
  var D = null, IDX = [], app = document.getElementById("app");
  var TAGS = ["करणी", "आवड़", "हिंगलाज", "राजल", "देवल", "बायण", "माताजी"];
  var DN = { "करणी": "श्री करणी माँ", "आवड़": "श्री आवड़ माँ", "हिंगलाज": "श्री हिंगलाज माँ", "राजल": "श्री राजल माँ", "देवल": "श्री देवल माँ", "बायण": "श्री बायण माँ", "इंद्र बाईसा": "श्री इंद्र बाईसा", "माताजी": "श्री माताजी" };
  function dn(t) { return DN[t] || t; }
  var st = { tag: "", q: "" };
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };

  /* ---------- ❤️ मेरी पसंद (फ़ोन में ही सेव) ---------- */
  function favs() { try { return JSON.parse(store.get("fav", "[]")) || []; } catch (e) { return []; } }
  /* v34: ❤️ पसंद के वीडियो (प्लेलिस्ट) — फ़ोन में "vfav" */
  function vfavs() { try { return JSON.parse(store.get("vfav", "[]")) || []; } catch (e) { return []; } }
  function vsave(l) { store.set("vfav", JSON.stringify(l.slice(0, 300))); accSync(); }
  function isVfav(v) { return vfavs().some(function (f) { return f.v === v; }); }
  function vitOf(b) { return { v: b.getAttribute("data-v"), k: b.getAttribute("data-k") || "", a: b.getAttribute("data-a") || "", n: b.getAttribute("data-n") || "", t: b.getAttribute("data-t") || "", s: b.getAttribute("data-s") || "" }; }
  function toggleVfav(it) {
    var l = vfavs(), i = -1;
    l.forEach(function (f, j) { if (f.v === it.v) i = j; });
    if (i >= 0) l.splice(i, 1); else l.unshift(it);
    vsave(l); paintVfav();
    if (i >= 0) toast("पसंद के वीडियो से हटाया"); else { toast("❤️ पसंद के वीडियो में जुड़ गया — मेरी पसंद में चलाएँ"); accNudge("fav"); }
    return i < 0;
  }
  function paintVfav() {
    var l = vfavs(), set = {}; l.forEach(function (f) { set[f.v] = 1; });
    [].forEach.call(document.querySelectorAll("button.bj:not(.kplay):not(.lp)"), function (b) {
      var h = b.querySelector(".vfh");
      if (!h) { h = document.createElement("span"); h.className = "vfh"; h.setAttribute("role", "button"); h.setAttribute("aria-label", "पसंद के वीडियो में जोड़ें"); b.appendChild(h); }
      var on = !!set[b.getAttribute("data-v")]; h.textContent = on ? "❤️" : "♡"; h.classList.toggle("on", on);
    });
    var mf = document.getElementById("minif"), m = document.getElementById("mini");
    if (mf && m && m._it) mf.textContent = set[m._it.v] ? "❤️" : "♡";
  }
  window.addEventListener("click", function (e) { // कार्ड का ♡ — वीडियो चलाए बिना सिर्फ़ जोड़े (window-capture: बाकी सब से पहले)
    if (!live()) return;
    var h = e.target.closest && e.target.closest(".vfh"); if (!h) return;
    e.preventDefault(); e.stopImmediatePropagation();
    toggleVfav(vitOf(h.closest("button.bj")));
  }, true);
  var vfObs = new MutationObserver(function () { clearTimeout(vfObs.t); vfObs.t = setTimeout(function () { if (live()) paintVfav(); }, 120); });
  vfObs.observe(document.body, { childList: true, subtree: true });
  setTimeout(paintVfav, 0);
  function isFav(u) { return favs().some(function (f) { return f.u === u; }); }
  function toggleFav(it) {
    var l = favs(), i = -1;
    l.forEach(function (f, j) { if (f.u === it.u) i = j; });
    if (i >= 0) l.splice(i, 1); else l.unshift(it);
    store.set("fav", JSON.stringify(l.slice(0, 500))); accSync(); accNudge("fav");
    toast(i >= 0 ? "पसंद से हटाया" : "❤️ मेरी पसंद में जुड़ गया");
    return i < 0;
  }
  function paintFav(root) {
    var fs_ = document.getElementById("fvs"); if (fs_) fs_.setAttribute("data-fu", location.pathname);
    [].forEach.call((root || document).querySelectorAll("[data-fu]"), function (b) { var on = isFav(b.getAttribute("data-fu")); b.classList.toggle("on", on); b.firstChild.nodeValue = (on ? "❤️" : "♡") + (b.id === "fvs" ? " पसंद" : ""); });
    [].forEach.call((root || document).querySelectorAll("button.fv"), function (b) { var on = isFav(b.getAttribute("data-u")); b.classList.toggle("on", on); b.textContent = on ? "❤️" : "♡"; });
  }
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest("button.fv,[data-fu]");
    if (!b) return;
    e.preventDefault(); e.stopPropagation();
    if (b.id === "fvs") { b.setAttribute("data-fu", location.pathname); b.setAttribute("data-t", document.title.split(" | ")[0]); b.setAttribute("data-s", "साहित्य"); }
    var u = b.getAttribute("data-u") || b.getAttribute("data-fu");
    toggleFav({ u: u, t: b.getAttribute("data-t"), s: b.getAttribute("data-s") || "" });
    paintFav();
  }, true);

  /* ---------- settings ---------- */
  var fs = +store.get("fs", 21);
  var MODE_LAB = { "0": ["🌙", "रात"], "1": ["◐", "काला-सफ़ेद"], "2": ["☀", "सामान्य"] };
  function nextMode() { var m = store.get("dark", "0"); store.set("dark", m === "0" ? "1" : m === "1" ? "2" : "0"); applyPrefs(); }
  docOn("click", function (e) { if (e.target.closest && e.target.closest(".md")) { e.preventDefault(); nextMode(); } });
  function hdr(a, t) {
    return '<header class="top"><a class="back" ' + a + '>‹</a><div class="tt">' + JAI + '<h1>' + esc(t) + '</h1></div>' +
      '<div class="hz"><button class="usb" type="button" aria-label="सब में खोजें">🔍</button><button class="aab" type="button" aria-label="अक्षर और रंग">Aa</button></div></header>';
  }
  /* v40: "Aa" — अक्षर और रंग एक जगह */
  docOn("click", function (e) {
    if (!e.target.closest) return;
    var p = document.getElementById("aap"), m = e.target.closest("[data-md]");
    if (m) { store.set("dark", m.getAttribute("data-md")); applyPrefs(); return; }
    if (e.target.closest(".aab")) {
      if (p) { p.remove(); return; }
      p = document.createElement("div"); p.id = "aap"; p.className = "aap noprint"; p.setAttribute("role", "dialog"); p.setAttribute("aria-label", "अक्षर और रंग");
      p.innerHTML = '<div class="aar"><span>अक्षर</span><button type="button" class="fsm" aria-label="अक्षर छोटे">A−</button><b id="aan"></b><button type="button" class="fsp" aria-label="अक्षर बड़े">A+</button></div><div class="aar aam"><button type="button" data-md="0">☀ दिन</button><button type="button" data-md="1">🌙 रात</button><button type="button" data-md="2">◐ काला-सफ़ेद</button></div>';
      document.body.appendChild(p); applyPrefs(); return;
    }
    if (p && !p.contains(e.target)) p.remove();
  });
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest(".fsm,.fsp"); if (!b) return;
    fs = b.classList.contains("fsp") ? Math.min(34, fs + 2) : Math.max(15, fs - 2); store.set("fs", fs); applyPrefs();
  });
  function applyPrefs() {
    document.documentElement.style.setProperty("--fs", fs + "px");
    var md = store.get("dark", "0"), an = document.getElementById("aan"); if (an) an.textContent = fs;
    [].forEach.call(document.querySelectorAll("[data-md]"), function (b) { b.classList.toggle("on", b.getAttribute("data-md") === md); });
    document.documentElement.classList.toggle("dark", md === "1");
    document.documentElement.classList.toggle("bw", md === "2");
    [].forEach.call(document.querySelectorAll("#dk,.hmd,.tabbar .md"), function (b) { var t = MODE_LAB[md] || MODE_LAB["0"]; if (b.id === "dk" || b.classList.contains("hmd")) { b.textContent = t[0]; b.title = t[1]; } else b.innerHTML = t[0] + "<span>" + t[1] + "</span>"; });
  }
  applyPrefs();

  /* ---------- search keys ---------- */
  var VMAP = { "आ": "अ", "ई": "इ", "ऊ": "उ", "ऐ": "ए", "औ": "ओ", "ऋ": "र", "ण": "न", "ळ": "ल", "ष": "स", "श": "स", "व": "ब" };
  function skel(s) {
    s = s.normalize("NFD").replace(/[\u0900-\u0903\u093A-\u094F\u0951-\u0957\u0962\u0963\u200c\u200d]/g, "");
    s = s.replace(/[आईऊऐऔऋणळषशव]/g, function (c) { return VMAP[c]; });
    return s.replace(/[^\u0900-\u097F ]+/g, " ").replace(/[०-९।॥]/g, " ").replace(/\s+/g, " ").trim();
  }
  var R = { "क": "k", "ख": "k", "ग": "g", "घ": "g", "च": "c", "छ": "c", "ज": "j", "झ": "j", "ट": "t", "ठ": "t", "त": "t", "थ": "t", "ड": "d", "ढ": "d", "द": "d", "ध": "d", "न": "n", "ङ": "n", "ञ": "n", "प": "p", "फ": "p", "ब": "b", "भ": "b", "म": "m", "य": "y", "र": "r", "ल": "l", "स": "s", "ह": "h" };
  function rom(sk) {
    var o = "";
    for (var i = 0; i < sk.length; i++) { var c = sk[i]; o += c === " " ? " " : (R[c] || ""); }
    return squash(o);
  }
  function squash(o) { return o.replace(/(.)\1+/g, "$1").replace(/\s+/g, " ").trim(); }
  function romQ(q) {
    q = q.toLowerCase().replace(/[^a-z ]/g, " ");
    q = q.replace(/([kgcjtdpbs])h/g, "$1").replace(/[wv]/g, "b").replace(/f/g, "p").replace(/z/g, "j").replace(/q/g, "k").replace(/x/g, "ks");
    return squash(q.replace(/[aeiou]/g, ""));
  }
  function initials(sk) { return sk.split(" ").map(function (w) { return w[0] || ""; }).join(""); }
  function buildIndex() {
    IDX = [];
    D.forEach(function (c) {
      c.s.forEach(function (s, si) {
        s.l.forEach(function (l, li) {
          var sk = skel(l);
          IDX.push({ c: c, si: si, li: li, t: l, sk: sk, ro: rom(sk), ini: initials(sk) });
        });
      });
    });
  }
  function search(q) {
    q = q.trim();
    if (!q) return [];
    var res = [], seen = {};
    function add(e, score) {
      var key = e.c.n + "-" + e.si + "-" + e.li;
      if (seen[key] === undefined) { seen[key] = res.length; res.push({ e: e, sc: score }); }
      else if (res[seen[key]].sc < score) res[seen[key]].sc = score;
    }
    var latin = /[a-z]/i.test(q);
    if (latin) {
      var rq = romQ(q); if (!rq) return [];
      var rt = rq.split(" ");
      IDX.forEach(function (e) {
        if (e.ro.indexOf(rq) >= 0) add(e, 3);
        else if (rt.every(function (t) { return e.ro.indexOf(t) >= 0; })) add(e, 2);
      });
    } else {
      var sq = skel(q); if (!sq) return [];
      var toks = sq.split(" ");
      var noMatra = q.normalize("NFD") === q.normalize("NFD").replace(/[\u093A-\u094F]/g, "");
      var iq = (noMatra && (toks.every(function (t) { return t.length === 1; }) || (toks.length === 1 && sq.length >= 2 && sq.length <= 8))) ? sq.replace(/ /g, "") : "";
      var oneLetters = toks.length > 1 && toks.every(function (t) { return t.length === 1; });
      IDX.forEach(function (e) {
        if (iq && iq.length >= 2) {
          if (e.ini.indexOf(iq) === 0) add(e, 5);
          else if (e.ini.indexOf(iq) > 0) add(e, 4);
        }
        if (oneLetters) return;
        if (e.sk.indexOf(sq) >= 0) add(e, 3);
        else if (toks.length > 1 && toks.every(function (t) { return e.sk.indexOf(t) >= 0; })) add(e, 2);
      });
    }
    res.sort(function (a, b) { return b.sc - a.sc || a.e.c.n - b.e.c.n; });
    if (st.tag) res = res.filter(function (r) { return r.e.c.tags.indexOf(st.tag) >= 0; });
    return res.slice(0, 60);
  }

  /* ---------- 🔍 सर्व-खोज: हर पेज के ऊपर — पहले चिरजाएँ, फिर साहित्य, फिर ज्ञान-कोश ---------- */
  var RING = [["श्री करणी माँ", "करणी"], ["श्री आवड़ माँ", "आवड़"], ["श्री हिंगलाज माँ", "हिंगलाज"], ["श्री राजल माँ", "राजल"], ["श्री देवल माँ", "देवल"],
    ["श्री बायण माँ", "बायण"], ["श्री इन्द्रबाईसा", "इन्द्र"], ["श्री सोनल माँ", "सोनल"], ["श्री मोगल माँ", "मोगल"], ["श्री खोडियार माँ", "खोडियार"],
    ["श्री तेमड़ेराय", "तेमड"], ["श्री डूंगरराय", "डूंगरराय"], ["श्री चाळराय", "चाळराय"], ["देशनोक धाम", "देशनोक"], ["महात्मा ईसरदास जी", "ईसरदास"],
    ["हरिरस", "हरिरस"], ["देवियांण", "देवियांण"], ["रातीजगा चिरजा", "रातीजगा"], ["मेहाई महिमा", "मेहाई"], ["बीसहथी माँ", "बीसहथ"]];
  var TYPE_MSG = ["माँ की आराधना खोजें…", "चिरजा का कोई भी शब्द लिखें…", "साहित्य और छंद खोजें…", "कवि या ग्रंथ का नाम…", "जैसे: करणी, देशनोक, हरिरस…"];
  function ringHTML(cls) {
    var one = RING.map(function (r) { return '<button type="button" class="rn" data-q="' + r[1] + '">' + r[0] + '</button>'; }).join("");
    return '<div class="ring ' + (cls || "") + '" aria-label="माँ के नाम"><div class="rt">' + one + one + '</div></div>';
  }
  function runRing(el, dir) { // अपने-आप तेज़ घूमे, छूने पर रुके, हाथ से भी सरके; dir = -1 → उल्टी दिशा
    if (!el || el._r) return; el._r = 1; dir = dir || 1;
    if (dir < 0) setTimeout(function () { el.scrollLeft = el.scrollWidth / 2; }, 0);
    var hold = 0, last = 0;
    function stop() { hold = Date.now() + 2500; }
    el.addEventListener("touchstart", stop, { passive: true }); el.addEventListener("mousedown", stop); el.addEventListener("wheel", stop, { passive: true });
    (function step(t) {
      if (!document.body.contains(el)) return;
      var dt = last ? Math.min(50, t - last) : 16; last = t;
      if (Date.now() > hold) { var half = el.scrollWidth / 2; el.scrollLeft += dir * dt * 0.07; if (el.scrollLeft >= half) el.scrollLeft -= half; else if (el.scrollLeft <= 1) el.scrollLeft += half; }
      requestAnimationFrame(step);
    })(0);
  }
  function typeAnim(inp) { // खोज-पट्टी में अपने-आप टाइप होता संदेश
    var m = 0, i = 0, dir = 1;
    (function tick() {
      if (!document.body.contains(inp)) return;
      if (inp.value) { inp.placeholder = ""; setTimeout(tick, 400); return; }
      var w = TYPE_MSG[m]; i += dir;
      inp.placeholder = "🔍 " + w.slice(0, i);
      if (i >= w.length) { dir = -1; setTimeout(tick, 1300); return; }
      if (i <= 0) { dir = 1; m = (m + 1) % TYPE_MSG.length; }
      setTimeout(tick, dir > 0 ? 70 : 28);
    })();
  }
  var SX = null; // {sah:[...], kosh:[...]}
  function sk2(x) { return skel(String(x)); }
  function loadAll() {
    var ps = [];
    if (!D) ps.push(fetch("/data.json?v=" + VER).then(function (r) { return r.json(); }).then(function (d) { D = d; buildIndex(); }));
    else if (!IDX.length) buildIndex();
    if (!SX) ps.push(Promise.all([fetch("/search-sahitya.json?v=" + VER).then(function (r) { return r.json(); }).catch(function () { return []; }),
      fetch("/kosh.json?v=" + VER).then(function (r) { return r.json(); }).catch(function () { return []; }),
      fetch("/kalakar.json?v=" + VER).then(function (r) { return r.json(); }).catch(function () { return []; }),
      fetch("/search-bhajan.json?v=" + VER).then(function (r) { return r.json(); }).catch(function () { return []; }),
      fetch("/mata.json?v=" + VER).then(function (r) { return r.json(); }).catch(function () { return {}; })]).then(function (a) {
        var KN = {}; a[2].forEach(function (x) { KN[x[0]] = x[1]; }); var MS = {}; Object.keys(a[4]).forEach(function (k) { MS[a[4][k][0]] = a[4][k][2]; });
        SX = { kn: KN, ms: MS, mata: Object.keys(a[4]).map(function (k) { var m = a[4][k]; return { x: [m[0], m[2], m[1]], k: sk2(k + " " + m[2] + " माँ माता मां भजन") }; }),
          bh: a[3].map(function (x) { return { x: x, k: sk2(x[1] + " " + (KN[x[2]] || "") + " " + (MS[x[5]] || "")) }; }), kal: a[2].map(function (x) { return { x: x, k: sk2(x[1] + " " + x[2] + " भजन कलाकार") }; }), sah: a[0].map(function (x) { return { x: x, k: sk2(x[1] + " " + x[2] + " " + x[3]) }; }), kosh: a[1].map(function (x) { return { x: x, k: sk2(x[0] + " " + x[1] + " " + x[2]) }; }) };
      }));
    return Promise.all(ps);
  }
  function openSearch(q0) {
    if (document.querySelector(".usx")) return;
    var o = document.createElement("div"); o.className = "usx";
    o.innerHTML = '<div class="ush"><button class="usc" type="button" aria-label="बंद करें">‹</button><input id="uq" type="search" enterkeyhint="search" autocomplete="off" aria-label="सब में खोजें"></div>' +
      ringHTML("rs") + '<div class="usr" id="usr"><p class="ush2">🪔 चिरजाएँ · ▶ वीडियो · 🙏 माँ · 🎤 कलाकार · 📜 साहित्य · 📚 ज्ञान-कोश — सब एक जगह। ऊपर घूमते नाम दबाएँ या कुछ भी लिखें।</p></div>';
    document.body.appendChild(o); document.documentElement.classList.add("usopen");
    var inp = o.querySelector("#uq"), out = o.querySelector("#usr"), t = null;
    typeAnim(inp); runRing(o.querySelector(".ring"));
    function close() { o.remove(); document.documentElement.classList.remove("usopen"); }
    o.querySelector(".usc").onclick = close;
    o.addEventListener("click", function (e) {
      var uj = e.target.closest("[data-usj]"); if (uj) { var ue = document.getElementById(uj.getAttribute("data-usj")); if (ue) ue.scrollIntoView({ block: "start" }); return; }
      var r = e.target.closest(".rn"); if (r) { inp.value = r.getAttribute("data-q"); run(); }
      if (e.target.closest("a") || e.target.closest("button.bj")) setTimeout(close, 0);
    });
    function run() {
      var q = inp.value.trim();
      if (q.length < 1) { out.innerHTML = ""; return; }
      out.innerHTML = '<p class="ush2">खोज रहे हैं…</p>';
      loadAll().then(function () {
        if (inp.value.trim() !== q) return;
        var oldTag = st.tag; st.tag = ""; var ch = search(q); st.tag = oldTag;
        var seen = {}, chs = [];
        ch.forEach(function (r) { if (!seen[r.e.c.n]) { seen[r.e.c.n] = 1; chs.push(r); } });
        var dev = Object.keys(DN).filter(function (k) { return q.indexOf(k) >= 0 || k.indexOf(q) === 0; })[0];
        var sq = skel(q), toks = sq.split(" ").filter(Boolean);
        function hit(k) { return toks.length && toks.every(function (w) { return k.indexOf(w) >= 0; }); }
        var sh = SX.sah.filter(function (e) { return hit(e.k); }).slice(0, 40), kh = SX.kosh.filter(function (e) { return hit(e.k); }).slice(0, 60);
        var h = "";
        SX.kal.filter(function (e) { return hit(e.k); }).forEach(function (e) { var x = e.x; h += '<a class="card srow" href="/kalakar/' + esc(x[0]) + '/">' + (x[4] ? '<img class="kav sm" src="https://i.ytimg.com/vi/' + x[4] + '/mqdefault.jpg" alt="" loading="lazy">' : '<span class="n">🎤</span>') + '<span class="ax"><b>' + esc(x[1]) + '</b><small>' + esc(x[2]) + ' · ' + x[3] + ' वीडियो</small></span><i class="cv">›</i></a>'; });
        SX.mata.filter(function (e) { return hit(e.k); }).forEach(function (e) { var x = e.x; h += '<a class="card srow" href="/mata/' + x[0] + '/"><span class="n">🙏</span><span class="ax"><b>' + esc(x[1]) + ' — पूरा पेज</b><small>चिरजाएँ · कलाकार · ' + x[2] + ' वीडियो</small></span><i class="cv">›</i></a>'; });
        h += '<h3 class="ugh" id="us1">🪔 चिरजाएँ <small>' + chs.length + '</small></h3>' + (chs.length ? '<ul class="list card">' + chs.slice(0, 25).map(function (r) { return row(r.e.c, r.e.t, "/c/" + r.e.c.n + "/?l=" + r.e.si + "-" + r.e.li); }).join("") + "</ul>" : '<p class="ush2">चिरजाओं में नहीं मिला।</p>');
        var bh = SX.bh.filter(function (e) { return hit(e.k); });
        var bli = bh.slice(0, 40).map(function (e) { var x = e.x, a = SX.kn[x[2]] || "";
          return '<li><button class="bj bjl" type="button" data-v="' + x[0] + '" data-k="' + esc(x[2]) + '" data-a="' + esc(a) + '" data-n="' + (x[4] || "") + '" data-t="' + esc(x[1]) + '"' + (x[3] ? ' data-s="' + x[3] + '"' : "") + '><img class="bjt" src="https://i.ytimg.com/vi/' + x[0] + '/mqdefault.jpg" alt="" loading="lazy"><span><span class="t">' + esc(x[1]) + '</span><span class="tags">🎤 ' + esc(a) + (x[5] ? " · " + esc(SX.ms[x[5]] || "") : "") + '</span></span></button></li>'; });
        if (bh.length) h += '<h3 class="ugh" id="us2">▶ वीडियो <small>' + bh.length + '</small></h3><div class="card kbx"><ul class="list">' + bli.slice(0, 6).join("") + '</ul>' + (bli.length > 6 ? '<details class="kdx"><summary>और ' + (bli.length - 6) + ' वीडियो</summary><ul class="list">' + bli.slice(6).join("") + '</ul></details>' : "") + '</div>';
        h += '<h3 class="ugh" id="us3">📜 साहित्य <small>' + sh.length + '</small></h3>' + (sh.length ? '<ul class="list card">' + sh.map(function (e) { var x = e.x; return '<li><a href="' + esc(x[0]) + '"><span class="n">📜</span><span><span class="t">' + esc(x[2]) + ' — ' + esc(x[1]) + '</span><span class="hit">' + esc(x[3].slice(0, 90)) + '</span></span><i class="cv">›</i></a></li>'; }).join("") + "</ul>" : '<p class="ush2">साहित्य में नहीं मिला।</p>');
        h += '<h3 class="ugh" id="us4">📚 ज्ञान-कोश <small>' + kh.length + '</small></h3>' + (kh.length ? '<ul class="list card klist">' + kh.map(function (e) { var r = e.x; return kRow([r[0], r[1], r[2], r[3], r[4]]); }).join("") + "</ul>" : '<p class="ush2">ज्ञान-कोश में नहीं मिला।</p>');
        out.innerHTML = '<div class="hub usj">' + [["चिरजाएँ", chs.length, 1], ["वीडियो", bh.length, 2], ["साहित्य", sh.length, 3], ["कोश", kh.length, 4]].filter(function (x) { return x[1]; }).map(function (x) { return '<button type="button" data-usj="us' + x[2] + '">' + x[0] + ' <small>' + x[1] + '</small></button>'; }).join("") + '</div>' + h; paintFav(out);
      });
    }
    inp.addEventListener("input", function () { clearTimeout(t); t = setTimeout(run, 200); });
    if (q0) { inp.value = q0; run(); } else setTimeout(function () { inp.focus(); }, 50);
    loadAll();
  }
  function addSearchBtn() {
    [].forEach.call(document.querySelectorAll(".top .hz"), function (hz) {
      if (hz.querySelector(".usb")) return;
      var b = document.createElement("button"); b.className = "usb"; b.type = "button"; b.setAttribute("aria-label", "सब में खोजें"); b.textContent = "🔍";
      hz.insertBefore(b, hz.firstChild);
    });
    var tw = document.getElementById("tw");
    if (tw && !tw._t) { tw._t = 1; var m = 0, i = 0, dir = 1; (function tk() { if (!document.body.contains(tw)) return; var w = TYPE_MSG[m]; i += dir; tw.textContent = w.slice(0, Math.max(1, i)); if (i >= w.length) { dir = -1; setTimeout(tk, 1300); return; } if (i <= 0) { dir = 1; m = (m + 1) % TYPE_MSG.length; } setTimeout(tk, dir > 0 ? 70 : 28); })(); }
    var rh = document.getElementById("ringh"); if (rh && !rh.firstChild) { rh.innerHTML = ringHTML(); runRing(rh.querySelector(".ring")); }
    var rk = document.querySelector("#ringk .ring"); if (rk) runRing(rk, -1);
    var hf = document.getElementById("hfav"); if (hf && !hf._d) { hf._d = 1; var fl = favs();
      if (fl.length) hf.innerHTML = '<div class="sech"><h2>❤️ मेरी पसंद</h2><a href="/pasand/">सभी ' + fl.length + ' ›</a></div><ul class="list card klist">' + fl.slice(0, 5).map(function (f) { var ext = /^https?:/.test(f.u);
        return '<li><a href="' + esc(f.u) + '"' + (ext ? ' target="_blank" rel="noopener"' : "") + '><span class="n">' + (/^\/c\//.test(f.u) ? "🪔" : /^\/sahitya\//.test(f.u) ? "📜" : "📚") + '</span><span><span class="t">' + esc(f.t || f.u) + '</span><span class="tags">' + esc(f.s || "") + '</span></span><i class="cv">›</i></a></li>'; }).join("") + '</ul>'; }
  }
  docOn("click", function (e) {
    if (e.target.closest && e.target.closest(".usb,.usbig")) { e.preventDefault(); openSearch(); return; }
    var r = e.target.closest && e.target.closest("#ringh .rn");
    if (r) { var q = r.getAttribute("data-q"); var sl = MSL[q] || { "इन्द्र": "indra-baisa", "सोनल": "sonal", "मोगल": "mogal", "खोडियार": "khodiyar" }[q]; if (sl) goTo("/mata/" + sl + "/"); else if (q === "ईसरदास") goTo("/sahitya/isardas-ji/"); else if (q === "हरिरस") goTo("/sahitya/isardas-ji/hariras/"); else if (q === "देवियांण") goTo("/sahitya/isardas-ji/deviyaan/"); else openSearch(q); }
  });

  /* ---------- 📲 WhatsApp पर भेजें / कॉपी: पूरा पाठ + साइट का लिंक ---------- */
  var WASVG = '<svg viewBox="0 0 24 24" width="22" height="22"><path fill="#fff" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.1.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .2-1.2c-.1-.1-.3-.2-.5-.3Z"/></svg>';
  var SIG = "\n\n— 🙏 करणी माँ की चिरजाएँ व चारण साहित्य\n" + location.origin + "\nसंकलन: विक्रम चारण · सुझाव: 9509553600";
  /* v29: हर संदेश में लिंक सबसे ऊपर — लंबे ग्रंथ में भी लिंक नीचे न दबे */
  var INV = "🌺 हरिरस · देवियांण · करणी माँ की चिरजाएँ — महात्मा ईसरदास जी व चारण साहित्य, सब एक जगह, निःशुल्क। पढ़ें, सुनें, आगे भेजें:\n";
  function capT(x, n) { x = (x || "").trim(); if (x.length <= n) return x; var c = x.slice(0, n), i = c.lastIndexOf("\n"); return (i > n * 0.5 ? c.slice(0, i) : c) + "\n…"; }
  function msg(it) {
    var u = location.origin + it.u;
    return "🙏 *" + it.t.trim() + "*\n👉 " + u + "\n\n" + (it.x ? capT(it.x, it.cap || 900) + "\n\n" : "") +
      "📖 पूरा पढ़ें" + (it.au ? " व सुनें" : "") + ": " + u + "\n\n" + INV + location.origin + "/\nसंकलन: विक्रम चारण · सुझाव: 9509553600";
  }
  function chirjaItem(n) {
    var c = D[n - 1];
    return { u: "/c/" + n + "/", t: "चिरजा " + n + " — " + c.t + " (" + c.tags.map(dn).join(", ") + ")", x: c.s.map(function (s) { return s.l.join("\n"); }).join("\n\n"), cap: 1600 };
  }
  function chirjaText(c, n) { return msg(chirjaItem(n)); }
  function copyText(t) {
    try { if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(t); } catch (e) {}
    return new Promise(function (ok) { var a = document.createElement("textarea"); a.value = t; a.style.position = "fixed"; a.style.opacity = "0"; document.body.appendChild(a); a.select(); try { document.execCommand("copy"); } catch (e) {} a.remove(); ok(); });
  }
  function shareText(t, how) {
    var p = copyText(t);
    if (how === "cp") { Promise.resolve(p).then(function () { toast("📋 पाठ और लिंक कॉपी हो गया — कहीं भी पेस्ट करें"); }, function () { toast("कॉपी नहीं हो पाया"); }); return; }
    toast("📋 कॉपी हो गया · WhatsApp खुल रहा है…");
    location.href = "https://wa.me/?text=" + encodeURIComponent(t);
  }
  function sahText(a) {
    var lab = (a.querySelector(".ctitle") || {}).textContent || document.title.split(" | ")[0];
    var book = (document.querySelector(".top .hsub") || {}).textContent || "";
    var st = a.querySelector(".st.mool") || a.querySelector(".st");
    var body = "";
    if (st) { var cl = st.cloneNode(true); [].forEach.call(cl.querySelectorAll("sup"), function (x) { x.remove(); }); body = [].map.call(cl.querySelectorAll(".ln"), function (x) { return x.textContent.trim(); }).filter(Boolean).join("\n") || cl.textContent.trim(); }
    return msg({ u: a.getAttribute("data-u") || location.pathname, t: lab.trim() + (book ? " — " + book.trim() : ""), x: body, au: !!document.querySelector(".aplay") });
  }
  function lns(el, sel) {
    return [].map.call(el.querySelectorAll(sel), function (x) { var c = x.cloneNode(true); [].forEach.call(c.querySelectorAll("sup"), function (y) { y.remove(); }); return c.textContent.replace(/\s+/g, " ").trim(); }).filter(Boolean).join("\n");
  }
  function pageX() { var r = document.querySelector(".rread"); return r ? lns(r, ".ln, .pl").split("\n").slice(0, 16).join("\n") : ""; }
  function itemOf(b) {
    var rc = b && b.closest && b.closest(".rc");
    if (rc) { var a = rc.querySelector(".rcn"), bt = (document.querySelector(".binfo h2") || {}).textContent || ""; return { u: a.getAttribute("href"), t: a.querySelector("b").textContent + " — " + bt, x: lns(rc, ".ln"), au: !!document.querySelector(".aplay") }; }
    var sh = b && b.closest && b.closest("[data-su]");
    if (sh) { var u = sh.getAttribute("data-su"); return { u: u, t: sh.getAttribute("data-st") || "", x: location.pathname === u ? pageX() : "", au: location.pathname === u && !!document.querySelector(".aplay") }; }
    var art = b && b.closest && b.closest("article");
    if (art) return artItem(art);
    return pageItem();
  }
  function artItem(art) {
    var n = +art.getAttribute("data-n");
    if (n && D) return chirjaItem(n);
    var lab = (art.querySelector(".ctitle") || {}).textContent || "", book = (document.querySelector(".top .hsub") || {}).textContent || "";
    return { u: art.getAttribute("data-u") || location.pathname, t: lab + (book ? " — " + book : ""), x: lns(art, ".st.mool .ln"), au: !!document.querySelector(".aplay") };
  }
  function pageItem() {
    var p = location.pathname, m = p.match(/^\/c\/(\d+)\/?$/);
    if (m && D && D[+m[1] - 1]) return chirjaItem(+m[1]);
    var ar = document.querySelector("article .st.mool"); if (ar) return artItem(ar.closest("article"));
    var sh = document.querySelector(".binfo [data-su]"); if (sh) return itemOf(sh);
    var h = (document.querySelector(".top h1") || {}).textContent || document.title.split(" | ")[0], sub = (document.querySelector(".top .hsub") || {}).textContent || "";
    if (p === "/") h = "करणी माँ की चिरजाएँ — जागरण में सब साथ गाएँ";
    return { u: p, t: h + (sub ? " — " + sub : ""), x: (document.querySelector('meta[name="description"]') || {}).content || "" };
  }
  /* ---------- 📤 शेयर-पत्र: WhatsApp · दूसरे ऐप · लिंक · पाठ · QR ---------- */
  var QRQ = null;
  function loadQR(cb) {
    if (window.qrcode) return cb();
    if (QRQ) { QRQ.push(cb); return; }
    QRQ = [cb]; var sc = document.createElement("script"); sc.src = "/qr.js?v=" + VER;
    sc.onload = function () { var q = QRQ; QRQ = null; q.forEach(function (f) { f(); }); };
    sc.onerror = function () { QRQ = null; toast("QR नहीं बना — नेट जाँचें"); };
    document.head.appendChild(sc);
  }
  function qrOf(url) { var q = qrcode(0, "M"); q.addData(url); q.make(); return q; }
  function closeShs() { var w = document.getElementById("shs"); if (w) w.remove(); document.documentElement.classList.remove("shsopen"); }
  function openShs(it) {
    closeShs();
    var site = false, w = document.createElement("div"); w.id = "shs"; w.className = "shs noprint"; w.setAttribute("role", "dialog"); w.setAttribute("aria-label", "शेयर करें");
    w.innerHTML = '<div class="shb"><button class="mb shx" type="button" aria-label="बंद करें">✕</button><div class="shh">📤 ज्ञान आगे बढ़ाइए</div>' +
      '<div class="sht"></div><div class="qrw"><div class="qrb"></div><small>📱 स्कैन करें — पढ़ें, सुनें, आगे भेजें</small></div><div class="shu"></div>' +
      '<div class="sha"><button type="button" data-o="wa" class="o wa">' + WASVG + '<span>WhatsApp</span></button>' +
      (navigator.share ? '<button type="button" data-o="ns" class="o">📲<span>दूसरे ऐप</span></button>' : "") +
      '<button type="button" data-o="cl" class="o">🔗<span>लिंक कॉपी</span></button><button type="button" data-o="ct" class="o">📋<span>पाठ कॉपी</span></button>' +
      '<button type="button" data-o="qp" class="o">🖼️<span>QR फ़ोटो</span></button></div>' +
      '<label class="qsite"><input type="checkbox" id="qsite"> पूरी साइट का QR (मुख्य पेज)</label></div>';
    document.body.appendChild(w); document.documentElement.classList.add("shsopen");
    function cur() { return site ? { u: "/", t: "करणी माँ की चिरजाएँ — हरिरस, देवियांण व चारण साहित्य", x: "" } : it; }
    function paint() {
      var c = cur(), url = location.origin + c.u;
      w.querySelector(".sht").textContent = c.t; w.querySelector(".shu").textContent = url.replace(/^https?:\/\//, "");
      var qb = w.querySelector(".qrb"); qb.innerHTML = '<span class="qwait">QR बन रहा है…</span>';
      loadQR(function () { try { qb.innerHTML = qrOf(url).createSvgTag({ cellSize: 6, margin: 2, scalable: true }); } catch (e) { qb.textContent = "QR नहीं बना"; } });
    }
    paint();
    w.querySelector("#qsite").onchange = function () { site = this.checked; paint(); };
    w.addEventListener("click", function (e) {
      if (e.target === w || e.target.closest(".shx")) { closeShs(); return; }
      var o = e.target.closest("[data-o]"); if (!o) return;
      var c = cur(), t = msg(c), url = location.origin + c.u, k = o.getAttribute("data-o");
      ga("share", { method: { wa: "whatsapp", ns: "apps", cl: "link", ct: "text", qp: "qr_photo" }[k] || k, item_id: c.u });
      if (k === "wa") shareText(t, "wa");
      else if (k === "ns") navigator.share({ text: t }).catch(function () {});
      else if (k === "cl") copyText(url).then(function () { toast("🔗 लिंक कॉपी हो गया"); }, function () { toast("कॉपी नहीं हो पाया"); });
      else if (k === "ct") shareText(t, "cp");
      else if (k === "qp") loadQR(function () { qrPhoto(c, url, t); });
    });
  }
  function qrPhoto(c, url, t) {
    var q = qrOf(url), n = q.getModuleCount(), W = 1080, H = 1350, cv = document.createElement("canvas"); cv.width = W; cv.height = H;
    var x = cv.getContext("2d"), F = getComputedStyle(document.body).fontFamily;
    x.fillStyle = "#fbf3e4"; x.fillRect(0, 0, W, H);
    var g = x.createLinearGradient(0, 0, W, 300); g.addColorStop(0, "#5a1408"); g.addColorStop(1, "#a8441a"); x.fillStyle = g; x.fillRect(0, 0, W, 300);
    x.textAlign = "center"; x.fillStyle = "#ffd27a"; x.font = "600 34px " + F; x.fillText("जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़", W / 2, 70);
    x.fillStyle = "#fff"; x.font = "800 66px " + F; x.fillText("करणी माँ की चिरजाएँ", W / 2, 165);
    x.fillStyle = "#fde7c4"; x.font = "500 36px " + F; x.fillText("हरिरस · देवियांण · चारण साहित्य", W / 2, 230);
    x.fillStyle = "#5a1408"; x.font = "800 50px " + F;
    var words = c.t.split(" "), lines = [], ln = "";
    words.forEach(function (wd) { var tt = ln ? ln + " " + wd : wd; if (x.measureText(tt).width > W - 120 && ln) { lines.push(ln); ln = wd; } else ln = tt; });
    if (ln) lines.push(ln); lines = lines.slice(0, 2);
    lines.forEach(function (l, i) { x.fillText(l, W / 2, 380 + i * 62); });
    var top = 380 + lines.length * 62 - 10, box = 620, bx = (W - box) / 2;
    x.fillStyle = "#fff"; x.shadowColor = "rgba(90,20,8,.25)"; x.shadowBlur = 30; x.fillRect(bx, top, box, box); x.shadowBlur = 0;
    var cell = Math.floor((box - 60) / n), off = bx + (box - cell * n) / 2, offy = top + (box - cell * n) / 2;
    x.fillStyle = "#2a0f08";
    for (var r = 0; r < n; r++) for (var cc = 0; cc < n; cc++) if (q.isDark(r, cc)) x.fillRect(off + cc * cell, offy + r * cell, cell, cell);
    x.fillStyle = "#5a1408"; x.font = "700 40px " + F; x.fillText("📱 स्कैन करें — पढ़ें, सुनें, आगे भेजें 🙏", W / 2, top + box + 70);
    x.fillStyle = "#7a5a4a"; x.font = "500 30px " + F; x.fillText(url.replace(/^https?:\/\//, ""), W / 2, top + box + 120);
    x.fillText("संकलन: विक्रम चारण · 9509553600", W / 2, H - 40);
    cv.toBlob(function (bl) {
      var f = null; try { f = new File([bl], "karni-chirja-qr.png", { type: "image/png" }); } catch (e) {}
      if (f && navigator.canShare && navigator.canShare({ files: [f] })) { navigator.share({ files: [f], text: t }).catch(function () {}); return; }
      var a = document.createElement("a"); a.href = URL.createObjectURL(bl); a.download = "karni-chirja-qr.png"; document.body.appendChild(a); a.click(); a.remove(); toast("🖼️ QR फ़ोटो सेव हो गई");
    }, "image/png");
  }
  function decorShr(root) {
    [].forEach.call((root || document).querySelectorAll(".shr:empty"), function (d) {
      d.innerHTML = '<button class="ib wa" type="button" data-sh="wa" aria-label="WhatsApp पर भेजें">' + WASVG + '</button><button class="ib" type="button" data-sh="sheet" aria-label="शेयर — लिंक, QR, दूसरे ऐप">📤</button>';
    });
  }
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-sh]"); if (!b) return;
    e.preventDefault();
    var it = itemOf(b);
    if (b.getAttribute("data-sh") === "wa") { ga("share", { method: "whatsapp", item_id: it.u }); shareText(msg(it), "wa"); } else { ga("share", { method: "sheet", item_id: it.u }); openShs(it); }
  });
  function decorateSah(root) {
    [].forEach.call((root || document).querySelectorAll("[data-flow] article, .sflow article"), function (a) {
      var h = a.querySelector(".ahead"); if (!h || h.querySelector(".wa")) return;
      if (!a.getAttribute("data-u")) a.setAttribute("data-u", location.pathname);
      var w = document.createElement("span"); w.className = "abt";
      w.innerHTML = '<button class="ib wa" data-sa="wa" aria-label="WhatsApp पर भेजें">' + WASVG + '</button><button class="ib" data-sh="sheet" aria-label="शेयर — लिंक, QR, दूसरे ऐप">📤</button>';
      h.appendChild(w);
    });
  }
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-sa]"); if (!b) return;
    shareText(sahText(b.closest("article")), b.getAttribute("data-sa"));
  });

  /* 📊 v32: Google Analytics घटनाएँ (gtag हो तभी) */
  function ga(name, p) { try { if (window.gtag) window.gtag("event", name, p || {}); } catch (e) {} }
  /* ---------- 👤 v35 अपना खाता (मोबाइल + PIN) — Firebase, ज़रूरत पर ही लोड ---------- */
  function fbReady(cb) {
    if (!window.KC_FB) { toast("खाते की सुविधा जल्दी शुरू होगी 🙏"); return; }
    if (window.KCFB) return cb(window.KCFB);
    window.addEventListener("kcfb", function () { cb(window.KCFB); }, { once: true });
    if (!document.getElementById("fbjs")) { var sc = document.createElement("script"); sc.id = "fbjs"; sc.src = "/fb.js?v=" + VER; sc.onerror = function () { toast("नेट जाँचें"); sc.remove(); }; document.head.appendChild(sc); }
  }
  function me() { try { return JSON.parse(store.get("kcuser", "null")); } catch (e) { return null; } }
  function setMe(u) { store.set("kcuser", u ? JSON.stringify(u) : "null"); paintAccBar(); }
  function mask(p) { return p ? p.slice(0, 2) + "••••" + p.slice(6) : ""; }
  function union(a, b, k) { var seen = {}, out = []; (a || []).concat(b || []).forEach(function (x) { if (x && x[k] && !seen[x[k]]) { seen[x[k]] = 1; out.push(x); } }); return out; }
  var syncT = null;
  function accSync() {
    var u = me(); if (!u || !window.KC_FB) return;
    clearTimeout(syncT); syncT = setTimeout(function () { fbReady(function (F) { F.save(u.phone, { fav: favs().slice(0, 500), vfav: vfavs().slice(0, 300) }).catch(function () {}); }); }, 1500);
  }
  function accMerge(F, phone, d) { // फ़ोन की और खाते की पसंद मिलाओ — कुछ नहीं मिटता
    var f = union(favs(), d.fav, "u").slice(0, 500), v = union(vfavs(), d.vfav, "v").slice(0, 300);
    store.set("fav", JSON.stringify(f)); store.set("vfav", JSON.stringify(v));
    setMe({ phone: phone, name: d.name, village: d.village || "" });
    F.save(phone, { fav: f, vfav: v }).catch(function () {});
    paintFav(); paintVfav(); var pb = document.getElementById("pasand"); if (pb && pb.__draw) pb.__draw();
  }
  var ERR = { "auth/email-already-in-use": "यह नंबर पहले से जुड़ा है — \"खाता खोलें\" में अपना PIN डालिए।", "auth/invalid-credential": "मोबाइल नंबर या PIN सही नहीं है।", "auth/wrong-password": "PIN सही नहीं है।", "auth/user-not-found": "इस नंबर से कोई खाता नहीं — \"नया खाता\" बनाइए।", "auth/too-many-requests": "बहुत बार कोशिश हुई — थोड़ी देर बाद फिर कीजिए।", "auth/network-request-failed": "नेट नहीं चल रहा — जाँचकर फिर कीजिए।", "auth/operation-not-allowed": "खाते अभी चालू नहीं हुए — विक्रम जी को बताइए।", "auth/requires-recent-login": "सुरक्षा के लिए एक बार बाहर निकलकर फिर खाता खोलें, फिर मिटाएँ।", "permission-denied": "अनुमति नहीं मिली — विक्रम जी को बताइए।" };
  function errMsg(e) { return ERR[e && e.code] || ("कुछ गड़बड़ हुई (" + ((e && e.code) || "?") + ")"); }
  /* v37: चारण सरदारों के गाँव — सुझाव और चलते उदाहरण */
  var GAON = ["झनकली", "बालेवा", "हरसानी", "सुरा", "दूदाबेरी", "भादरेश", "जाफली कल्ला", "जाफली खुर्द", "देवका", "राजडाल", "खोड़ाल", "धारवी", "मेहरेरी", "आरंग", "चौचरा", "रातकोडीया", "भियाड़", "शेखेका गांव", "सांगड", "कोड़ा", "रामा", "सुमलियाई", "सिरवा", "जैसलमेर शहर", "बाड़मेर शहर", "बिजासर", "ओगला", "पनोरिया", "साता", "तड़ला", "सुवागी", "रोड़िया", "गडरारोड", "भोजारिया"];
  function typePh(inp) { // placeholder में "टक-टक" टाइप होता उदाहरण; लिखना शुरू करते ही रुके
    var kind = inp.getAttribute("data-tp"), words, wi = 0, ci = 0, del = false;
    if (kind === "gaon") { words = GAON.slice(); for (var j = words.length - 1; j > 0; j--) { var r = Math.floor(Math.random() * (j + 1)), x = words[j]; words[j] = words[r]; words[r] = x; } words.push("…या अपना गाँव लिखिए"); }
    else if (kind === "phone") words = ["9 8 7 6 5 4 3 2 1 0", "अपना 10 अंकों का नंबर"];
    else words = ["● ● ● ● ● ●", "अपनी पसंद के 6 अंक"];
    (function tick() {
      if (!document.body.contains(inp)) return;
      if (inp.value) { inp.placeholder = ""; return setTimeout(tick, 800); }
      var w = words[wi % words.length], ch = Array.from(w);
      if (!del) { ci++; inp.placeholder = ch.slice(0, ci).join("") + "│"; if (ci >= ch.length) { del = true; inp.placeholder = w; return setTimeout(tick, 1400); } return setTimeout(tick, kind === "gaon" ? 110 : 160); }
      ci--; inp.placeholder = ch.slice(0, Math.max(0, ci)).join(""); if (ci <= 0) { del = false; wi++; return setTimeout(tick, 300); } setTimeout(tick, 40);
    })();
  }
  function closeAcc() { var w = document.getElementById("acc"); if (w) w.remove(); document.documentElement.classList.remove("shsopen"); }
  function welcome(box, u, cb) {
    box.innerHTML = '<div class="wlc"><div class="wjai">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</div><div class="wpad">पधारो सा 🙏</div><div class="wname"></div><div class="wvil"></div><div class="wph"></div></div>';
    var t = (u.name || "") + " हुकुम", i = 0, el = box.querySelector(".wname");
    (function ty() { el.textContent = t.slice(0, ++i); if (i < t.length) setTimeout(ty, 70); else { box.querySelector(".wvil").textContent = u.village ? "🏡 " + u.village : ""; box.querySelector(".wph").textContent = "📱 " + mask(u.phone); if (cb) setTimeout(cb, 900); } })();
  }
  function openAcc(mode) {
    closeShs(); closeAcc();
    var u = me(), w = document.createElement("div"); w.id = "acc"; w.className = "shs noprint"; w.setAttribute("role", "dialog");
    w.innerHTML = '<div class="shb acb"><button class="mb shx" type="button" aria-label="बंद करें">✕</button><div class="acbody"></div></div>';
    document.body.appendChild(w); document.documentElement.classList.add("shsopen");
    var B = w.querySelector(".acbody");
    w.addEventListener("click", function (e) { if (e.target === w || e.target.closest(".shx")) closeAcc(); });
    function form(tab) {
      B.innerHTML = '<div class="shh">👤 अपना खाता</div><p class="acwhy">आपकी पसंद, प्लेलिस्ट और रुचि हमेशा सुरक्षित — फ़ोन बदलें तब भी।</p>' +
        '<div class="ptabs"><button type="button" data-at="new" class="' + (tab === "new" ? "on" : "") + '">✨ नया खाता</button><button type="button" data-at="in" class="' + (tab === "in" ? "on" : "") + '">🔑 खाता खोलें</button></div>' +
        '<form class="acf" autocomplete="on">' + (tab === "new" ? '<label>शुभ नाम<input name="name" required maxlength="60" autocomplete="name" placeholder="आपका शुभ नाम लिखिए"></label><label>गाँव / ठिकाना<input name="village" maxlength="80" list="gaonlist" data-tp="gaon" placeholder="अपना गाँव"></label><datalist id="gaonlist">' + GAON.map(function (g) { return '<option value="' + g + '">'; }).join("") + '</datalist>' : "") +
        '<label>मोबाइल नंबर<input name="phone" required data-tp="phone" inputmode="tel" maxlength="16" autocomplete="tel-national" placeholder="10 अंकों का नंबर"></label>' +
        '<label>' + (tab === "new" ? "अपना 6 अंकों का PIN बनाइए" : "6 अंकों का PIN") + '<input name="pin" required data-tp="pin" inputmode="numeric" type="password" maxlength="6" autocomplete="' + (tab === "new" ? "new-password" : "current-password") + '" placeholder="••••••"></label>' +
        (tab === "new" ? '<label>PIN दोबारा<input name="pin2" required inputmode="numeric" type="password" maxlength="6" autocomplete="new-password" placeholder="••••••"></label>' : "") +
        '<button class="acgo" type="submit">' + (tab === "new" ? "✨ खाता बनाएँ" : "🔑 खाता खोलें") + '</button><div class="acerr"></div>' +
        '<p class="acnote">' + (tab === "new" ? "PIN आपका ताला है — याद रखिए। खाता बनाने पर आपका नाम, गाँव और मोबाइल नंबर संकलनकर्ता विक्रम चारण जी के पास रहेगा; वे समाज, जागरण व नई रचनाओं की सूचना के लिए आपसे संपर्क कर सकते हैं। यह जानकारी किसी और को नहीं दी जाती।" : "PIN भूल गए? <a href=\"https://wa.me/919509553600?text=" + encodeURIComponent("जय माँ करणी, चिरजा साइट पर मेरा PIN भूल गया, नंबर: ") + "\">WhatsApp कीजिए</a> — पुरानी पसंद नए PIN के साथ वापस मिल जाएगी।") + '</p></form>';
      B.querySelectorAll("[data-at]").forEach(function (b) { b.onclick = function () { form(b.getAttribute("data-at")); }; });
      B.querySelectorAll("[data-tp]").forEach(typePh);
      B.querySelector("form").onsubmit = function (e) {
        e.preventDefault();
        var f = e.target, er = B.querySelector(".acerr"), go = B.querySelector(".acgo");
        var ph = (f.phone.value || "").replace(/\D/g, "").replace(/^(91|0)(?=\d{10}$)/, ""), pin = (f.pin.value || "").trim();
        if (!/^[6-9]\d{9}$/.test(ph)) { er.textContent = "सही 10 अंकों का मोबाइल नंबर लिखिए।"; return; }
        if (!/^\d{6}$/.test(pin)) { er.textContent = "PIN ठीक 6 अंकों का हो।"; return; }
        if (tab === "new") {
          if (!f.name.value.trim()) { er.textContent = "शुभ नाम लिखिए।"; return; }
          if (f.pin2.value.trim() !== pin) { er.textContent = "दोनों PIN एक जैसे नहीं।"; return; }
        }
        go.disabled = true; go.textContent = "⏳ कृपया रुकिए…"; er.textContent = "";
        fbReady(function (F) {
          var p = tab === "new" ? F.signup(ph, pin, { name: f.name.value.trim().slice(0, 60), village: f.village.value.trim().slice(0, 80) }) : F.login(ph, pin);
          p.then(function () { return F.load(ph); }).then(function (d) {
            d = d || { name: "", village: "" }; accMerge(F, ph, d); ga(tab === "new" ? "sign_up" : "login", { method: "phone_pin" });
            welcome(B, { name: d.name, village: d.village, phone: ph }, function () { showMe(); });
          }).catch(function (x) { go.disabled = false; go.textContent = tab === "new" ? "✨ खाता बनाएँ" : "🔑 खाता खोलें"; er.textContent = errMsg(x); });
        });
      };
    }
    function showMe() {
      var u = me(); if (!u) return form("in");
      var nf = favs().length, nv = vfavs().length;
      B.innerHTML = '<div class="wlc sm"><div class="wpad">पधारो सा 🙏</div><div class="wname">' + esc(u.name) + ' हुकुम</div><div class="wvil">' + (u.village ? "🏡 " + esc(u.village) : "") + '</div><div class="wph">📱 ' + mask(u.phone) + '</div></div>' +
        '<a class="acrow" href="/khata/">❤️ मेरी पसंद <small>' + nv + ' वीडियो · ' + nf + ' पाठ</small><i>›</i></a>' +
        '<form class="acf ace"><label>शुभ नाम<input name="name" maxlength="60" value="' + esc(u.name || "") + '"></label><label>गाँव / ठिकाना<input name="village" maxlength="80" value="' + esc(u.village || "") + '"></label><button class="acgo" type="submit">💾 बदलाव सेव करें</button><div class="acerr"></div></form>' +
        '<div class="acbtns"><button type="button" data-ac="out">🚪 बाहर निकलें</button><button type="button" data-ac="del" class="danger">🗑️ खाता मिटाएँ</button></div>';
      B.querySelector(".ace").onsubmit = function (e) {
        e.preventDefault(); var f = e.target, er = B.querySelector(".acerr");
        if (!f.name.value.trim()) { er.textContent = "शुभ नाम लिखिए।"; return; }
        var d = { name: f.name.value.trim().slice(0, 60), village: f.village.value.trim().slice(0, 80) };
        fbReady(function (F) { F.save(u.phone, d).then(function () { setMe(Object.assign({}, u, d)); toast("💾 सेव हो गया"); showMe(); }, function (x) { er.textContent = errMsg(x); }); });
      };
      B.querySelector("[data-ac=out]").onclick = function () { fbReady(function (F) { F.logout().then(function () { setMe(null); toast("बाहर निकल गए — पसंद इस फ़ोन में भी रहेगी"); form("in"); }); }); };
      B.querySelector("[data-ac=del]").onclick = function () {
        if (!confirm("क्या सच में खाता हमेशा के लिए मिटाना है? नाम, गाँव, नंबर और खाते की पसंद मिट जाएगी।")) return;
        fbReady(function (F) { F.remove(u.phone).then(function () { setMe(null); toast("खाता मिटा दिया गया 🙏"); closeAcc(); }, function (x) { alert(errMsg(x)); }); });
      };
    }
    if (u) showMe(); else form(mode || "new");
  }
  function paintAccBar() {
    paintTabAcc(); khataPage();
    var wrap = document.querySelector("[data-home], #pasand, #khata"); if (!wrap) return;
    var host = document.getElementById("khata") || (document.querySelector("[data-home]") ? document.querySelector(".wrap") : document.getElementById("pasand").parentNode);
    if (!host || !window.KC_FB) return;
    var bar = document.getElementById("accbar");
    if (!bar) { bar = document.createElement("button"); bar.id = "accbar"; bar.type = "button"; bar.className = "accbar noprint"; if (document.getElementById("duo")) document.getElementById("duo").appendChild(bar); else host.insertBefore(bar, host.firstChild); bar.onclick = function () { openAcc(); }; }
    var u = me();
    bar.innerHTML = u ? '<span class="ai">🙏</span><span><b>पधारो सा, ' + esc(u.name) + ' हुकुम</b><small>मेरा खाता · पसंद सुरक्षित ✓</small></span><i>›</i>' : '<span class="ai">👤</span><span><b>अपना खाता बनाइए</b><small>आपकी पसंद और प्लेलिस्ट हमेशा सुरक्षित रहे</small></span><i>›</i>';
  }
  var TIU = '<svg class="ti" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4.500 20.500c.6-4 3.600-6 7.500-6s6.900 2 7.500 6"/></svg>';
  function paintTabAcc() {
    var t = document.getElementById("tabacc"); if (!t) return; var u = me();
    t.innerHTML = u ? TIU + '<span>' + esc((u.name || "खाता").split(" ")[0].slice(0, 7)) + '</span>' : TIU + '<span>खाता</span>';
  }
  function khataPage() {
    var k = document.getElementById("khata"); if (!k) return;
    var u = me(), info = k.querySelector(".kinfo");
    if (!info) { info = document.createElement("div"); info.className = "kinfo"; k.appendChild(info); }
    info.innerHTML = (u ? '<div class="kgrid"><button type="button" class="kb" data-acc="">✏️ नाम / गाँव बदलें</button><a class="kb" href="#pasand">🎵 मेरी प्लेलिस्ट</a></div>'
      : '<div class="pempty kwhy"><div style="font-size:42px">👤</div><b>अपना खाता क्यों बनाएँ?</b><p>आपकी पसंद की चिरजाएँ, वीडियो-प्लेलिस्ट और साहित्य हमेशा सुरक्षित रहें — फ़ोन बदलें तब भी, नए फ़ोन में खाता खोलते ही सब वापस। बस नाम, गाँव, मोबाइल नंबर और अपना 6 अंकों का PIN।</p><div class="kgrid"><button type="button" class="kb on" data-acc="new">✨ नया खाता बनाएँ</button><button type="button" class="kb" data-acc="in">🔑 खाता खोलें</button></div></div>') +
      "";
  }
  function accNudge(why) { // ज़बरदस्ती नहीं — कभी-कभी विनम्र याद
    if (!window.KC_FB || me()) return;
    var until = +store.get("nudge", "0"); if (Date.now() < until) return;
    var n = favs().length + vfavs().length;
    if (why === "fav" && n < 2) return;
    store.set("nudge", String(Date.now() + 7 * 864e5));
    setTimeout(function () {
      if (document.getElementById("acc") || document.getElementById("shs")) return;
      var w = document.createElement("div"); w.className = "nudge noprint";
      w.innerHTML = '<b>🙏 हुकुम, अपना खाता बना लीजिए</b><span>आपकी पसंद, प्लेलिस्ट और रुचि हमेशा सुरक्षित रहेगी — फ़ोन बदलें तब भी।</span><div><button type="button" class="ny">✨ खाता बनाएँ</button><button type="button" class="nn">अभी नहीं</button></div>';
      document.body.appendChild(w);
      w.querySelector(".ny").onclick = function () { w.remove(); openAcc("new"); };
      w.querySelector(".nn").onclick = function () { w.remove(); };
    }, why === "fav" ? 1200 : 15000);
  }
  docOn("click", function (e) { var a = e.target.closest && e.target.closest("[data-acc]"); if (a) { e.preventDefault(); openAcc(a.getAttribute("data-acc") || ""); } });
  function accBoot() {
    if (!window.KC_FB) return;
    paintAccBar();
    var vc = +store.get("visits", "0"), last = store.get("vday", ""), today = new Date().toDateString();
    if (last !== today) { store.set("vday", today); store.set("visits", String(++vc)); if (vc >= 3) accNudge("visit"); }
    var u = me();
    if (u && !window.__kcAccChecked) { // लॉगिन बचा है तो चुपचाप मिलान
      window.__kcAccChecked = 1;
      setTimeout(function () { fbReady(function (F) { F.onUser(function (fu) {
        if (!fu) { setMe(null); return; }
        var ph = F.phoneOf(fu); if (!ph) return;
        F.load(ph).then(function (d) { if (d) accMerge(F, ph, d); if (last !== today) F.visit(ph).catch(function () {}); }).catch(function () {});
      }); }); }, 2500);
    }
  }
  /* ---------- 🔐 संकलनकर्ता रिपोर्ट (v38) — अलग Firebase instance, सिर्फ़ असली Google लॉगिन पर ---------- */
  function ownerReport(box, L) {
    var now = Date.now(), D = 864e5;
    function cnt(f) { return L.filter(f).length; }
    var vil = {}, fv = {}, vv = {}, vt = {}, ar = {}, day = [0, 0, 0, 0, 0, 0, 0], visits = 0;
    var t0 = new Date(); t0.setHours(0, 0, 0, 0); t0 = t0.getTime();
    L.forEach(function (u) {
      visits += u.visits || 0;
      var g = (u.village || "—").split(",")[0].trim() || "—"; vil[g] = (vil[g] || 0) + 1;
      var di = Math.floor((t0 + D - u.created) / D); if (u.created && di >= 0 && di < 7) day[6 - di]++;
      (u.fav || []).forEach(function (f) { var k = f.t || f.u; fv[k] = (fv[k] || 0) + 1; });
      (u.vfav || []).forEach(function (f) { vv[f.v] = (vv[f.v] || 0) + 1; vt[f.v] = (f.a || "") + (f.n ? " · चिरजा " + f.n : "") + " — " + (f.t || "").slice(0, 50); if (f.a) ar[f.a] = (ar[f.a] || 0) + 1; });
    });
    function top(o, n) { return Object.keys(o).sort(function (a, b) { return o[b] - o[a]; }).slice(0, n); }
    function li(o, n, lab) { var k = top(o, n); return k.length ? '<ol class="mtop">' + k.map(function (x) { return '<li>' + esc(lab ? lab[x] : x) + ' <small>(' + o[x] + ')</small></li>'; }).join("") + '</ol>' : '<p class="intro">अभी कुछ नहीं।</p>'; }
    L.sort(function (a, b) { return b.created - a.created; });
    var csv = "नाम,गाँव,मोबाइल,जुड़े,आख़िरी बार,बार आए,पसंद-पाठ,पसंद-वीडियो\n" + L.map(function (u) { return ['"' + (u.name || "").replace(/"/g, "'") + '"', '"' + (u.village || "").replace(/"/g, "'") + '"', u.id, new Date(u.created).toLocaleDateString("hi-IN"), new Date(u.seen).toLocaleDateString("hi-IN"), u.visits || 0, (u.fav || []).length, (u.vfav || []).length].join(","); }).join("\n");
    var mx = Math.max.apply(null, day.concat([1])), dn = ["र", "सो", "मं", "बु", "गु", "शु", "श"];
    var bars = day.map(function (n, i) { var d = new Date(t0 - (6 - i) * D); return '<div><i style="height:' + Math.round(n / mx * 60 + 2) + 'px"></i><b>' + n + '</b><small>' + (i === 6 ? "आज" : dn[d.getDay()]) + '</small></div>'; }).join("");
    box.innerHTML = '<div class="mst">' +
      [[L.length, "कुल खाते"], [cnt(function (u) { return u.created >= t0; }), "आज जुड़े"], [cnt(function (u) { return now - u.created < 7 * D; }), "7 दिन में जुड़े"], [cnt(function (u) { return now - u.created < 30 * D; }), "30 दिन में जुड़े"], [cnt(function (u) { return now - u.seen < 7 * D; }), "7 दिन में आए"], [cnt(function (u) { return u.seen >= t0; }), "आज आए"], [visits, "कुल विज़िट (खाते वालों की)"], [cnt(function (u) { return (u.vfav || []).length + (u.fav || []).length; }), "पसंद जोड़ने वाले"], [Object.keys(vil).length, "गाँव"]].map(function (x) { return '<div><b>' + x[0] + '</b><small>' + x[1] + '</small></div>'; }).join("") + '</div>' +
      '<h3 class="sec">📈 पिछले 7 दिन — रोज़ नए खाते</h3><div class="mbar">' + bars + '</div>' +
      '<div class="kgrid"><a class="kb" download="khate.csv" href="data:text/csv;charset=utf-8,' + encodeURIComponent("\ufeff" + csv) + '">⬇ पूरी सूची (CSV)</a><a class="kb" target="_blank" rel="noopener" href="https://analytics.google.com/">📊 पेज विज़िट (Analytics)</a><button type="button" class="kb" data-own="r">🔄 ताज़ा करें</button><button type="button" class="kb" data-own="x">🚪 संकलनकर्ता लॉगआउट</button></div>' +
      '<h3 class="sec">🏡 गाँव-वार</h3><div class="chips wrapc">' + top(vil, 60).map(function (k) { return '<span class="chip">' + esc(k) + ' <small>' + vil[k] + '</small></span>'; }).join("") + '</div>' +
      '<h3 class="sec">🎤 सबसे पसंद के कलाकार</h3>' + li(ar, 10) +
      '<h3 class="sec">❤️ सबसे पसंद के वीडियो</h3>' + li(vv, 15, vt) +
      '<h3 class="sec">📜 सबसे पसंद के पाठ</h3>' + li(fv, 15) +
      '<h3 class="sec">👥 सभी खाते (नए पहले)</h3><ul class="mus">' + L.map(function (u) { return '<li><b>' + esc(u.name || "—") + '</b> <small>' + esc(u.village || "") + '</small><br><small>📱 <a href="https://wa.me/91' + u.id + '">' + u.id + '</a> · जुड़े ' + new Date(u.created).toLocaleDateString("hi-IN") + ' · आख़िरी बार ' + new Date(u.seen).toLocaleDateString("hi-IN") + ' · ' + (u.visits || 0) + ' बार · ❤️ ' + ((u.fav || []).length + (u.vfav || []).length) + '</small></li>'; }).join("") + '</ul>' +
      '<p class="intro"><small>ताज़ा: ' + new Date().toLocaleString("hi-IN") + '</small></p>';
    box.querySelectorAll("[data-own]").forEach(function (b) { b.onclick = function () {
      if (b.getAttribute("data-own") === "r") { box.innerHTML = '<p class="intro">ताज़ा हो रहा है…</p>'; fbReady(function (F) { F.allUsers().then(function (L2) { ownerReport(box, L2); }, function (x) { box.innerHTML = '<p class="acerr">' + errMsg(x) + '</p>'; }); }); }
      else fbReady(function (F) { F.ownerLogout().then(function () { store.set("kcowner", ""); var w = document.getElementById("ownrep"); if (w) w.remove(); else location.href = "/about/"; }); });
    }; });
  }
  function ownerLoad(box, onNo) { // असली लॉगिन है तो रिपोर्ट, वरना onNo
    fbReady(function (F) { F.ownerUser(function (u) {
      if (!u) { store.set("kcowner", ""); return onNo && onNo(); }
      box.innerHTML = '<p class="intro">रिपोर्ट आ रही है…</p>';
      F.allUsers().then(function (L) { store.set("kcowner", "1"); ownerReport(box, L); }, function (x) { box.innerHTML = '<p class="acerr">' + errMsg(x) + '</p>'; });
    }); });
  }
  function khataOwner() { // सिर्फ़ उसी फ़ोन पर जहाँ संकलनकर्ता लॉगिन हुआ है
    var k = document.getElementById("khata"); if (!k || !window.KC_FB || store.get("kcowner", "") !== "1" || document.getElementById("ownrep")) return;
    var w = document.createElement("section"); w.id = "ownrep"; w.innerHTML = '<h2 class="sec">🔐 संकलनकर्ता रिपोर्ट</h2><div class="orb"></div>';
    var pas = document.getElementById("pasand"); (pas && pas.parentNode ? pas.parentNode.insertBefore(w, pas.nextSibling) : k.appendChild(w));
    ownerLoad(w.querySelector(".orb"), function () { w.remove(); });
  }
  function malik() {
    khataOwner();
    var box = document.getElementById("malik"); if (!box) return;
    if (!window.KC_FB) { box.innerHTML = '<p class="intro">खाते अभी चालू नहीं (Firebase config बाकी)।</p>'; return; }
    function loginBox() {
      box.innerHTML = '<div class="pempty"><div style="font-size:40px">🔐</div><p><b>संकलनकर्ता लॉगिन</b><br>Google खाते के ईमेल और पासवर्ड से।</p><button class="acgo" type="button" id="mlog">🔐 Google खाते से लॉगिन</button><div class="acerr"></div></div>';
      document.getElementById("mlog").onclick = function () {
        fbReady(function (F) { F.ownerLogin().then(function () { ownerLoad(box, loginBox); }, function (x) { box.querySelector(".acerr").textContent = (x && x.code === "owner/wrong" ? "यह ईमेल संकलनकर्ता का नहीं है।" : errMsg(x)) + " — यह पेज सिर्फ़ संकलनकर्ता के ईमेल से खुलता है।"; }); });
      };
    }
    box.innerHTML = '<p class="intro">जाँच हो रही है…</p>';
    ownerLoad(box, loginBox);
  }

  /* ---------- helpers ---------- */
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function toast(m) { var t = document.createElement("div"); t.className = "toast"; t.textContent = m; document.body.appendChild(t); setTimeout(function () { t.remove(); }, 2200); }
  /* ---------- नया संस्करण आते ही अपने आप नया (रीफ़्रेश की ज़रूरत नहीं) ---------- */
  var NEWV = false;
  function checkVer(reloadNow) {
    if (!VER || !window.fetch) return;
    fetch("/version.json?t=" + Date.now(), { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (j) {
      if (j && j.v && j.v !== VER) { NEWV = true; if (reloadNow) location.reload(); }
    }).catch(function () {});
  }
  setTimeout(function () { checkVer(false); }, 1500);
  setInterval(function () { if (live()) checkVer(false); }, 5 * 60 * 1000);
  docOn("visibilitychange", function () {
    if (document.visibilityState !== "visible") return;
    if (NEWV) location.reload(); else checkVer(true);
  });
  function goTo(u) { if (keepP()) softGo(u, true); else location.href = u; }
  /* v41: ‹ = जहाँ से आए थे। हर पेज का पता इसी टैब की छोटी सूची में; सूची खाली हो (सीधा लिंक) तो बटन का अपना पता */
  function navGet() { try { return JSON.parse(sessionStorage.getItem("nav") || "[]"); } catch (e) { return []; } }
  function navSet(l) { try { sessionStorage.setItem("nav", JSON.stringify(l.slice(-40))); } catch (e) {} }
  function navTrack() {
    var l = navGet(), u = location.pathname + location.search;
    if (window.__kcBoot === undefined) { window.__kcBoot = 1; var rf = document.referrer; if (!rf || rf.indexOf(location.origin + "/") !== 0) { var nv = performance.getEntriesByType && performance.getEntriesByType("navigation")[0]; if (!nv || nv.type === "navigate") l = []; } }
    if (l[l.length - 1] === u) { navSet(l); return; }
    if (l[l.length - 2] === u) l.pop(); else l.push(u);
    navSet(l);
  }
  function navHere() { var l = navGet(); if (l.length) { l[l.length - 1] = location.pathname + location.search; navSet(l); } }
  document.addEventListener("click", function (e) {
    if (!live() || e.ctrlKey || e.metaKey) return;
    var a = e.target.closest && e.target.closest(".top a.back"); if (!a || navGet().length < 2) return;
    e.preventDefault(); e.stopImmediatePropagation(); history.back();
  }, true);
  function go(path) { if (NEWV) { location.href = path; return; } history.pushState({}, "", path); route(); window.scrollTo(0, 0); }
  docOn("click", function (ev) {
    var a = ev.target.closest && ev.target.closest("a[data-go]");
    if (a && D && !document.querySelector("[data-sahitya],[data-home]")) { ev.preventDefault(); go(a.getAttribute("href")); }
  });
  winOn("popstate", function () { if (keepP()) return; route(); });

  var JAI = '<div class="jai">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</div>';
  var FOOT = '<div class="foot">संकलन एवं सेवा: <b>विक्रम चारण</b>, बाड़मेर (राजस्थान)<br><a class="fwa" href="https://wa.me/919509553600">💬 सुझाव / संपर्क: 9509553600</a> · <a href="/about/" data-go>परिचय</a></div>';

  /* ---------- 📲 ऐप की तरह सेव (PWA) ---------- */
  var deferredPrompt = null;
  function standalone() { try { return matchMedia("(display-mode: standalone)").matches || navigator.standalone === true; } catch (e) { return false; } }
  winOn("beforeinstallprompt", function (e) { e.preventDefault(); deferredPrompt = e; showInstall(); });
  winOn("appinstalled", function () { store.set("inst", "done"); var b = document.querySelector(".inst"); if (b) b.remove(); toast("✓ ऐप फ़ोन में सेव हो गया"); });
  function showInstall() {
    [].forEach.call(document.querySelectorAll(".instbtn"), function (b) { b.hidden = standalone(); });
    if (standalone() || store.get("inst", "") === "done" || Date.now() < +store.get("instx", "0") || document.querySelector(".inst")) return;
    var duo = document.getElementById("duo"), art = document.querySelector("#flow article"), foot = document.querySelector(".foot");
    if (!duo && !art && (!foot || document.querySelector("[data-flow]"))) return; // छंद पढ़ते समय बीच में नहीं
    var b = document.createElement("div"); b.className = "inst noprint";
    b.innerHTML = '<span class="ii">माँ</span><span class="it"><b>इसे ऐप की तरह सेव करें</b><small>फ़ोन में रहेगा · बिना लिंक ढूँढे खुलेगा · बिना नेट भी</small></span><button class="go1" data-inst>सेव करें</button><button class="ix" aria-label="बंद करें">✕</button>';
    if (duo) duo.appendChild(b); else if (art) art.appendChild(b); else foot.parentNode.insertBefore(b, foot); // v40: पढ़ने के बीच नहीं — पाठ के बाद
  }
  function doInstall() {
    if (deferredPrompt) { deferredPrompt.prompt(); deferredPrompt.userChoice.then(function (r) { if (r.outcome === "accepted") store.set("inst", "done"); deferredPrompt = null; }); return; }
    var ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua), inapp = /WhatsApp|FBAN|FBAV|Instagram|Line\/|; wv\)/.test(ua), steps;
    if (inapp) steps = ["यह पेज अभी WhatsApp या किसी ऐप के अंदर खुला है।", "ऊपर दाएँ <b>⋮</b> दबाएँ → <b>Chrome में खोलें</b> (iPhone पर <b>Safari में खोलें</b>)।", "फिर वहाँ फिर से <b>सेव करें</b> दबाएँ।"];
    else if (ios) steps = ["नीचे बीच में <b>शेयर ⬆</b> बटन दबाएँ।", "सूची में <b>होम स्क्रीन पर जोड़ें</b> (Add to Home Screen) चुनें।", "ऊपर <b>जोड़ें</b> दबाएँ — फ़ोन में ‘चिरजाएँ’ ऐप आ जाएगा।"];
    else steps = ["ऊपर दाएँ Chrome का <b>⋮</b> मेन्यू दबाएँ।", "<b>ऐप इंस्टॉल करें</b> या <b>होम स्क्रीन में जोड़ें</b> चुनें।", "<b>इंस्टॉल / जोड़ें</b> दबाएँ — फ़ोन में ‘चिरजाएँ’ ऐप आ जाएगा।"];
    var sh = document.createElement("div"); sh.className = "sheet";
    sh.innerHTML = '<button class="sx" aria-label="बंद करें">✕</button><b>📲 फ़ोन में ऐप की तरह सेव करें</b><ol class="isteps">' + steps.map(function (x) { return "<li>" + x + "</li>"; }).join("") + '</ol>';
    document.body.appendChild(sh);
    sh.onclick = function (e) { if (e.target.closest(".sx")) sh.remove(); };
  }
  docOn("click", function (e) {
    if (!e.target.closest) return;
    if (e.target.closest("[data-inst],.instbtn")) { e.preventDefault(); doInstall(); return; }
    if (e.target.closest(".inst .ix")) { store.set("instx", String(Date.now() + 30 * 864e5)); var b = document.querySelector(".inst"); if (b) b.remove(); }
  });

  /* ---------- मुख पेज: पहले से बना है, सिर्फ़ नंबर-डिब्बा और आज की चिरजा ---------- */
  function landing() {
    var f = document.getElementById("nf"), max = 65;
    try {
      var all = JSON.parse(document.getElementById("aajd").textContent); max = all.length;
      var now = new Date(), day = Math.floor((now - new Date(now.getFullYear(), 0, 0)) / 864e5);
      var c = all[(day * 7) % all.length], box = document.getElementById("aaj");
      var cont = document.getElementById("cont"), lc = null, ls = null;
      try { lc = JSON.parse(store.get("lastc", "null")); ls = JSON.parse(store.get("lasts", "null")); } catch (e) {}
      if (cont && (lc || ls)) cont.innerHTML = [lc, ls].filter(Boolean).map(function (x) { return '<a class="aajl" href="' + esc(x.u) + '"><span class="n">📖</span><span class="ax"><small>जारी रखें — जहाँ छोड़ा था</small><span class="t">' + esc(x.t) + '</span></span><i class="cv">›</i></a>'; }).join("");
      if (box) box.innerHTML = '<a class="aajl" href="/c/' + c[0] + '/"><span class="n">' + c[0] + '</span><span class="ax"><small>🌼 आज की चिरजा</small><span class="t">' + esc(c[1]) + '</span></span><i class="cv">›</i></a>';
    } catch (e) {}
    if (f) f.onsubmit = function (e) {
      e.preventDefault(); var n = parseInt(document.getElementById("ni").value, 10);
      if (n >= 1 && n <= max) location.href = "/c/" + n + "/"; else toast("1 से " + max + " तक नंबर डालें");
    };
  }
  /* v42: मुख्य पेज की चलती फ़ोटो + नंबर-डिब्बे का उदाहरण */
  function homeShow() {
    var sh = document.getElementById("show"); if (!sh || sh._d) return; sh._d = 1;
    var w = sh.querySelector(".shw"), S = [].slice.call(w.children), dt = [].slice.call(sh.querySelectorAll(".dots i")), cur = 0, hold = 0;
    var still = false; try { still = matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) {}
    function load(i) { var im = S[(i + S.length) % S.length].querySelector("img"), u = im.getAttribute("data-src"); if (u) { im.src = u; im.removeAttribute("data-src"); } }
    function mark() { var i = Math.round(w.scrollLeft / (w.clientWidth || 1)); if (i === cur || !S[i]) return; load(i); load(i + 1); S[cur].classList.remove("on"); dt[cur].classList.remove("on"); cur = i; S[cur].classList.add("on"); dt[cur].classList.add("on"); }
    var raf = 0; w.addEventListener("scroll", function () { if (!raf) raf = requestAnimationFrame(function () { raf = 0; mark(); }); }, { passive: true });
    ["touchstart", "pointerdown", "wheel", "focusin"].forEach(function (t) { w.addEventListener(t, function () { hold = Date.now() + 9000; load(cur + 1); load(cur - 1); }, { passive: true }); });
    if (still || S.length < 2) { load(1); return; }
    setTimeout(function () { load(1); }, 1500);
    var iv = setInterval(function () {
      if (!live() || !document.body.contains(sh)) { clearInterval(iv); return; }
      if (document.hidden || Date.now() < hold || window.scrollY > 260 || document.documentElement.classList.contains("bw")) return;
      var n = (cur + 1) % S.length; load(n);
      w.scrollTo({ left: n * w.clientWidth, behavior: n ? "smooth" : "auto" });
    }, 4500);
    var ni = document.getElementById("ni"), ex = ["1–65", "1–65", "जैसे 2", "जैसे 23", "जैसे 23", "जैसे 23"], k = 0;
    var iv2 = setInterval(function () {
      if (!live() || !document.body.contains(ni)) { clearInterval(iv2); return; }
      if (document.hidden) return; k = (k + 1) % ex.length; ni.placeholder = document.activeElement === ni ? "1–65" : ex[k];
    }, 1000);
  }
  function markTab() {
    setTimeout(homeShow, 0);
    navTrack();
    setTimeout(addSearchBtn, 0); setTimeout(decorShr, 0); setTimeout(taalMode, 0); setTimeout(accBoot, 0); setTimeout(malik, 0);
    var p = location.pathname, k = p === "/" ? "/" : /^\/(chirja|c|mata)\//.test(p) ? "/chirja/" : /^\/(khata|pasand)\//.test(p) ? "/khata/" : /^\/(sahitya|kosh)\//.test(p) ? "/sahitya/" : /^\/kalakar\//.test(p) ? "/kalakar/" : "";
    [].forEach.call(document.querySelectorAll(".tabbar a"), function (a) { a.classList.toggle("on", a.getAttribute("data-tab") === k); });
  }

  /* ---------- चिरजा सूची /chirja/ ---------- */
  function chirjaList() {
    stopReader();
    var qs = new URLSearchParams(location.search);
    if (qs.get("d") !== null) st.tag = qs.get("d");
    if (qs.get("n") && +qs.get("n") >= 1 && +qs.get("n") <= D.length) { location.replace("/c/" + (+qs.get("n")) + "/"); return; }
    document.title = (st.tag ? dn(st.tag) + " की चिरजाएँ" : "सभी " + D.length + " चिरजाएँ") + " | करणी माँ की चिरजाएँ";
    var cnt = {}; TAGS.forEach(function (t) { cnt[t] = D.filter(function (c) { return c.tags.indexOf(t) >= 0; }).length; });
    var keys = "क ख ग घ च छ ज झ ट ठ ड ढ त थ द ध न प फ ब भ म य र ल स ह अ इ उ ए ओ".split(" ");
    app.innerHTML =
      hdr('href="/" aria-label="मुख्य"', "चिरजाएँ") +
      '<div class="sbar"><div class="srch"><span class="si">⌕</span><input id="q" type="search" enterkeyhint="go" autocomplete="off" placeholder="नंबर, शब्द, पहले अक्षर या karni" aria-label="खोजें" value="' + esc(st.q) + '">' +
      '<button id="kpb" type="button" aria-label="अक्षर पैड">क ख</button></div>' +
      '<div class="kp" id="kp">' + keys.map(function (k) { return '<button type="button" data-k="' + k + '">' + k + '</button>'; }).join("") +
      '<button type="button" class="w" data-k=" ">खाली</button><button type="button" class="w" data-k="⌫">⌫ मिटाएँ</button></div>' +
      '<div class="chips" id="chips">' + ['<button class="chip' + (st.tag ? "" : " on") + '" data-t="">सभी <small>' + D.length + '</small></button>'].concat(TAGS.map(function (t) { return '<button class="chip' + (st.tag === t ? " on" : "") + '" data-t="' + t + '">' + dn(t) + ' <small>' + cnt[t] + '</small></button>'; })).join("") + '</div></div>' +
      '<div class="wrap">' +
      '<div id="mtop"></div><ul class="list card" id="res"></ul><div id="kdevi"></div>' +
      '<div class="acts noprint"><a class="act" href="/karni-chirja.pdf?v=' + VER + '" download>📄 पूरी पुस्तक PDF</a><button class="act" id="off" type="button">📥 ऑफलाइन सेव</button></div>' +
      FOOT + '</div>';
    var q = document.getElementById("q");
    q.onkeydown = function (e) { if (e.key === "Enter") { var n = parseInt(q.value, 10); if (/^\s*\d+\s*$/.test(q.value) && n >= 1 && n <= D.length) go("/c/" + n + "/"); else q.blur(); } };
    q.oninput = function () { st.q = q.value; list(); };
    document.getElementById("kpb").onclick = function () { document.getElementById("kp").classList.toggle("on"); };
    document.getElementById("kp").onclick = function (e) {
      var k = e.target.getAttribute("data-k"); if (!k) return;
      if (k === "⌫") q.value = q.value.replace(/\s*\S$/, "");
      else if (k === " ") q.value += " ";
      else q.value = (q.value && !/\s$/.test(q.value) ? q.value + " " : q.value) + k;
      st.q = q.value; list();
    };
    document.getElementById("chips").onclick = function (e) {
      var t = e.target.getAttribute("data-t"); if (t === null) return;
      st.tag = t; history.replaceState({}, "", "/chirja/" + (t ? "?d=" + encodeURIComponent(t) : "")); navHere(); [].forEach.call(this.children, function (b) { b.classList.toggle("on", b.getAttribute("data-t") === t); }); list(); kdevi();
    };
    document.getElementById("off").onclick = saveOffline;
    list(); kdevi();
  }
  function list() {
    var ul = document.getElementById("res"); if (!ul) return;
    var q = st.q.trim(), h = "";
    if (/^\d+$/.test(q)) {
      var n = +q;
      h = n >= 1 && n <= D.length ? row(D[n - 1], "", "/c/" + n + "/") : '<li class="empty">इस नंबर की चिरजा नहीं है।</li>';
    } else if (q) {
      var r = search(q);
      h = r.map(function (x) { return row(x.e.c, x.e.t, "/c/" + x.e.c.n + "/?l=" + x.e.si + "-" + x.e.li); }).join("") || '<li class="empty">कुछ नहीं मिला। कम अक्षर लिखकर देखें।</li>';
    } else {
      h = D.filter(function (c) { return !st.tag || c.tags.indexOf(st.tag) >= 0; }).map(function (c) { return row(c, "", "/c/" + c.n + "/"); }).join("");
    }
    ul.innerHTML = h;
  }
  function row(c, hit, href) {
    return '<li><a href="' + href + '" data-go><span class="n">' + c.n + '</span><span><span class="t">' + esc(c.t) + '</span>' +
      (hit ? '<span class="hit">' + esc(hit) + '</span>' : '<span class="tags">' + c.tags.map(dn).join(" · ") + '</span>') + '</span>' + (c.yv && c.yv.length ? '<i class="vc">▶ ' + c.yv.length + '</i>' : '<i class="cv">›</i>') + '</a></li>';
  }

  /* ---------- reader ---------- */
  var wl = null, scrollT = null;
  function wake() { try { if (navigator.wakeLock) navigator.wakeLock.request("screen").then(function (w) { wl = w; }).catch(function () {}); } catch (e) {} }
  docOn("visibilitychange", function () { if (document.visibilityState === "visible" && /^\/c\//.test(location.pathname)) wake(); });
  function stopReader() { flowStop(); if (wl) { try { wl.release(); } catch (e) {} wl = null; } if (scrollT) { clearInterval(scrollT); scrollT = null; } }

  /* ---------- लगातार पढ़ना: Flow इंजन (चिरजा और साहित्य दोनों) ---------- */
  var FL = null;
  function flowStop() { if (FL) { FL.stop(); FL = null; } }
  function topH() { var t = document.querySelector(".top"), b = document.getElementById("tb"); return (t ? t.offsetHeight : 0) + (b ? b.offsetHeight : 0); }
  function Flow(o) {
    var self = {}, box = o.box, lo = o.start, hi = o.start, busy = false, cur = -1, anchor = o.start, dwellT = null, userScrolled = false, raf = 0, dead = false, auto = null;
    var pos = document.createElement("div"); pos.className = "pos noprint";
    pos.innerHTML = '<button class="rt" hidden></button><div class="pp"><span class="pl"></span><i class="bar"><i></i></i><button class="as" aria-label="अपने आप चलाएँ">▶</button></div>';
    document.body.appendChild(pos);
    var rt = pos.querySelector(".rt"), pl = pos.querySelector(".pl"), bar = pos.querySelector(".bar i"), as = pos.querySelector(".as");
    function mark(el, i) { el.classList.add("fl"); el.setAttribute("data-i", i); return el; }
    function add(i, before) {
      busy = true;
      return Promise.resolve(o.render(i)).then(function (el) {
        busy = false;
        if (dead || !el) return;
        mark(el, i);
        if (before) { var h0 = document.documentElement.scrollHeight, y0 = window.scrollY; box.insertBefore(el, box.firstChild); window.scrollTo(0, y0 + document.documentElement.scrollHeight - h0); lo = i; }
        else { box.appendChild(el); hi = i; }
        o.added && o.added(el, i);
        check();
      }, function () { busy = false; });
    }
    function check() {
      if (busy || dead) return;
      var y = window.scrollY, H = document.documentElement.scrollHeight, vh = window.innerHeight;
      if (hi < o.keys.length - 1 && y + vh > H - vh * 1.3) { add(hi + 1, false); return; }
      if (userScrolled && lo > 0 && y < vh * 0.7) { add(lo - 1, true); return; }
      if (auto && hi === o.keys.length - 1 && y + vh >= H - 2) as.onclick();
    }
    function current() {
      if (dead) return; // बंद हो चुकी धारा पता न बदले
      var line = topH() + (window.innerHeight - topH()) * 0.25, best = null;
      [].forEach.call(box.children, function (el) { var r = el.getBoundingClientRect(); if (r.top <= line && r.bottom > line) best = el; });
      if (!best) best = box.firstElementChild;
      if (!best) return;
      var i = +best.getAttribute("data-i");
      if (i === cur) return;
      cur = i; pl.innerHTML = o.label(i); bar.style.width = ((i + 1) / o.keys.length * 100) + "%";
      if (location.pathname !== o.keys[i]) try { history.replaceState(history.state, "", o.keys[i]); navHere(); } catch (e) {}
      o.onCur && o.onCur(i, best);
      store.set(o.name, JSON.stringify({ u: o.keys[i], t: o.text(i) }));
      clearTimeout(dwellT);
      dwellT = setTimeout(function () { anchor = cur; rt.hidden = true; }, 3000);
      if (Math.abs(cur - anchor) >= 2) { rt.hidden = false; rt.innerHTML = '↩ आप <b>' + esc(o.text(anchor)) + '</b> पढ़ रहे थे · <u>वापस जाएँ</u>'; }
      else rt.hidden = true;
    }
    function onScroll() { if (raf) return; raf = requestAnimationFrame(function () { raf = 0; if (dead) return; if (window.scrollY > 30) userScrolled = true; current(); check(); }); }
    self.go = function (i) {
      var el = box.querySelector('[data-i="' + i + '"]');
      if (el) { anchor = i; rt.hidden = true; window.scrollTo({ top: el.getBoundingClientRect().top + window.scrollY - topH() - 6, behavior: "smooth" }); }
    };
    rt.onclick = function () { self.go(anchor); };
    as.onclick = function () {
      if (auto) { clearInterval(auto); auto = null; as.textContent = "▶"; as.classList.remove("on"); return; }
      as.textContent = "⏸"; as.classList.add("on");
      auto = setInterval(function () { window.scrollBy(0, 1); }, Math.max(28, 75 - (fs - 21) * 3));
    };
    winOn("scroll", onScroll, { passive: true });
    self.stop = function () { dead = true; window.removeEventListener("scroll", onScroll); clearInterval(auto); clearTimeout(dwellT); pos.remove(); };
    if (o.initialEl) { mark(o.initialEl, o.start); setTimeout(function () { current(); check(); }, 30); }
    else add(o.start, false).then(function () { current(); o.ready && o.ready(); });
    return self;
  }

  /* ---------- चिरजा: एक लेख ---------- */
  function terOf(c) { for (var i = 0; i < c.s.length; i++) if (c.s[i].k === "टेर") return c.s[i]; return null; }
  /* ---------- ज्ञान-कोश से देवी-वार रचनाएँ (kosh-rel.json) ---------- */
  var RELP = null;
  function rel() { RELP = RELP || fetch("/kosh-rel.json?v=" + VER).then(function (r) { return r.json(); }).catch(function () { return null; }); return RELP; }
  var VIC = { "चिरजा": "🪔", "गीत": "🎶", "छंद": "📿", "दोहे": "✒️", "कवित्त-सवैया": "📜", "काव्य": "🌼", "कविता": "🖋️", "ग़ज़ल": "🎼", "बात": "🗣️", "लेख": "📰", "जीवनी": "👤", "वीडियो": "▶️", "ग्रंथ-सूची": "📚" };
  function ytB(v) { return '<button class="yt" data-v="' + v[0] + '" type="button" aria-label="वीडियो: ' + esc(v[1]) + '"><img src="https://i.ytimg.com/vi/' + v[0] + '/mqdefault.jpg" alt="" loading="lazy" width="320" height="180"><span class="pl">▶</span><b>' + esc(v[1]) + '</b></button>'; }
  function kRow(r) {
    return '<li class="kr"><a href="https://charans.org' + esc(r[3]) + '" target="_blank" rel="noopener"><span class="n">' + (VIC[r[2]] || "📄") + '</span><span><span class="t">' + esc(r[0]) + '</span><span class="tags">' + esc([r[2], r[1]].filter(Boolean).join(" · ")) + (r[4] ? " · ▶" : "") + '</span></span><i class="ext">↗</i></a>' +
      '<button class="fv" type="button" aria-label="पसंद" data-t="' + esc(r[0]) + '" data-u="https://charans.org' + esc(r[3]) + '" data-s="' + esc([r[2], r[1]].filter(Boolean).join(" · ")) + '">♡</button></li>';
  }
  function koshMore(c) {
    var t = c.tags[0] || "माताजी";
    return '<div class="krel noprint" data-d="' + t + '"><a class="kmore" href="/chirja/?d=' + encodeURIComponent(t) + '#kdevi">📚 ' + dn(t) + ' की और रचनाएँ — ज्ञान-कोश ›</a></div>';
  }
  function fillRel(a) {
    var box = a.querySelector(".krel"); if (!box) return;
    rel().then(function (R) {
      var t = box.getAttribute("data-d"), g = R && R[t]; if (!g || !g.c) return;
      box.innerHTML = '<details class="kdet"><summary>📚 ' + dn(t) + ' की और ' + g.c + ' रचनाएँ' + (g.v.length ? " · ▶ वीडियो" : "") + ' <small>ज्ञान-कोश से</small></summary>' +
        (g.v.length ? '<div class="ytg">' + g.v.slice(0, 4).map(ytB).join("") + '</div>' : "") +
        '<ul class="list klist">' + g.r.slice(0, 6).map(kRow).join("") + '</ul>' +
        '<a class="kmore" href="/chirja/?d=' + encodeURIComponent(t) + '#kdevi">सभी ' + g.c + ' रचनाएँ देखें ›</a></details>';
      paintFav(box);
    });
  }
  var MATAP = null;
  function mataLink(t) {
    MATAP = MATAP || fetch("/mata.json?v=" + VER).then(function (r) { return r.json(); }).catch(function () { return {}; });
    return MATAP.then(function (M) { var m = M && M[t]; return m ? '<a class="card srow" href="/mata/' + m[0] + '/"><span class="n">🎵</span><span class="ax"><b>' + dn(t) + ' का पूरा पेज</b><small>' + m[1] + ' वीडियो · कलाकार · साहित्य</small></span><i class="cv">›</i></a>' : ""; });
  }
  function kdevi() {
    var box = document.getElementById("kdevi"); if (!box) return;
    var t = st.tag, mt = document.getElementById("mtop"); box.innerHTML = ""; if (mt) mt.innerHTML = "";
    if (!t) return;
    Promise.all([rel(), mataLink(t)]).then(function (X) { var R = X[0], ml = X[1];
      var g = R && R[t]; if (st.tag !== t) return; if (mt) mt.innerHTML = ml; if (!g || !g.c) return;
      var by = {}, order = ["चिरजा", "गीत", "छंद", "दोहे", "कवित्त-सवैया", "काव्य", "कविता", "ग़ज़ल", "बात", "लेख", "जीवनी", "वीडियो", "ग्रंथ-सूची", "अन्य"];
      g.r.forEach(function (r) { (by[r[2]] = by[r[2]] || []).push(r); });
      box.innerHTML = '<h2 class="sec kdh">📚 ' + dn(t) + ' — ज्ञान-कोश से <small class="cnt">' + g.c + ' रचनाएँ</small></h2>' +
        '<p class="knote">ये रचनाएँ charans.org की हैं, कवियों की अपनी। टैप करते ही पूरा पाठ वहाँ खुलेगा। ♡ दबाकर "मेरी पसंद" में रखें।</p>' +
        (g.v.length ? '<div class="box"><b>▶ वीडियो</b><div class="ytg">' + g.v.map(ytB).join("") + '</div></div>' : "") +
        order.filter(function (v) { return by[v]; }).map(function (v) { return '<div class="box kgrp"><b>' + (VIC[v] || "📄") + " " + v + ' <small class="cnt">' + by[v].length + '</small></b><ul class="list klist">' + by[v].map(kRow).join("") + '</ul></div>'; }).join("");
      paintFav(box);
      if (location.hash === "#kdevi") setTimeout(function () { box.scrollIntoView(); }, 50);
    });
  }
  /* ---------- 🎵 चिरजा: कलाकारों की आवाज़ में, पाठ साथ-साथ ---------- */
  function bjCard(v, n) {
    return '<button class="yt bj" type="button" data-v="' + v[0] + '" data-n="' + n + '" data-k="' + v[1] + '" data-a="' + esc(v[2]) + '" data-t="' + esc(v[4]) + '"' + (v[7] ? ' data-s="' + v[7] + '"' : "") + ' aria-label="' + esc(v[2]) + ' की आवाज़ में सुनें">' +
      '<img src="https://i.ytimg.com/vi/' + v[0] + '/mqdefault.jpg" alt="" loading="lazy" width="320" height="180"><span class="pl">▶</span><b>' + esc(v[2]) + '</b><small>' + esc(v[3]) + '</small></button>';
  }
  var MSL = { "करणी": "karni", "आवड़": "aavad", "हिंगलाज": "hinglaj", "राजल": "rajal", "देवल": "deval", "बायण": "bayan", "इंद्र बाईसा": "indra-baisa", "माताजी": "mataji" };
  function bhajanRow(c, n) {
    if (!c.yv || !c.yv.length) return "";
    var main = c.yv.filter(function (v) { return v[6] !== "अन्य"; }), oth = c.yv.filter(function (v) { return v[6] === "अन्य"; });
    return '<div class="bhj noprint" id="bhj' + n + '"><div class="bhh">🎵 सुनें — ' + c.yv.length + ' वीडियो <small>टैप करें, वीडियो चलता रहेगा, पाठ साथ पढ़ें</small></div><div class="bjr">' +
      main.map(function (v) { return bjCard(v, n); }).join("") + '</div>' +
      (oth.length ? '<details class="bjo"><summary>🎤 अन्य कलाकार (' + oth.length + ')</summary><div class="bjr">' + oth.map(function (v) { return bjCard(v, n); }).join("") + '</div></details>' : "") + '</div>';
  }
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest("button.more[data-more]"); if (!b) return;
    var put = function (L) { var g = b.previousElementSibling, i = +(b.getAttribute("data-i") || 0), n = Math.min(i + 36, L.length);
      g.insertAdjacentHTML("beforeend", L.slice(i, n).join("")); b.setAttribute("data-i", n);
      if (n >= L.length) b.remove(); else b.textContent = "▼ और " + (L.length - n) + " वीडियो दिखाएँ"; };
    if (b._L) return put(b._L);
    b.textContent = "…"; fetch(b.getAttribute("data-more") + "?v=" + VER).then(function (r) { return r.json(); }).then(function (L) { b._L = L; put(L); });
  });
  /* ग्रंथ-पेज (लगातार पाठ): "अर्थ ›" दबाने पर वहीं नीचे अर्थ खुले, दूसरे पेज पर न जाए */
  var ARTH = {};
  docOn("click", function (e) {
    var a = e.target.closest && e.target.closest("a.rcn"); if (!a || a.classList.contains("na")) return;
    e.preventDefault();
    var rc = a.closest(".rc"), nx = rc.nextElementSibling;
    if (nx && nx.classList.contains("rca")) { nx.remove(); a.classList.remove("on"); return; }
    var box = document.createElement("div"); box.className = "rca"; box.innerHTML = '<p class="ush2">अर्थ आ रहा है…</p>';
    rc.parentNode.insertBefore(box, rc.nextSibling); a.classList.add("on");
    var u = a.getAttribute("href");
    (ARTH[u] || (ARTH[u] = fetch(u).then(function (r) { return r.text(); }).then(function (t) {
      var d = new DOMParser().parseFromString(t, "text/html"), ar = d.querySelector("article details.arth");
      if (!ar) return "";
      var sm = ar.querySelector("summary"); if (sm) sm.remove();
      [].forEach.call(ar.querySelectorAll("sup a"), function (x) { x.removeAttribute("href"); });
      return ar.innerHTML;
    }))).then(function (h) {
      box.innerHTML = (h || '<p class="ush2">इस छंद का अर्थ अभी उपलब्ध नहीं है।</p>') + '<a class="rcfull" href="' + u + '">पूरा छंद-पेज (भेजें · पसंद · PDF) ›</a>';
    }).catch(function () { location.href = u; });
  });
  /* v28: प्लेयर को उठाकर कहीं भी ले जाओ — जगह फ़ोन में याद */
  function placeP(el, key) {
    var p = null; try { p = JSON.parse(store.get(key, "null")); } catch (e) {}
    if (!p) { el.style.left = el.style.top = ""; el.classList.remove("moved"); return; }
    var w = el.offsetWidth, h = el.offsetHeight, x = p.x * innerWidth, y = p.y * innerHeight;
    x = Math.max(4, Math.min(innerWidth - w - 4, x)); y = Math.max(4, Math.min(innerHeight - h - 4, y));
    el.classList.add("moved"); el.style.left = x + "px"; el.style.top = y + "px";
  }
  function dragP(el, h, key) {
    placeP(el, key);
    var sx, sy, ox, oy, on = false;
    h.addEventListener("pointerdown", function (e) {
      if (e.target.closest("button,a,input")) return;
      on = true; var r = el.getBoundingClientRect(); sx = e.clientX; sy = e.clientY; ox = r.left; oy = r.top;
      el.classList.add("moved", "drag"); el.style.left = ox + "px"; el.style.top = oy + "px";
      try { h.setPointerCapture(e.pointerId); } catch (x) {}
      e.preventDefault();
    });
    h.addEventListener("pointermove", function (e) {
      if (!on) return;
      var x = Math.max(4, Math.min(innerWidth - el.offsetWidth - 4, ox + e.clientX - sx)), y = Math.max(4, Math.min(innerHeight - el.offsetHeight - 4, oy + e.clientY - sy));
      el.style.left = x + "px"; el.style.top = y + "px";
    });
    function end() { if (!on) return; on = false; el.classList.remove("drag"); store.set(key, JSON.stringify({ x: parseFloat(el.style.left) / innerWidth, y: parseFloat(el.style.top) / innerHeight })); }
    h.addEventListener("pointerup", end); h.addEventListener("pointercancel", end);
  }
  winOn("resize", function () { var m = document.getElementById("mini"), a = document.getElementById("amini"); if (m) placeP(m, "minipos"); if (a) placeP(a, "aminipos"); });
  function keepP() { return document.getElementById("mini") || document.getElementById("amini"); }
  /* ---------- 🎙 कवि की अपनी आवाज़ (v27): अपना ऑडियो — फ़ोन लॉक हो तब भी बजे, बोली जा रही पंक्ति चमके ---------- */
  function fmtT(x) { x = Math.max(0, Math.floor(x || 0)); return Math.floor(x / 60) + ":" + ("0" + x % 60).slice(-2); }
  function closeAud() {
    var A = window.__kcAU, m = document.getElementById("amini");
    if (A) { try { A.pause(); } catch (e) {} }
    if (m) m.remove();
    document.documentElement.classList.remove("apopen");
    [].forEach.call(document.querySelectorAll("[data-al].now"), function (x) { x.classList.remove("now"); });
    if (window.__kcAU) window.__kcAU.__key = "";
  }
  function audKey(A) {
    var T = A.__T || [], c = A.currentTime, k = "";
    for (var i = 0; i < T.length && T[i][0] <= c + 0.15; i++) k = T[i][1] + "-" + T[i][2];
    return k;
  }
  function audPaint(A) {
    var m = document.getElementById("amini"); if (!m) return;
    var k = audKey(A), here = location.pathname.indexOf(A.__u) === 0;
    if (k !== A.__key) { [].forEach.call(document.querySelectorAll("[data-al].now,[data-al].near,[data-al].inpad"), function (x) { x.classList.remove("now", "near", "inpad"); }); A.__key = k; A.__scrolled = 0; }
    if (here && k && k !== "0-0") {
      var els = document.querySelectorAll('[data-al="' + k + '"]');
      [].forEach.call(els, function (x) { x.classList.add("now"); });
      if (A.__w) { // v31 खिड़की: पूरा पद हल्का, आस-पास की पंक्तियाँ हरी — गायन के दोहराव में भी पाठ आँखों के सामने
        var pl = k.split("-"), pp = pl[0], li = +pl[1];
        [].forEach.call(document.querySelectorAll('[data-al^="' + pp + '-"]'), function (x) { if (x.getAttribute("data-al").split("-")[0] === pp) x.classList.add("inpad"); });
        [li - 1, li + 1].forEach(function (j) { [].forEach.call(document.querySelectorAll('[data-al="' + pp + "-" + j + '"]'), function (x) { x.classList.add("near"); }); });
      }
      if (els[0] && !A.paused && !A.__scrolled && store.get("afollow", "1") === "1") {
        var r = els[0].getBoundingClientRect();
        if (r.top < 80 || r.bottom > innerHeight - 190) els[0].scrollIntoView({ block: "center", behavior: "smooth" });
        A.__scrolled = 1;
      }
    }
    var pr = m.querySelector(".apr"), tm = m.querySelector(".atm"), pb = m.querySelector(".apb");
    if (pr && !pr.__drag) pr.value = A.duration ? Math.round(A.currentTime / A.duration * 1000) : 0;
    if (tm) tm.textContent = fmtT(A.currentTime) + " / " + fmtT(A.duration);
    if (pb) pb.textContent = A.paused ? "▶" : "⏸";
    var p = k.split("-")[0], lb = m.querySelector(".apd"); if (lb) lb.textContent = p ? " · पद " + p : "";
  }
  function audJump(A, dir) { // पिछला/अगला पद
    var T = A.__T || [], cur = +(audKey(A).split("-")[0] || 0), tgt = null;
    for (var i = 0; i < T.length; i++) {
      if (dir > 0 && T[i][1] > cur) { tgt = T[i][0]; break; }
      if (dir < 0 && T[i][1] === cur - 1 && T[i][2] === 1) tgt = T[i][0];
    }
    if (dir < 0 && tgt === null) tgt = 0;
    if (tgt !== null) { A.currentTime = tgt; A.play(); }
  }
  function openAud(b) {
    var mi = document.getElementById("mini"); if (mi) { mi.remove(); document.documentElement.classList.remove("mpopen"); }
    var src = b.getAttribute("data-src"), A = window.__kcAU;
    ga("audio_play", { item_id: b.getAttribute("data-u"), title: b.getAttribute("data-ti") });
    if (!A || A.__src !== src) {
      if (A) A.pause();
      A = new Audio(src); A.preload = "auto"; A.__src = src; window.__kcAU = A;
      ["timeupdate", "play", "pause", "loadedmetadata", "seeked"].forEach(function (ev) { A.addEventListener(ev, function () { audPaint(A); }); });
      A.addEventListener("ended", function () { audPaint(A); toast("🙏 वांणी पूरी हुई"); });
      A.addEventListener("error", function () { toast("ऑडियो नहीं चला — नेट जाँचें"); });
    }
    A.__T = JSON.parse(b.getAttribute("data-t") || "[]"); A.__u = b.getAttribute("data-u"); A.__key = ""; A.__w = b.getAttribute("data-w") === "1";
    var ti = b.getAttribute("data-ti"), ar = b.getAttribute("data-ar");
    var m = document.getElementById("amini");
    if (!m) { m = document.createElement("div"); m.id = "amini"; m.className = "amini noprint"; document.body.appendChild(m); }
    m.innerHTML = '<div class="ah"><span class="mg" aria-label="पकड़कर खिसकाएँ">⠿</span><a class="att" href="' + esc(A.__u) + '">🎙 ' + esc(ti) + '<span class="apd"></span></a><button class="mb" type="button" id="ax" aria-label="बंद करें">✕</button></div>' +
      '<div class="ac"><button class="mb" type="button" id="aprev" aria-label="पिछला पद">⏮</button><button class="mb" type="button" id="ab10" aria-label="10 सेकंड पीछे">↺</button>' +
      '<button class="apb" type="button" aria-label="चलाएँ या रोकें">▶</button><button class="mb" type="button" id="af10" aria-label="10 सेकंड आगे">↻</button><button class="mb" type="button" id="anext" aria-label="अगला पद">⏭</button>' +
      '<button class="mb afl' + (store.get("afollow", "1") === "1" ? " on" : "") + '" type="button" id="afl" aria-label="पंक्ति के साथ पेज चले">↕</button></div>' +
      '<input class="apr" type="range" min="0" max="1000" value="0" aria-label="ऑडियो में आगे-पीछे"><div class="atm">0:00</div>';
    document.documentElement.classList.add("apopen");
    m.classList.toggle("notime", !A.__T.length);
    dragP(m, m.querySelector(".ah"), "aminipos");
    m.querySelector(".apb").onclick = function () { if (A.paused) A.play(); else A.pause(); };
    document.getElementById("ax").onclick = closeAud;
    document.getElementById("ab10").onclick = function () { A.currentTime = Math.max(0, A.currentTime - 10); };
    document.getElementById("af10").onclick = function () { A.currentTime = Math.min(A.duration || 0, A.currentTime + 10); };
    document.getElementById("aprev").onclick = function () { audJump(A, -1); };
    document.getElementById("anext").onclick = function () { audJump(A, 1); };
    document.getElementById("afl").onclick = function () { var on = store.get("afollow", "1") !== "1"; store.set("afollow", on ? "1" : "0"); this.classList.toggle("on", on); toast(on ? "↕ पेज बोली जा रही पंक्ति के साथ चलेगा" : "पेज अपनी जगह रहेगा"); };
    var pr = m.querySelector(".apr");
    pr.oninput = function () { pr.__drag = 1; if (A.duration) m.querySelector(".atm").textContent = fmtT(pr.value / 1000 * A.duration) + " / " + fmtT(A.duration); };
    pr.onchange = function () { pr.__drag = 0; if (A.duration) A.currentTime = pr.value / 1000 * A.duration; };
    var st = +(b.getAttribute("data-st") || 0);
    if (st || A.ended || A.paused && !A.currentTime) A.currentTime = st;
    A.play().catch(function () {});
    if ("mediaSession" in navigator) {
      try {
        navigator.mediaSession.metadata = new MediaMetadata({ title: ti, artist: ar, album: "करणी माँ की चिरजाएँ · साहित्य", artwork: [{ src: "/icon-512.png", sizes: "512x512", type: "image/png" }, { src: "/icon-192.png", sizes: "192x192", type: "image/png" }] });
        var ms = navigator.mediaSession;
        ms.setActionHandler("play", function () { A.play(); });
        ms.setActionHandler("pause", function () { A.pause(); });
        ms.setActionHandler("seekbackward", function () { A.currentTime = Math.max(0, A.currentTime - 10); });
        ms.setActionHandler("seekforward", function () { A.currentTime = A.currentTime + 10; });
        ms.setActionHandler("previoustrack", function () { audJump(A, -1); });
        ms.setActionHandler("nexttrack", function () { audJump(A, 1); });
        try { ms.setActionHandler("seekto", function (d) { A.currentTime = d.seekTime; }); } catch (e) {}
      } catch (e) {}
    }
    audPaint(A);
  }
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest("button.aplay");
    if (b) { e.preventDefault(); openAud(b); return; }
    var A = window.__kcAU, l = e.target.closest && e.target.closest("[data-al]");
    if (l && A && document.getElementById("amini") && location.pathname.indexOf(A.__u) === 0 && !e.target.closest("a")) {
      var k = l.getAttribute("data-al").split("-"), T = A.__T || [];
      for (var i = 0; i < T.length; i++) if (T[i][1] === +k[0] && T[i][2] === +k[1]) { A.currentTime = T[i][0]; A.play(); A.__scrolled = 1; break; }
    }
  }, true);
  if (window.__kcAU && document.getElementById("amini")) audPaint(window.__kcAU);
  /* v30: 🎯 समय मिलाएँ — कान से सुनकर हर पंक्ति की शुरुआत पर टैप (?taal=1) */
  function taalMode() {
    var ab = document.querySelector("button.aplay"); if (!ab || !/[?&]taal=1/.test(location.search)) return;
    var L = [].slice.call(document.querySelectorAll(".rread [data-al]")); if (!L.length) return;
    var rec = [], i = 0, DELAY = 0.25, A = null;
    var p = document.createElement("div"); p.className = "taal noprint";
    p.innerHTML = '<div class="tth">🎯 समय मिलाएँ <small>हर पंक्ति गाना शुरू होते ही बड़ा बटन दबाएँ</small></div>' +
      '<button class="tgo" type="button">▶ ऑडियो शुरू करें</button><button class="ttap" type="button" disabled>👆 यह पंक्ति शुरू</button>' +
      '<div class="trow"><button type="button" class="trep">↺ यही दोबारा</button><button type="button" class="tun">⌫ हटाओ</button><button type="button" class="tdone">✅ भेजें</button></div><div class="tst"></div>';
    document.body.appendChild(p); document.documentElement.classList.add("taalon");
    function mark() {
      L.forEach(function (x, k) { x.classList.toggle("tnext", k === i); x.classList.toggle("tdone2", k < i); });
      if (L[i]) { var r = L[i].getBoundingClientRect(); if (r.top < 90 || r.bottom > innerHeight - 260) L[i].scrollIntoView({ block: "center", behavior: "smooth" }); }
      p.querySelector(".tst").textContent = rec.length + " टैप · अगली: " + (L[i] ? L[i].textContent.trim().slice(0, 34) : "सब पूरी ✅");
    }
    function now() { return Math.max(0, Math.round((A.currentTime - DELAY) * 100) / 100); }
    p.querySelector(".tgo").onclick = function () { openAud(ab); A = window.__kcAU; A.currentTime = 0; A.play(); p.querySelector(".ttap").disabled = false; this.style.display = "none"; mark(); };
    p.querySelector(".ttap").onclick = function () { if (!A || !L[i]) return; var k = L[i].getAttribute("data-al").split("-"); rec.push([now(), +k[0], +k[1]]); i++; mark(); };
    p.querySelector(".trep").onclick = function () { if (!A || !i) return; var k = L[i - 1].getAttribute("data-al").split("-"); rec.push([now(), +k[0], +k[1]]); toast("↺ पंक्ति दोबारा दर्ज"); mark(); };
    p.querySelector(".tun").onclick = function () { var r = rec.pop(); if (!r) return; var last = rec.length ? rec[rec.length - 1] : null; var same = last && last[1] === r[1] && last[2] === r[2]; if (!same && i > 0) i--; mark(); };
    p.querySelector(".tdone").onclick = function () {
      var t = "🎯 समय-तालिका: " + (document.querySelector(".binfo h2") || {}).textContent + "\n" + JSON.stringify(rec);
      copyText(t).then(function () { toast("📋 कॉपी हो गया — Claude को भेज दें"); });
      if (confirm("सूची कॉपी हो गई। WhatsApp खोलें?")) location.href = "https://wa.me/?text=" + encodeURIComponent(t);
    };
    mark();
  }

  /* ---------- 🎵 साथ चलता प्लेयर (v24): पेज बदलो, चिरजा बजती रहे ---------- */
  function ytEmbed(v, st0) {
    return "https://www.youtube-nocookie.com/embed/" + v + "?autoplay=1&rel=0&playsinline=1&enablejsapi=1&origin=" + encodeURIComponent(location.origin) + (st0 ? "&start=" + st0 : "");
  }
  var wlM = null;
  function miniWake() { try { if (navigator.wakeLock && document.getElementById("mini") && document.visibilityState === "visible") navigator.wakeLock.request("screen").then(function (w) { wlM = w; }).catch(function () {}); } catch (e) {} }
  docOn("visibilitychange", miniWake);
  function openMini(b) {
    closeAud();
    ga("video_play", { video_id: b.getAttribute("data-v"), chirja: b.getAttribute("data-n") || "", artist: b.getAttribute("data-a") || "" });
    var v = b.getAttribute("data-v"), st0 = +(b.getAttribute("data-s") || 0), k = b.getAttribute("data-k"), a = b.getAttribute("data-a"), n = b.getAttribute("data-n"), t = b.getAttribute("data-t");
    var m = document.getElementById("mini");
    if (!m) { m = document.createElement("div"); m.id = "mini"; m.className = "mini noprint"; document.body.appendChild(m); }
    var sm0 = store.get("minis2", "1") === "1"; m.classList.toggle("sm", sm0);
    var mala = store.get("mala", "0") === "1";
    m.setAttribute("data-n", n || "");
    if (!b.__pl) window.__kcPL = null; // हाथ से दूसरा वीडियो → प्लेलिस्ट रुकी
    m._it = vitOf(b); var PL = window.__kcPL;
    m.innerHTML = '<div class="mh"><span class="mg" aria-label="पकड़कर खिसकाएँ">⠿</span><span class="mt">🎵 <a href="/kalakar/' + esc(k) + '/">' + esc(a) + '</a>' + (n ? ' · <a href="/c/' + esc(n) + '/">चिरजा ' + esc(n) + '</a>' : "") + '</span>' +
      (n ? '<button class="mb ml' + (mala ? " on" : "") + '" type="button" id="minim" aria-label="चिरजा-माला: एक खत्म होते ही अगली" title="चिरजा-माला">🔁</button>' : "") +
      '<button class="mb" type="button" id="minif" aria-label="पसंद के वीडियो में जोड़ें">' + (isVfav(v) ? "❤️" : "♡") + '</button>' +
      (PL ? '<button class="mb" type="button" id="minin" aria-label="प्लेलिस्ट का अगला">⏭</button>' : "") +
      '<button class="mb" type="button" id="minis" aria-label="छोटा या बड़ा करें">' + (sm0 ? "⤢" : "⤡") + '</button>' +
      '<a class="mb" href="https://www.youtube.com/watch?v=' + v + (st0 ? '&t=' + st0 + 's' : "") + '" target="_blank" rel="noopener" aria-label="YouTube पर खोलें">↗</a><button class="mb" type="button" id="minix" aria-label="बंद करें">✕</button></div>' +
      '<a class="mrow" href="' + (n ? "/c/" + esc(n) + "/" : "/kalakar/" + esc(k) + "/") + '">' + (n ? "📖 चिरजा " + esc(n) + " के बोल ›" : "🎤 " + esc(a) + " ›") + '</a>' +
      '<iframe id="miniif" src="' + ytEmbed(v, st0) + '" title="' + esc(t || a) + '" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>';
    document.documentElement.classList.add("mpopen");
    var ifr = document.getElementById("miniif");
    ifr.onload = function () { try { ifr.contentWindow.postMessage(JSON.stringify({ event: "listening", id: 1, channel: "widget" }), "*"); } catch (e) {} };
    document.getElementById("minix").onclick = function () { m.remove(); document.documentElement.classList.remove("mpopen"); if (wlM) { try { wlM.release(); } catch (e) {} wlM = null; } };
    document.getElementById("minis").onclick = function () { var sm = !m.classList.contains("sm"); m.classList.toggle("sm", sm); store.set("minis2", sm ? "1" : "0"); this.textContent = sm ? "⤢" : "⤡"; placeP(m, "minipos"); };
    dragP(m, m.querySelector(".mh"), "minipos");
    document.getElementById("minif").onclick = function () { toggleVfav(m._it); };
    if (PL) { document.getElementById("minin").onclick = function () { plNext(); }; var mt = m.querySelector(".mt"); if (mt) mt.insertAdjacentHTML("afterbegin", '<b class="plc">🎶 ' + (PL.i + 1) + "/" + PL.l.length + "</b> "); }
    var mb = document.getElementById("minim");
    if (mb) mb.onclick = function () { var on = store.get("mala", "0") !== "1"; store.set("mala", on ? "1" : "0"); mb.classList.toggle("on", on); toast(on ? "🔁 चिरजा-माला चालू — यह खत्म होते ही अगली चिरजा" : "चिरजा-माला बंद"); };
    miniWake();
  }
  // वीडियो खत्म → चिरजा-माला: अगली चिरजा का सबसे ऊपर वाला वीडियो, और चिरजा-पेज पर हों तो पाठ भी अगला
  winOn("message", function (e) {
    if (!/youtube(-nocookie)?\.com$/.test((e.origin || "").replace(/^https?:\/\//, ""))) return;
    var d; try { d = typeof e.data === "string" ? JSON.parse(e.data) : e.data; } catch (x) { return; }
    var ended = d && ((d.event === "onStateChange" && d.info === 0) || (d.event === "infoDelivery" && d.info && d.info.playerState === 0));
    if (!ended) return;
    var m0 = document.getElementById("mini");
    if (m0 && window.__kcPL && !m0._ending) { m0._ending = 1; plNext(); return; }
    var m = document.getElementById("mini"); if (!m || store.get("mala", "0") !== "1" || m._ending) return;
    var n = +(m.getAttribute("data-n") || 0); if (!n) return;
    m._ending = 1;
    (D ? Promise.resolve(D) : fetch("/data.json?v=" + VER).then(function (r) { return r.json(); }).then(function (x) { D = x; return x; })).then(function (DD) {
      for (var j = n; j < DD.length; j++) {
        var c = DD[j], yv = (c.yv || []).filter(function (r) { return r[6] !== "अन्य"; });
        if (!yv.length) yv = c.yv || [];
        if (yv.length) {
          var r = yv[0], fake = document.createElement("button");
          fake.setAttribute("data-v", r[0]); fake.setAttribute("data-k", r[1]); fake.setAttribute("data-a", r[2]); fake.setAttribute("data-t", r[4] || ""); fake.setAttribute("data-n", c.n); if (r[7]) fake.setAttribute("data-s", r[7]);
          openMini(fake); toast("🔁 अगली: चिरजा " + c.n);
          if (/^\/c\/\d+\/?$/.test(location.pathname)) softGo("/c/" + c.n + "/", true);
          return;
        }
      }
      toast("🙏 चिरजा-माला पूरी");
    }).catch(function () { m._ending = 0; });
  });
  // साथ चलता प्लेयर: प्लेयर खुला हो तो साइट के अंदर के लिंक पर पूरा पेज रीलोड नहीं, सिर्फ़ #app बदलता है
  function softGo(url, push) {
    return fetch(url, { credentials: "same-origin" }).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (h) {
      var d = new DOMParser().parseFromString(h, "text/html"), na = d.getElementById("app"), oa = document.getElementById("app");
      if (!na || !oa) throw 0;
      if (push) history.pushState({ soft: 1 }, "", url);
      document.title = d.title;
      ga("page_view", { page_location: location.href, page_path: location.pathname, page_title: d.title });
      [].forEach.call(document.querySelectorAll(".usx,.sheet,.pm"), function (x) { x.remove(); });
      document.documentElement.classList.remove("usopen");
      oa.innerHTML = na.innerHTML;
      var hs = location.hash && document.getElementById(location.hash.slice(1));
      if (hs) hs.scrollIntoView(); else window.scrollTo(0, 0);
      var sc = document.createElement("script"); sc.src = "/app.js?v=" + VER; document.body.appendChild(sc); // नई पीढ़ी — यह पीढ़ी अब चुप
    }).catch(function () { location.href = url; });
  }
  document.addEventListener("click", function (e) {
    if (!live() || !keepP()) return;
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest("a[href]"); if (!a) return;
    if (a.closest("#mini") && !/^\/(kalakar|c)\//.test(a.getAttribute("href"))) return;
    var href = a.getAttribute("href");
    if (a.target || a.hasAttribute("download") || /^(https?:|mailto:|tel:|whatsapp:|#)/.test(href) && !(href.indexOf(location.origin) === 0)) return;
    var u = new URL(href, location.href);
    if (u.origin !== location.origin || /\.(pdf|json|jpg|png|webp|zip)$/i.test(u.pathname)) return;
    if (u.pathname === location.pathname && u.search === location.search && u.hash) return; // उसी पेज पर #
    e.preventDefault(); e.stopImmediatePropagation();
    softGo(u.pathname + u.search + u.hash, true);
  }, true);
  winOn("popstate", function () { if (keepP()) softGo(location.pathname + location.search + location.hash, false); });
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest("button.bj");
    if (!b) return;
    e.preventDefault(); e.stopImmediatePropagation();
    var ux = document.querySelector(".usx"); if (ux && ux.contains(b)) { ux.remove(); document.documentElement.classList.remove("usopen"); }
    openMini(b);
  }, true);
  function related(c) { // v41: build.py के related() जैसा ही
    var t = c.tags[0], L = D.filter(function (x) { return x.tags[0] === t; }), i = L.indexOf(c), seen = {}, sg = [], sm = [], j;
    (c.yv || []).slice().sort(function (a, b) { return (a[6] === "अन्य") - (b[6] === "अन्य"); }).forEach(function (v) { if (!seen[v[1]]) { seen[v[1]] = 1; sg.push(v); } });
    for (j = 1; j <= Math.min(3, L.length - 1); j++) sm.push(L[(i + j) % L.length]);
    return '<section class="jud noprint"><h3>इससे जुड़ा</h3>' +
      (sg.length ? '<div class="chips judk">' + sg.slice(0, 10).map(function (v) { return '<a class="chip" href="/kalakar/' + v[1] + '/">🎤 ' + esc(v[2]) + '</a>'; }).join("") + '</div>' : "") +
      (sm.length ? '<ul class="list card">' + sm.map(function (x) { return '<li><a href="/c/' + x.n + '/" data-go><span class="n">' + x.n + '</span><span><span class="t">' + esc(x.t) + '</span></span><i class="cv">›</i></a></li>'; }).join("") + '</ul>' : "") +
      '<div class="duo"><a class="dcard" href="/mata/' + (MSL[t] || "mataji") + '/"><b>' + dn(t) + '</b><small>सभी चिरजाएँ, कलाकार, वीडियो</small></a><a class="dcard" href="/sahitya/isardas-ji/deviyaan/"><b>देवियांण</b><small>महात्मा ईसरदास जी</small></a></div></section>';
  }
  function lsnRow(c, n) { // v40: पाठ के ऊपर एक पंक्ति — सबसे ऊपर वाले कलाकार की आवाज़ + "सभी ↓"
    var l = c.yv || []; if (!l.length) return "";
    var v = l.filter(function (x) { return x[6] !== "अन्य"; })[0] || l[0];
    return '<div class="lsn noprint"><button class="yt bj lp" type="button" data-v="' + v[0] + '" data-n="' + n + '" data-k="' + v[1] + '" data-a="' + esc(v[2]) + '" data-t="' + esc(v[4]) + '"' + (v[7] ? ' data-s="' + v[7] + '"' : "") + '><i>▶</i><span>सुनें · ' + esc(v[2]) + '</span></button><a class="lall" href="#bhj' + n + '">सभी ' + l.length + ' ↓</a></div>';
  }
  function chirjaArticle(n) {
    var c = D[n - 1], k = 0, ind = c["in"] || [], a = document.createElement("article");
    a.setAttribute("data-n", n);
    a.innerHTML = '<div class="ahead"><span class="n">' + n + '</span><div class="at"><h2 class="ctitle">' + esc(c.t) + '</h2></div>' +
      '<span class="abar"><span class="dtags">' + c.tags.map(function (t) { return '<a href="/mata/' + (MSL[t] || "mataji") + '/">' + dn(t) + ' ›</a>'; }).join("") + '</span><button class="ib" data-a="pm" aria-label="पाठ-मोड">📺</button><button class="ib wa" data-a="wa" aria-label="WhatsApp पर भेजें">' + WASVG + '</button><button class="ib" data-sh="sheet" aria-label="शेयर — लिंक, QR, दूसरे ऐप">📤</button><a class="ib pdfi" href="/pdf/c/' + n + '.pdf?v=' + VER + '" download aria-label="PDF डाउनलोड">📕</a><button class="ib fvb" data-fu="/c/' + n + '/" data-t="चिरजा ' + n + ': ' + esc(c.t) + '" data-s="चिरजा · ' + esc(c.tags.join(", ")) + '" aria-label="पसंद">♡</button></span></div>' +
      lsnRow(c, n) + '<div class="lyr"><div class="paper">' + c.s.map(function (s, si) {
        return '<div class="st' + (s.k === "टेर" ? " tek" : "") + '">' + (s.k === "दोहा" ? '<div class="h">दोहा</div>' : "") +
          s.l.map(function (l, li) { return '<div class="ln' + (ind[k++] ? " in" : "") + '" data-l="' + si + "-" + li + '"><span>' + esc(l) + '</span></div>'; }).join("") + '</div>';
      }).join("") + '</div></div>' + bhajanRow(c, n) + related(c) + koshMore(c);
    fillRel(a); paintFav(a);
    return a;
  }
  function reader(n, hl) {
    stopReader();
    var c0 = D[n - 1];
    app.innerHTML = hdr('href="/chirja/" data-go aria-label="सूची"', "चिरजा " + n) +
      '<div class="terbar noprint" id="tb"><b>टेर</b><div class="tm" id="tm"></div></div>' +
      '<div class="wrap"><div id="flow"></div><div class="fend">🙏 जय माँ करणी · सभी ' + D.length + ' चिरजाएँ पूरी</div>' + FOOT + '</div>';
    var flow = document.getElementById("flow"), tm = document.getElementById("tm"), h1 = document.querySelector(".top h1");
    var tb = document.getElementById("tb"), hd = document.querySelector(".top"); if (tb && hd) tb.style.top = hd.offsetHeight + "px";
    FL = Flow({
      box: flow, keys: D.map(function (c) { return "/c/" + c.n + "/"; }), start: n - 1, name: "lastc",
      render: function (i) { return chirjaArticle(i + 1); },
      label: function (i) { return '📍 <b>चिरजा ' + (i + 1) + '</b><small>' + (i + 1) + '/' + D.length + '</small>'; },
      text: function (i) { return "चिरजा " + (i + 1); },
      onCur: function (i) {
        var c = D[i], t = terOf(c);
        h1.textContent = "चिरजा " + c.n; document.title = "चिरजा " + c.n + " — " + c.t + " | करणी माँ की चिरजाएँ";
        tm.innerHTML = t ? t.l.map(esc).join("<br>") : esc(c.t);
      },
      ready: function () {
        if (hl) { var el = flow.querySelector('[data-l="' + hl + '"]'); if (el) { el.classList.add("hl"); setTimeout(function () { el.scrollIntoView({ block: "center" }); }, 60); } }
      }
    });
    var tRaf = 0;
    function terShow() { // टेर ऊपर निकल जाए तभी पट्टी — एक ही टेर दो बार न दिखे, पर हमेशा सामने रहे
      tRaf = 0; if (!tb || !document.body.contains(tb)) return;
      var hh = hd.offsetHeight, a = null;
      [].forEach.call(flow.children, function (x) { var r = x.getBoundingClientRect(); if (r.top <= hh + 60 && r.bottom > hh + 60) a = x; });
      var tk = a && (a.querySelector(".st.tek") || a.querySelector(".st")), ly = a && a.querySelector(".lyr");
      tb.classList.toggle("on", !!(tk && tk.getBoundingClientRect().bottom < hh + 4 && ly.getBoundingClientRect().bottom > hh + 90));
    }
    winOn("scroll", function () { if (!tRaf) tRaf = requestAnimationFrame(terShow); }, { passive: true });
    flow.onclick = function (e) {
      var la = e.target.closest("a.lall"); if (la) { e.preventDefault(); var bt = document.getElementById(la.getAttribute("href").slice(1)); if (bt) window.scrollTo(0, bt.getBoundingClientRect().top + window.scrollY - 70); return; }
      var b = e.target.closest("[data-a]"); if (!b) return;
      var m = +b.closest("article").getAttribute("data-n"), c = D[m - 1];
      var act = b.getAttribute("data-a");
      if (act === "pm") pathMode(c, m);
      else if (act === "wa" || act === "cp") shareText(chirjaText(c, m), act);
    };
    applyPrefs(); wake();
    if (new URLSearchParams(location.search).get("path") === "1") pathMode(c0, n);
  }

  /* ---------- 📺 पाठ-मोड: एक बार में एक अंतरा, अगली पंक्ति की झलक ---------- */
  function pathMode(c, n) {
    var rep = store.get("pmter", "1") === "1", pfs = +store.get("pfs", "34"), i = 0, seq = [];
    function build() {
      seq = []; var a = 0, ter = null;
      c.s.forEach(function (s) { if (s.k === "टेर" && !ter) ter = s; });
      c.s.forEach(function (s) {
        var lab = s.k === "अंतरा" || s.k === "अंत" ? "" : s.k; a++;
        seq.push({ s: s, lab: lab });
        if (rep && ter && s.k === "अंतरा") seq.push({ s: ter, lab: "टेर (दोहराएँ)" });
      });
    }
    build();
    var el = document.createElement("div"); el.className = "pm"; el.setAttribute("role", "dialog");
    document.body.appendChild(el); document.body.style.overflow = "hidden";
    try { if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen().catch(function () {}); } catch (e) {}
    function draw() {
      var cur = seq[i], nx = seq[i + 1];
      el.style.setProperty("--pfs", pfs + "px");
      el.innerHTML = '<div class="pt"><b>चिरजा ' + n + ' · ' + esc(c.t) + '</b>' +
        '<button data-a="m">A−</button><button data-a="p">A+</button><button data-a="t" class="' + (rep ? "on" : "") + '">टेर ↻</button><button data-a="x" aria-label="बंद करें">✕</button></div>' +
        '<div class="pb' + (cur.s.k === "टेर" ? " tk" : "") + '"><div class="lab">' + (cur.lab ? esc(cur.lab) + ' · ' : "") + (i + 1) + '/' + seq.length + '</div>' +
        cur.s.l.map(function (l) { return '<p class="pl">' + esc(l) + '</p>'; }).join("") + '</div>' +
        '<div class="nx">' + (nx ? '<i>अगला' + (nx.lab ? ' (' + esc(nx.lab) + ')' : "") + ':</i> ' + esc(nx.s.l[0]) : '<i>— पूर्ण —</i> जय माँ करणी 🙏') + '</div>' +
        '<div class="tz l" data-a="prev"></div><div class="tz r" data-a="next"></div><div class="pg"><span style="width:' + ((i + 1) / seq.length * 100) + '%"></span></div>';
    }
    function close() { el.remove(); document.body.style.overflow = ""; document.removeEventListener("keydown", key); try { if (document.fullscreenElement) document.exitFullscreen(); } catch (e) {} }
    function go_(d) { i = Math.max(0, Math.min(seq.length - 1, i + d)); draw(); }
    function key(e) {
      if (["ArrowRight", "ArrowDown", "PageDown", " ", "Enter"].indexOf(e.key) >= 0) { e.preventDefault(); go_(1); }
      else if (["ArrowLeft", "ArrowUp", "PageUp"].indexOf(e.key) >= 0) { e.preventDefault(); go_(-1); }
      else if (e.key === "Escape") close();
    }
    docOn("keydown", key);
    el.addEventListener("click", function (e) {
      var a = e.target.getAttribute("data-a") || (e.target.closest(".pb,.nx") ? "next" : "");
      if (a === "next") go_(1); else if (a === "prev") go_(-1);
      else if (a === "x") close();
      else if (a === "m" || a === "p") { pfs = Math.max(20, Math.min(72, pfs + (a === "p" ? 4 : -4))); store.set("pfs", pfs); draw(); }
      else if (a === "t") { var cs = seq[i].s; rep = !rep; store.set("pmter", rep ? "1" : "0"); build(); i = Math.max(0, seq.findIndex(function (x) { return x.s === cs; })); draw(); }
    });
    wake(); draw();
  }

  function about() {
    stopReader();
    var el = document.getElementById("about-tpl");
    if (el) return; /* static about page already rendered */
    location.href = "/about/";
  }

  function saveOffline() {
    if (!("caches" in window)) { toast("इस फोन में ऑफलाइन सेव नहीं हो सकता"); return; }
    var urls = ["/karni-chirja.pdf"].concat(D.map(function (c) { return "/c/" + c.n + "/"; }));
    toast("सेव हो रहा है…");
    caches.open("kc-pages").then(function (cache) { return cache.addAll(urls); })
      .then(function () { toast("✓ सारी चिरजाएँ ऑफलाइन सेव हो गईं"); })
      .catch(function () { toast("इंटरनेट चेक करके फिर दबाएँ"); });
  }

  function route() {
    markTab(); setTimeout(showInstall, 0);
    if (document.querySelector("[data-sahitya]")) return;
    if (!D) { if (!document.querySelector("[data-home]")) location.reload(); return; }
    var p = location.pathname, m = p.match(/^\/c\/(\d+)\/?$/);
    if (m && +m[1] >= 1 && +m[1] <= D.length) {
      var l = new URLSearchParams(location.search).get("l");
      reader(+m[1], l);
    } else if (/^\/about\/?$/.test(p)) about();
    else if (/^\/chirja\/?$/.test(p)) chirjaList();
    else if (p === "/" && !document.querySelector("[data-home]")) location.reload();
    else if (p === "/") landing();
    else chirjaList();
  }

  /* ---------- साहित्य: पेज पहले से बने हैं, सिर्फ़ बटन चलाने हैं ---------- */
  /* ---------- साहित्य: अर्थ छुपे/दिखें (पाठक साहित्य की तरह पढ़े, चाहे तो अर्थ खोले) ---------- */
  function arthOn() { return store.get("arth", "0") === "1"; }
  function applyArth(root) {
    var on = arthOn();
    [].forEach.call((root || document).querySelectorAll("details.arth"), function (d) { d.open = on; });
    var bt = document.getElementById("arb"); if (bt) { bt.textContent = on ? "📖 अर्थ: दिख रहे" : "📖 अर्थ: छुपे"; bt.classList.toggle("on", on); }
  }
  docOn("click", function (e) {
    if (!e.target.closest || !document.querySelector("[data-sahitya]")) return;
    if (e.target.closest("#arb")) { store.set("arth", arthOn() ? "0" : "1"); applyArth(); return; }
    var m = e.target.closest(".mool");
    if (m && !e.target.closest("a")) { var d = m.parentNode.querySelector("details.arth"); if (d) { d.open = !d.open; if (d.open) setTimeout(function () { d.scrollIntoView({ behavior: "smooth", block: "nearest" }); }, 30); } }
  });
  function sahityaFlow() {
    var box = document.querySelector("[data-flow]"); if (!box || !window.fetch || !window.DOMParser) return;
    fetch(box.getAttribute("data-flow")).then(function (r) { return r.json(); }).then(function (F) {
      var keys = F.items.map(function (x) { return x.u; }), start = keys.indexOf(box.getAttribute("data-cur"));
      if (start < 0) return;
      document.body.classList.add("flowing");
      var h1 = document.querySelector(".top h1"), hs = document.querySelector(".top .hsub");
      FL = Flow({
        box: box, keys: keys, start: start, name: "lasts", initialEl: box.firstElementChild,
        added: function (el) { applyArth(el); decorateSah(el.parentNode || el); },
        render: function (i) {
          return fetch(keys[i]).then(function (r) { return r.text(); }).then(function (h) {
            var a = new DOMParser().parseFromString(h, "text/html").querySelector("[data-flow] > article");
            if (a) a.setAttribute("data-u", keys[i]);
            return a ? document.importNode(a, true) : null;
          });
        },
        label: function (i) { return '📍 <b>' + esc(F.items[i].t) + '</b><small>' + (i + 1) + '/' + keys.length + '</small>'; },
        text: function (i) { return F.items[i].t; },
        onCur: function (i) {
          if (h1) h1.textContent = F.items[i].t;
          if (hs) hs.textContent = F.book;
          document.title = F.items[i].t + " — " + F.book + " | साहित्य";
          [].forEach.call(document.querySelectorAll(".grid a"), function (a) { a.classList.toggle("on", a.getAttribute("href") === keys[i]); });
        }
      });
    }).catch(function () {});
  }
  function sahitya() {
    var b = function (id) { return document.getElementById(id); }; applyPrefs(); applyArth(); decorateSah(); sahityaFlow();
    var sheet = null;
    function closeSheet() { if (sheet) { sheet.remove(); sheet = null; } }
    docOn("click", function (e) {
      var a = e.target.closest && e.target.closest("sup a[href^='#']");
      if (a) {
        var t = document.getElementById(a.getAttribute("href").slice(1));
        if (!t) return;
        e.preventDefault(); closeSheet();
        sheet = document.createElement("div"); sheet.className = "sheet";
        var sp = a.parentNode.previousSibling, w = "";
        while (sp && !w) { w = (sp.textContent || "").trim().split(/\s+/).pop() || ""; sp = sp.previousSibling; }
        w = w.replace(/^[\u0027\u2018\u2019"(]+|[,।|.;:)]+$/g, "");
        sheet.innerHTML = '<button class="sx" aria-label="बंद करें">✕</button><b>शब्दार्थ' + (w ? ': <span style="color:var(--mar);font-size:1.15em">' + esc(w) + '</span>' : "") + '</b><div>' + esc(t.textContent) + '</div><a class="sl" href="#' + t.id + '">सारे शब्दार्थ देखें ↓</a>';
        document.body.appendChild(sheet); return;
      }
      if (sheet && (!sheet.contains(e.target) || e.target.closest(".sx,.sl"))) closeSheet();
    });
    if (b("sh")) b("sh").onclick = function () {
      var txt = "🙏 " + document.title.split(" | ")[0] + "\n" + location.origin + location.pathname;
      if (navigator.share) navigator.share({ title: document.title, text: txt }).catch(function () {});
      else location.href = "https://wa.me/?text=" + encodeURIComponent(txt);
    };
  }
  function plPlay(list, i) {
    if (!list.length) return;
    window.__kcPL = { l: list, i: i };
    var it = list[i], fb = document.createElement("button");
    ["v", "k", "a", "n", "t", "s"].forEach(function (k) { if (it[k]) fb.setAttribute("data-" + k, it[k]); });
    fb.__pl = 1; openMini(fb);
  }
  function plNext() {
    var P = window.__kcPL; if (!P) return;
    if (P.i + 1 >= P.l.length) { window.__kcPL = null; toast("🙏 पसंद की प्लेलिस्ट पूरी हुई"); return; }
    plPlay(P.l, P.i + 1);
  }
  function pasand() {
    var box = document.getElementById("pasand");
    var tab = store.get("ptab", vfavs().length ? "v" : "p");
    function vrow(f, i) {
      return '<li class="pv"><img src="https://i.ytimg.com/vi/' + esc(f.v) + '/mqdefault.jpg" alt="" loading="lazy"><span class="pvx"><b>' + esc(f.t || "चिरजा") + '</b><small>🎤 ' + esc(f.a) + (f.n ? " · चिरजा " + esc(f.n) : "") + '</small></span>' +
        '<span class="pvb"><button type="button" data-pv="play" data-i="' + i + '" aria-label="यहीं से चलाएँ">▶</button>' + (i ? '<button type="button" data-pv="up" data-i="' + i + '" aria-label="ऊपर करें">↑</button>' : "") + '<button type="button" data-pv="del" data-i="' + i + '" aria-label="हटाएँ">✕</button></span></li>';
    }
    function prow(f) {
      var ext = /^https?:/.test(f.u);
      return '<li class="kr"><a href="' + esc(f.u) + '"' + (ext ? ' target="_blank" rel="noopener"' : "") + '><span class="n">' + (/^\/c\//.test(f.u) ? "🪔" : /^\/sahitya\//.test(f.u) ? "📜" : "📚") + '</span><span><span class="t">' + esc(f.t || f.u) + '</span><span class="tags">' + esc(f.s || "") + '</span></span>' + (ext ? '<i class="ext">↗</i>' : '<i class="cv">›</i>') + '</a><button class="fv on" type="button" data-u="' + esc(f.u) + '" aria-label="हटाएँ">❤️</button></li>';
    }
    function draw() {
      var V = vfavs(), P = favs();
      var g = { c: [], s: [], k: [] };
      P.forEach(function (f) { (/^\/c\//.test(f.u) ? g.c : /^\/sahitya\//.test(f.u) ? g.s : g.k).push(f); });
      var h = '<div class="ptabs"><button type="button" data-pt="v" class="' + (tab === "v" ? "on" : "") + '">🎵 पसंद के वीडियो <small>' + V.length + '</small></button><button type="button" data-pt="p" class="' + (tab === "p" ? "on" : "") + '">📜 पाठ व साहित्य <small>' + P.length + '</small></button></div>';
      if (tab === "v") {
        h += V.length ? '<div class="pplay"><button type="button" data-pv="all">▶ सब चलाएँ</button><button type="button" data-pv="mix">🔀 मिलाकर चलाएँ</button></div><ul class="pvl">' + V.map(vrow).join("") + "</ul><p class=\"intro\" style=\"font-size:13px\">एक वीडियो खत्म होते ही अगला अपने-आप चलेगा। सूची आपके फ़ोन में ही रहती है।</p>"
          : '<div class="pempty"><div style="font-size:40px">♡</div><p>अभी कोई वीडियो नहीं जुड़ा।<br>किसी भी चिरजा-वीडियो के कोने में ♡ दबाइए, या चलते वीडियो की पट्टी पर ♡ — वह यहाँ आ जाएगा और आपकी अपनी प्लेलिस्ट बन जाएगी।</p></div>';
      } else {
        h += P.length ? [["c", "🪔 चिरजा-पाठ"], ["s", "📜 साहित्य"], ["k", "📚 ज्ञान-कोश"]].filter(function (x) { return g[x[0]].length; }).map(function (x) { return '<h3 class="sec">' + x[1] + ' <small>' + g[x[0]].length + '</small></h3><ul class="list klist">' + g[x[0]].map(prow).join("") + "</ul>"; }).join("")
          : '<div class="pempty"><div style="font-size:40px">♡</div><p>अभी कुछ नहीं जुड़ा।<br>चिरजा, छंद या ज्ञान-कोश की किसी भी रचना पर ♡ दबाइए — वह यहाँ आ जाएगी।</p></div>';
      }
      box.innerHTML = h;
    }
    draw(); box.__draw = draw;
    box.addEventListener("click", function (e) {
      var t = e.target.closest("[data-pt]"); if (t) { tab = t.getAttribute("data-pt"); store.set("ptab", tab); draw(); return; }
      var b = e.target.closest("[data-pv]"); if (!b) return;
      var k = b.getAttribute("data-pv"), i = +(b.getAttribute("data-i") || 0), V = vfavs();
      if (k === "all") plPlay(V, 0);
      else if (k === "mix") { var M = V.slice(); for (var j = M.length - 1; j > 0; j--) { var r = Math.floor(Math.random() * (j + 1)), x = M[j]; M[j] = M[r]; M[r] = x; } plPlay(M, 0); }
      else if (k === "play") plPlay(V, i);
      else if (k === "up" && i) { var y = V[i]; V[i] = V[i - 1]; V[i - 1] = y; vsave(V); draw(); }
      else if (k === "del") { V.splice(i, 1); vsave(V); draw(); paintVfav(); toast("हटाया"); }
    });
    docOn("click", function (e) { if (e.target.closest && e.target.closest("button.fv")) setTimeout(draw, 0); });
  }
  /* ---------- 📚 ज्ञान-कोश: वीडियो टैप पर ही लोड, खोज, कवि-छँटाई ---------- */
  function kosh() {
    docOn("click", function (e) {
      var y = e.target.closest && e.target.closest("button.yt");
      if (!y) return;
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + y.getAttribute("data-v") + "?autoplay=1&rel=0";
      f.className = "ytf"; f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen"; f.allowFullscreen = true; f.title = y.getAttribute("aria-label") || "वीडियो";
      y.replaceWith(f);
    });
    var kf = document.querySelector(".kf");
    if (kf) kf.addEventListener("input", function () {
      var q = kf.value.trim().toLowerCase();
      [].forEach.call(document.querySelectorAll(".kfl li"), function (li) { li.style.display = !q || li.textContent.toLowerCase().indexOf(q) >= 0 ? "" : "none"; });
    });
    var kq = document.getElementById("kq"), out = document.getElementById("kres"), K = null, t = null;
    if (!kq) return;
    var VI = { "चिरजा": "🪔", "गीत": "🎶", "छंद": "📿", "दोहे": "✒️", "कवित्त-सवैया": "📜", "काव्य": "🌼", "कविता": "🖋️", "ग़ज़ल": "🎼", "बात": "🗣️", "लेख": "📰", "जीवनी": "👤", "वीडियो": "▶️", "ग्रंथ-सूची": "📚" };
    function norm(x) { return String(x).toLowerCase().replace(/[\u093c\u0901\u0902\u0903\u094d]/g, "").replace(/ळ/g, "ल").replace(/ड़/g, "ड").replace(/ढ़/g, "ढ").replace(/[“”"'‘’!।,.\-–]/g, " ").replace(/\s+/g, " ").trim(); }
    function run() {
      var q = norm(kq.value);
      if (q.length < 2) { out.innerHTML = ""; return; }
      var ws = q.split(" "), hits = [];
      for (var i = 0; i < K.length && hits.length < 80; i++) {
        var h = K[i]._n || (K[i]._n = norm(K[i][0] + " " + K[i][1] + " " + K[i][2]));
        if (ws.every(function (w) { return h.indexOf(w) >= 0; })) hits.push(K[i]);
      }
      out.innerHTML = '<div class="box"><div class="khead">' + (hits.length ? hits.length + (hits.length === 80 ? "+" : "") + " मिले" : "कुछ नहीं मिला — दूसरा शब्द लिखें") + '</div><ul class="list klist">' +
        hits.map(function (r) { return '<li class="kr"><a href="https://charans.org' + esc(r[3]) + '" target="_blank" rel="noopener"><span class="n">' + (VI[r[2]] || "📄") + '</span><span><span class="t">' + esc(r[0]) + '</span><span class="tags">' + esc([r[2], r[1]].filter(Boolean).join(" · ")) + (r[4] ? " · ▶" : "") + '</span></span><i class="ext">↗</i></a></li>'; }).join("") + "</ul></div>";
    }
    kq.addEventListener("input", function () {
      clearTimeout(t);
      t = setTimeout(function () {
        if (K) return run();
        fetch("/kosh.json?v=" + VER).then(function (r) { return r.json(); }).then(function (d) { K = d; run(); }).catch(function () { out.innerHTML = '<p class="intro">खोज के लिए नेट चाहिए।</p>'; });
      }, 180);
    });
  }
  function kalFind() { // v40: कलाकार-सूची में नाम से खोज
    var q = document.getElementById("kfind"); if (!q) return;
    var L = [].map.call(document.querySelectorAll(".kbx li"), function (li) { var n = li.querySelector(".t").textContent; return { li: li, t: n.toLowerCase(), s: skel(n) }; });
    q.oninput = function () {
      var v = q.value.trim().toLowerCase(), s = v && skel(v), c = 0;
      L.forEach(function (x) { var ok = !v || x.t.indexOf(v) >= 0 || (s && x.s.indexOf(s) >= 0); x.li.hidden = !ok; if (ok) c++; });
      [].forEach.call(document.querySelectorAll(".kbx details, details.kbx"), function (d) { d.open = !!v; d.hidden = !!v && !d.querySelector("li:not([hidden])"); });
      var k = document.getElementById("kfc"); k.hidden = !v; k.textContent = c ? c + " मिले" : "कोई नहीं मिला — नाम का कम हिस्सा लिखकर देखें";
    };
  }
  markTab(); setTimeout(showInstall, 0); kalFind();
  kosh(); paintFav();
  if (document.getElementById("pasand")) pasand();
  if (document.querySelector("[data-sahitya]")) { sahitya(); }
  else if (document.querySelector("[data-home]")) { landing(); winOn("popstate", function () { if (keepP()) return; if (location.pathname !== "/") location.reload(); }); }
  else fetch("/data.json?v=" + VER).then(function (r) { return r.json(); }).then(function (d) { D = d; buildIndex(); route(); })
    .catch(function () { /* keep the pre-rendered page */ });

  if ("serviceWorker" in navigator) winOn("load", function () { navigator.serviceWorker.register("/sw.js", { updateViaCache: "none" }).catch(function () {}); });
})();
