/* करणी माँ की चिरजाएँ — app.js (no libraries, works offline) */
(function () {
  var VER = ((document.currentScript && document.currentScript.src) || "").split("v=")[1] || "";
  "use strict";
  var MYGEN = window.__kcGen = (window.__kcGen || 0) + 1; // v24: साथ चलते प्लेयर के लिए app.js बिना रीलोड दोबारा चलता है — पुरानी पीढ़ी चुप
  var KSPH = __SPH__, KSP = __SPR__, KAVX = __KAVX__; // ★ स्पेशल चिरजाएँ
  function live() { return window.__kcGen === MYGEN; }
  function onEl(el, t, f, o) { var h = function (e) { if (live()) return f.call(this, e); }; el.addEventListener(t, h, o); return function () { el.removeEventListener(t, h, o); }; }
  function docOn(t, f, o) { return onEl(document, t, f, o); } // लौटाया function बुलाओ तो listener हटे
  function winOn(t, f, o) { return onEl(window, t, f, o); }
  /* v74: version.json = {v: app.js, c: app.css, d: सब पेज, j: {फ़ाइल या फ़ोल्डर: मुहर}, b: बचत}.
     हर JSON की अपनी मुहर, ताकि हमारे बदलाव पर वही फ़ाइल दोबारा उतरे जो सचमुच बदली */
  var CSSV = ((document.querySelector('link[href^="/app.css"]') || { href: "" }).href.split("v=")[1]) || "";
  var VJ = null, VJp = null, VD0 = "";
  function verLao(naya) { // → Promise: हमेशा कुछ लौटाता है; नेट न हो तो पिछली बार वाली मुहरें
    if (VJp && !naya) return VJp; var W = window.__kcVJ; if (!naya && W && Date.now() - W.t < 3e5) { VJ = W.j; return VJp = Promise.resolve(VJ); }
    return VJp = new Promise(function (ok) {
      function purani() { if (!VJ) { try { VJ = JSON.parse(store.get("vj", "null")); } catch (e) {} VJ = VJ || { j: {} }; } ok(VJ); }
      if (navigator.onLine === false) return purani(); setTimeout(purani, 3000);
      fetch("/version.json?t=" + Date.now(), { cache: "no-store" }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) {
        if (!j || !j.j) throw 0; VJ = j; window.__kcVJ = { j: j, t: Date.now() }; store.set("vj", JSON.stringify(j)); ok(j);
      }).catch(purani);
    });
  }
  function uv(u) { var j = (VJ && VJ.j) || {}; return u + "?v=" + (j[u] || j[u.replace(/[^\/]*$/, "")] || VER); }
  /* v159: पहली बार आए फ़ोन में (जब sw.js अभी नहीं जुड़ा) भारी चीज़ें GitHub वाली प्रति से, वहाँ आज वाली हो तभी; न मिले तो अपनी जगह से */
  function wahan() { return ghHai() && !(navigator.serviceWorker && navigator.serviceWorker.controller); }
  function chitrLao(im, u) { if (wahan() && u[0] === "/") { im.onerror = function () { im.onerror = null; im.src = u; }; im.src = PGH + u.split("?")[0]; } else im.src = u; }
  function getJ(u) { return verLao().then(function () { return wahan() ? fetch(PGH + u, { credentials: "omit" }).then(function (r) { if (!r.ok) throw 0; return r; }).catch(function () { return fetch(uv(u)); }) : fetch(uv(u)); }).then(function (r) { if (!r.ok) throw 0; return r.json(); }); }
  function bachat() { return !!(VJ && VJ.b); } // data/site.json "bachat": महीने का हिस्सा खत्म होने को हो तब
  /* v74: दूसरा घर = GitHub Pages पर इसी साइट की प्रति (.github/workflows/awaz.yml; महीने का 100 GB). भारी चीज़ें पहले वहाँ से, ताकि Firebase का 10 GB बचे.
     दिन में एक बार, और हमारे हर नए संस्करण पर, देखते हैं कि वहाँ पहुँच है और वह प्रति ठीक आज वाली है. नहीं तो सब कुछ अपनी जगह से, पहले जैसा */
  var PGH = "__GHAR__", GHP = null, GHS = "";
  function sanskaran(j) { return j && j.d ? [j.v, j.c, j.d, j.m].join("-") : ""; }
  function ghHai() { if (!PGH || store.get("gh", "") !== "1") return false; var j = VJ; if (!j) try { j = JSON.parse(store.get("vj", "null")); } catch (e) {} return store.get("ghv", "") === sanskaran(j); }
  try { navigator.serviceWorker.addEventListener("message", function (e) { if (live() && e.data && e.data.gh === 0) { store.set("gh", "0"); store.set("ght", String(Date.now())); } }); } catch (e) {}
  docOn("click", function (e) { // PDF (पूरी पुस्तक 5 MB) भी वहाँ से
    var a = e.target.closest && e.target.closest('a[href*=".pdf"]'), u = a && a.getAttribute("href"); if (!u || u[0] !== "/" || !ghHai()) return; a.href = PGH + u.split("?")[0]; a.target = "_blank"; a.rel = "noopener";
  }, true);
  function swKaho(m) { try { var S = navigator.serviceWorker; if (S && S.controller) S.controller.postMessage(m); } catch (e) {} }
  function ghOk() {
    if (!PGH || navigator.onLine === false) return Promise.resolve(0);
    return verLao().then(function (V0) {
      var me = sanskaran(V0), v = store.get("gh", ""), t = Date.now() - +store.get("ght", "0");
      if (v !== "" && store.get("ghv", "") === me && t < (v === "1" ? 864e5 : 108e5)) return +v;
      return GHP || (GHP = new Promise(function (ok) {
        var d = 0; function end(x, s, der) { if (d) return; d = 1; GHP = null; GHS = s; store.set("gh", String(x)); store.set("ghv", me); store.set("ght", String(Date.now() - (der || 0))); swKaho({ gh: x }); ok(x); }
        setTimeout(function () { end(0, "नहीं खुलती"); }, 6000);
        fetch(PGH + "/version.json?t=" + Math.floor(Date.now() / 6e5), { cache: "no-store", credentials: "omit" }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) {
          if (me && sanskaran(j) === me) end(1, "खुलती है और आज वाली ही है"); else end(0, "खुलती है, पर अभी पिछली वाली है", 96e5); // नया संस्करण वहाँ पहुँचने में कुछ मिनट: 20 मिनट बाद फिर देखेंगे
        }, function () { end(0, "नहीं खुलती"); });
      }));
    });
  }
  var DPp = null;
  function DP() { return D ? Promise.resolve(D) : DPp || (DPp = getJ("/data.json").then(function (d) { D = d; return d; }, function (e) { DPp = null; throw e; })); }
  var ICJ = "/*ICJS*/", IC0 = document.getElementById("i-home"); // सिर्फ़ यहीं काम आने वाले चिह्न (tools/ui.py ICONS_JS)
  if (IC0 && !document.getElementById("i-grip")) IC0.parentNode.insertAdjacentHTML("beforeend", ICJ);
  function ic(k, c) { return '<svg class="' + (c || "ic") + '" aria-hidden="true"><use href="#i-' + k + '"/></svg>'; }
  /* v43: फ़ोन का "वापस" बटन पहले खुली खिड़की (खोज, शेयर, खाता, पाठ-मोड) बंद करे, पेज न छोड़े.
     कितनी भी खिड़कियाँ हों, history में एक ही अतिरिक्त कदम (state.ov) */
  var OV = [];
  function ovSync() {
    clearTimeout(ovSync.t); ovSync.t = setTimeout(function () {
      if (!live()) return; var has = !!(history.state && history.state.ov);
      if (OV.length && !has) { var st1 = {}, o = history.state || {}; for (var k in o) st1[k] = o[k]; st1.ov = 1; history.pushState(st1, "", location.href); }
      else if (!OV.length && has) { ovSync.skip = 1; history.back(); }
    }, 0);
  }
  function ovOpen(close) { OV.push(close); ovSync(); }
  function ovShut(close) { var i = OV.indexOf(close); if (i >= 0) { OV.splice(i, 1); ovSync(); } }
  function ovNav(u) { // खिड़की के अंदर का लिंक: पहले खिड़की बंद, फिर जाओ — ताकि लौटने पर दो बार वापस न दबाना पड़े
    var has = !!(history.state && history.state.ov); ovSync.go = has ? u : null;
    OV.slice().forEach(function (c) { c(); }); if (!has) goTo(u);
  }
  function ovLinks(el) { el.addEventListener("click", function (e) { var a = e.target.closest && e.target.closest("a[href]"); if (!a || a.target || a.hasAttribute("download") || !/^\/(?!\/)/.test(a.getAttribute("href")) || /\.pdf/.test(a.getAttribute("href")) || e.ctrlKey || e.metaKey) return; e.preventDefault(); e.stopPropagation(); ovNav(a.getAttribute("href")); }); }
  winOn("popstate", function (e) {
    if (ovSync.skip) { ovSync.skip = 0; e.stopImmediatePropagation(); var g = ovSync.go; ovSync.go = null; if (g) goTo(g); return; }
    if (OV.length) { e.stopImmediatePropagation(); OV.pop()(); ovSync(); }
  }, true);
  // पुरखों की तस्वीर पूरी स्क्रीन पर: कोड /tasveer.js छूते ही उतरता है, पहले नहीं (v71); न उतरे तो तस्वीर सीधी खुलती है
  function badaJS(cb, no) { if (window.__kcBada) return cb(); var o = document.getElementById("bdjs"); if (!o) { o = document.createElement("script"); o.id = "bdjs"; o.src = uv("/tasveer.js"); document.head.appendChild(o); } o.addEventListener("load", cb, { once: true }); o.addEventListener("error", function () { o.remove(); no(); }, { once: true }); }
  docOn("pointerdown", function (e) { if (e.target.closest && e.target.closest("[data-bada]")) badaJS(function () {}, function () {}); }, { passive: true });
  docOn("click", function (e) { var a = e.target.closest && e.target.closest("[data-bada]"); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); badaJS(function () { window.__kcBada(a, { open: ovOpen, shut: ovShut }); }, function () { location.href = a.href; }); });
  function seen(el, f) { // f(true/false): स्क्रीन पर दिख रहा है या नहीं
    if (!window.IntersectionObserver) return f(true);
    new IntersectionObserver(function (L) { f(L[L.length - 1].isIntersecting && !document.hidden); }).observe(el);
  }
  var D = null, IDX = [], app = document.getElementById("app");
  var DN = { "करणी": "श्री करणी माँ", "आवड़": "श्री आवड़ माँ", "हिंगलाज": "श्री हिंगलाज माँ", "राजल": "श्री राजल माँ", "देवल": "श्री देवल माँ", "बायण": "श्री बायण माँ", "इंद्र बाईसा": "श्री इंद्र बाईसा", "माताजी": "श्री माताजी", "चंदू": "श्री चंदू माँ", "सैणी": "श्री सैणी माँ", "चाळकनेची": "श्री चाळकनेची माँ", "सुवा": "श्री सुवा माँ", "बिरवड़": "श्री बिरवड़ माँ", "समंद माँ": "श्री समंद माँ", "दुर्गा माँ": "श्री दुर्गा माँ", "भैरवनाथ": "श्री भैरवनाथ" };
  function tagsOf() { return Object.keys(DN).filter(function (t) { return D.some(function (c) { return c.tags.indexOf(t) >= 0; }); }); }
  function dn(t) { return DN[t] || t; }
  var st = { tag: "", q: "" };
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };

  /* ---------- ❤️ मेरी पसंद (फ़ोन में ही सेव) ---------- */
  function favs() { try { return JSON.parse(store.get("fav", "[]")) || []; } catch (e) { return []; } }
  function favSudhar() { // v73: पहले जो रचनाएँ charans.org के पते से पसंद की थीं, वे अब हमारे अपने पेज पर खुलें
    var F = favs(), O = F.filter(function (f) { return /^https?:\/\/(www\.)?charans\.org\//.test(f.u); }); if (!O.length) return;
    getJ("/kosh-pata.json").then(function (M) { // {पुराना पता: हमारा पेज}
      var seen = {};
      F = favs().map(function (f) { var m = f.u.match(/^https?:\/\/(?:www\.)?charans\.org(\/[^#?]*)/), u = m && M[decodeURI(m[1])] || m && M[m[1]]; if (u) f.u = u; return f; }).filter(function (f) { if (seen[f.u]) return false; seen[f.u] = 1; return true; });
      store.set("fav", JSON.stringify(F)); var p = document.getElementById("pasand"); if (p && p.__draw) p.__draw();
    }).catch(function () {});
  }
  /* v34: ❤️ पसंद के वीडियो (प्लेलिस्ट) — फ़ोन में "vfav" */
  function vfavs() { try { return JSON.parse(store.get("vfav", "[]")) || []; } catch (e) { return []; } }
  function vsave(l) { store.set("vfav", JSON.stringify(l.slice(0, 300))); accSync(); }
  function isVfav(v) { return vfavs().some(function (f) { return f.v === v; }); }
  function vitOf(b) { return { v: b.getAttribute("data-v"), k: b.getAttribute("data-k") || "", a: b.getAttribute("data-a") || "", n: b.getAttribute("data-n") || "", t: b.getAttribute("data-t") || "", s: b.getAttribute("data-s") || "" }; }
  function toggleVfav(it) {
    var l = vfavs(), i = -1;
    l.forEach(function (f, j) { if (f.v === it.v) i = j; });
    var old = i >= 0 ? l.splice(i, 1)[0] : (l.unshift(it), null);
    vsave(l); paintVfav();
    if (old) toast("पसंद के वीडियो से हटाया", "वापस लाएँ", function () { var w = vfavs(); if (!isVfav(old.v)) { w.splice(i, 0, old); vsave(w); paintVfav(); redrawP(); } }); else { toast("❤️ पसंद के वीडियो में जुड़ गया — मेरी पसंद में चलाएँ"); accNudge("fav"); }
    return i < 0;
  }
  function paintVfav() { // v43: कुछ बदला हो तभी DOM छुओ (पहले यह काम हर 0.12 सेकंड बेवजह दोहराता था)
    var l = vfavs(), set = {}; l.forEach(function (f) { set[f.v] = 1; });
    [].forEach.call(document.querySelectorAll("button.bj:not(.kplay):not(.lp):not(.cth):not(.bjs)"), function (b) { // .bjs = ग्रंथ के पेज का छोटा "सुनें" बटन: उस पर ♡ अक्षर ढकता था
      var h = b.querySelector(".vfh");
      if (!h) { h = document.createElement("span"); h.className = "vfh"; h.setAttribute("role", "button"); h.setAttribute("aria-label", "पसंद के वीडियो में जोड़ें"); h.innerHTML = ic("heart"); b.appendChild(h); }
      var on = !!set[b.getAttribute("data-v")]; if (h.classList.contains("on") !== on) h.classList.toggle("on", on);
    });
    var mf = document.getElementById("minif"), m = document.getElementById("mini");
    if (mf && m && m._it) mf.classList.toggle("on", !!set[m._it.v]);
  }
  window.addEventListener("click", function (e) { // कार्ड का ♡ — वीडियो चलाए बिना सिर्फ़ जोड़े (window-capture: बाकी सब से पहले)
    if (!live()) return;
    var h = e.target.closest && e.target.closest(".vfh"); if (!h) return;
    e.preventDefault(); e.stopImmediatePropagation();
    toggleVfav(vitOf(h.closest("button.bj")));
  }, true);
  var vfObs = new MutationObserver(function (L) { // सिर्फ़ नया वीडियो-कार्ड जुड़ने पर
    if (!live()) { vfObs.disconnect(); return; }
    var need = L.some(function (m) { return [].some.call(m.addedNodes, function (n) { return n.nodeType === 1 && (n.matches("button.bj") || n.querySelector("button.bj")); }); });
    if (need) { clearTimeout(vfObs.t); vfObs.t = setTimeout(paintVfav, 60); }
  });
  vfObs.observe(document.body, { childList: true, subtree: true });
  setTimeout(paintVfav, 0);
  /* v43: तस्वीर न आए तो टूटा चिह्न नहीं, अपना छोटा चित्र; YouTube से हटा हुआ वीडियो (120px की धूसर तस्वीर) सूची में न दिखे */
  var NOIMG = "data:image/svg+xml," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="320" height="180" viewBox="0 0 320 180"><rect width="320" height="180" fill="#5a1d14"/><g fill="none" stroke="#E9BE72" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" transform="translate(124 54) scale(3)"><path d="M12 3c2 2.400 2.600 3.700 2.600 5a2.600 2.600 0 0 1-5.200 0c0-1.300.6-2.600 2.600-5zM3 13h18c-.8 4-4.300 6-9 6s-8.200-2-9-6z" stroke-width="1"/></g></svg>');
  function imgFix(im) {
    if (im._fx || !im.src || im.src.slice(0, 5) === "data:") return; var yt = im.src.indexOf("i.ytimg.com") > 0;
    if (im.complete && !im.naturalWidth) { if (!yt) { if (!/\.svg/.test(im.src)) im.style.visibility = "hidden"; return; } im._fx = 1; im.src = NOIMG; return; }
    if (yt && im.naturalWidth === 120) { im._fx = 1; var c = im.closest("li.pv,.kc,button.yt"); if (c) c.classList.add("gone"); im.src = NOIMG; }
  }
  ["load", "error"].forEach(function (t) { docOn(t, function (e) { if (e.target && e.target.tagName === "IMG") imgFix(e.target); }, true); });
  [].forEach.call(document.images, function (im) { if (im.complete) imgFix(im); });
  function redrawP() { var p = document.getElementById("pasand"); if (p && p.__draw) p.__draw(); }
  function isFav(u) { return favs().some(function (f) { return f.u === u; }); }
  function toggleFav(it) {
    var l = favs(), i = -1;
    l.forEach(function (f, j) { if (f.u === it.u) i = j; });
    var old = i >= 0 ? l.splice(i, 1)[0] : (l.unshift(it), null);
    store.set("fav", JSON.stringify(l.slice(0, 500))); accSync(); accNudge("fav");
    if (old) toast("पसंद से हटाया", "वापस लाएँ", function () { var w = favs(); if (!isFav(old.u)) { w.splice(i, 0, old); store.set("fav", JSON.stringify(w)); accSync(); paintFav(); redrawP(); } });
    else toast("❤️ मेरी पसंद में जुड़ गया");
    return i < 0;
  }
  function favOf(b) { // v70: कोश की पंक्ति में नाम-पता बटन पर दोहराया नहीं जाता, पास वाले लिंक से लेते हैं
    var u = b.getAttribute("data-u") || b.getAttribute("data-fu"), a; if (u) return { u: u, t: b.getAttribute("data-t"), s: b.getAttribute("data-s") || "" };
    a = b.parentNode.querySelector("a"); function x(c) { var y = a.querySelector(c); return y ? y.textContent.trim() : ""; }
    return { u: a.getAttribute("href"), t: x(".t"), s: x(".tags") };
  }
  function dil(root) { // कोश की पंक्तियों पर ♡ — जो खाना खुला है उसी में
    [].forEach.call((root || document).querySelectorAll("li.kr"), function (li) { if (li._d || li.querySelector(".fv") || li.closest("details:not([open])")) return; li._d = 1; li.insertAdjacentHTML("beforeend", '<button class="fv" type="button" aria-label="पसंद">♡</button>'); });
  }
  function paintFav(root) {
    var fs_ = document.getElementById("fvs"); if (fs_) fs_.setAttribute("data-fu", location.pathname);
    var set = {}; favs().forEach(function (f) { set[f.u] = 1; });
    [].forEach.call((root || document).querySelectorAll("[data-fu],button.fv"), function (b) { var on = !!set[favOf(b).u]; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on ? "true" : "false"); });
  }
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest("button.fv,[data-fu]");
    if (!b) return;
    e.preventDefault(); e.stopPropagation();
    if (b.id === "fvs") { b.setAttribute("data-fu", location.pathname); b.setAttribute("data-t", document.title.split(" | ")[0]); b.setAttribute("data-s", "साहित्य"); }
    toggleFav(favOf(b));
    paintFav();
  }, true);

  /* ---------- settings ---------- */
  var fs = +store.get("fs", 21);
  function hdr(a, t) {
    return '<header class="top">' + JAI + '<a class="back" ' + a + '>‹</a><a class="hb1 hacc" href="/khata/" aria-label="मेरा खाता"><i>' + ic("user") + '</i><small>खाता</small></a><div class="tt"><h1>' + esc(t) + '</h1></div>' + // v99: build.py HACC/HZ जैसा ही
      '<div class="hz"><button class="hb1 usb" type="button" aria-label="सब में खोजें"><i>' + ic("search") + '</i><small>खोजें</small></button><button class="hb1 happ" type="button" data-app aria-label="ऐप के रूप में सेव करें"><i>' + ic("save") + '</i><small>ऐप सेव</small></button><button class="hb1 aab" type="button" aria-label="अक्षर छोटे-बड़े और रंग"><i>अ<sup>±</sup></i><small>अक्षर</small></button></div></header>';
  }
  /* v40: "Aa" — अक्षर और रंग एक जगह */
  docOn("click", function (e) {
    if (!e.target.closest) return;
    var p = document.getElementById("aap"), m = e.target.closest("[data-md]");
    if (m) { store.set("dark", m.getAttribute("data-md")); applyPrefs(); return; }
    if (e.target.closest(".aab")) {
      if (p) { p._c(); return; }
      p = document.createElement("div"); p.id = "aap"; p.className = "aap noprint"; p.setAttribute("role", "dialog"); p.setAttribute("aria-label", "अक्षर और रंग");
      p.innerHTML = '<div class="aaf"><button type="button" class="fsm" aria-label="अक्षर छोटे करें"><i>−</i><small>छोटे</small></button><span><b>अ</b><i class="aas"><i id="aan"></i></i></span><button type="button" class="fsp" aria-label="अक्षर बड़े करें"><i>+</i><small>बड़े</small></button></div><div class="aar aam mod4"><button type="button" data-md="0">' + ic("sun") + ' दिन</button><button type="button" data-md="1">' + ic("moon") + ' रात</button><button type="button" data-md="2">' + ic("half") + ' काला-सफ़ेद</button><button type="button" data-md="3">' + ic("book") + ' किंडल</button></div><div class="aar aal"><a href="/khata/">' + ic("user") + ' मेरा खाता</a><a href="/pasand/">' + ic("heart") + ' मेरी पसंद</a></div>';
      document.body.appendChild(p); applyPrefs(); p._c = function () { p.remove(); ovShut(p._c); }; ovOpen(p._c); return;
    }
    if (p && !p.contains(e.target)) p._c();
  });
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest(".fsm,.fsp"); if (!b) return;
    fs = b.classList.contains("fsp") ? Math.min(34, fs + 2) : Math.max(15, fs - 2); store.set("fs", fs); applyPrefs();
  });
  /* v69: ગુજરાતી लिपि — सिर्फ़ दिखावट; मूल पाठ (data.json और पेज) वही रहता है. देवनागरी के हर अक्षर का गुजराती जोड़ीदार */
  var GUX = { "ऎ": "એ", "ऒ": "ઓ", "ॆ": "ે", "ॊ": "ો", "ऴ": "ળ", "ऱ": "ર", "ऩ": "ન", "ॲ": "ઍ", "ॅ": "ૅ", "ॐ": "ૐ", "ँ": "ં", "ड़": "ડ", "ढ़": "ઢ", "फ़": "ફ", "ज़": "જ", "क़": "ક", "ख़": "ખ", "ग़": "ગ", "़": "" };
  function guj(s) { return s.normalize("NFC").replace(/[\u0901-\u0963\u0966-\u096f\u0972]/g, function (c) { return GUX[c] !== undefined ? GUX[c] : String.fromCharCode(c.charCodeAt(0) + 0x180); }).replace(/([\u0a80-\u0aff])(?=[।॥])/g, "$1\u2009"); } // खड़ी पाई आ की मात्रा जैसी न लगे
  function lipi() { return store.get("lipi", "") === "gu" ? "gu" : ""; }
  if (/[?&]lipi=gu\b/.test(location.search)) { if (!store.get("lipichuni", "") && !store.get("lipi", "")) store.set("lipi", "gu"); history.replaceState(history.state, "", location.pathname + location.search.replace(/[?&]lipi=gu\b/, "").replace(/^&/, "?") + location.hash); } // v181: गुजराती से भेजा लिंक गुजराती में खुले; अपनी चुनी लिपि न बदले
  /* v179: एक ही बटन (ऊपर की पट्टी), बिना पेज दोबारा खोले: हर अक्षर का मूल रूप साथ रखते हैं, इसलिए वापसी में एक अक्षर भी नहीं बदलता; गाना और जगह वहीं रहे */
  var guO = null, DVR = /[\u0901-\u0963\u0966-\u0972]/;
  function gujEk(n) { var h = n.data; n.data = guj(h); n._hi = h; n._gu = n.data; }
  function gujBadlo(r) { var w = document.createTreeWalker(r, 4), n; while ((n = w.nextNode())) { if (!/^(SCRIPT|STYLE|TEXTAREA)$/.test(n.parentNode.tagName) && !n.parentNode.closest(".hindi") && DVR.test(n.data)) gujEk(n); } }
  function gujWapas() { var w = document.createTreeWalker(document.body, 4), n; while ((n = w.nextNode())) if (n._hi && n.data === n._gu) { n.data = n._hi; n._hi = n._gu = null; } }
  function lipiLagao() {
    var g = lipi(), H = document.documentElement; H.classList.toggle("guj", !!g);
    [].forEach.call(document.querySelectorAll(".lpb"), function (b) { b.setAttribute("aria-pressed", g ? "true" : "false"); b.lastChild.textContent = g ? "देवनागरी" : "ગુજરાતી"; b.setAttribute("aria-label", g ? "वापस देवनागरी में देखें" : "पूरी साइट गुजराती लिपि में देखें"); });
    [].forEach.call(document.querySelectorAll("[data-lp]"), function (x) { x.setAttribute("data-lp", g ? "g" : "d"); });
    if (guO) { guO.disconnect(); guO = null; }
    [].forEach.call(document.querySelectorAll("input[placeholder]"), function (i) { if (g) { if (DVR.test(i.placeholder)) { i._hi = i.placeholder; i.placeholder = guj(i._hi); } } else if (i._hi) { i.placeholder = i._hi; i._hi = null; } });
    if (!g) return gujWapas();
    gujBadlo(document.body);
    guO = new MutationObserver(function (L) { if (!live()) { if (guO) guO.disconnect(); return; } L.forEach(function (m) { if (m.type === "characterData") { var t = m.target; if (DVR.test(t.data) && t.data !== t._gu && t.parentNode && !t.parentNode.closest(".hindi,script,style")) gujEk(t); } else [].forEach.call(m.addedNodes, function (n) { if (n.nodeType === 3 ? !n.parentNode || n.parentNode.closest(".hindi,script,style") : n.nodeType !== 1) return; if (n.nodeType === 3) { if (DVR.test(n.data)) gujEk(n); } else gujBadlo(n); }); }); });
    guO.observe(document.body, { childList: true, subtree: true, characterData: true });
  }
  function lipiChuno(v) { // v: "gu" या ""; खाता हो तो उसमें भी (नियम न लगे हों तो फ़ोन की याद से काम चलता है)
    store.set("lipi", v); store.set("lipichuni", "1"); var a = document.elementFromPoint(innerWidth / 2, innerHeight / 2), y = a && a.getBoundingClientRect().top; lipiLagao(); if (a && a.isConnected && !a.closest(".top,.tabbar,.shs")) scrollBy(0, a.getBoundingClientRect().top - y);
    var u = me(); if (u && window.KC_FB) fbReady(function (F) { F.save(u.phone, { lipi: v ? "g" : "d" }).catch(function () {}); });
  }
  docOn("click", function (e) { var b = e.target.closest && e.target.closest(".lpb,[data-lpc]"); if (!b) return; lipiChuno(b.hasAttribute("data-lpc") ? b.getAttribute("data-lpc") : lipi() ? "" : "gu"); [].forEach.call(document.querySelectorAll("[data-lpc]"), function (x) { x.setAttribute("aria-checked", x.getAttribute("data-lpc") === lipi() ? "true" : "false"); }); });
  function lipiPuchho() { return '<div class="lpq hindi" role="radiogroup" aria-label="लिपि"><b>हमेशा किस लिपि में देखें?</b><button type="button" role="radio" data-lpc="" aria-checked="' + (lipi() ? "false" : "true") + '">देवनागरी</button><button type="button" role="radio" data-lpc="gu" aria-checked="' + (lipi() ? "true" : "false") + '">ગુજરાતી</button></div>'; }
  lipiLagao(); // हर पेज पर, चाहे मुख्य हो या पाठ
  function applyPrefs() {
    document.documentElement.style.setProperty("--fs", fs + "px");
    var md = store.get("dark", "0"), an = document.getElementById("aan"), w = document.querySelector(".wrap"), z = document.querySelector(".lyr,.gr,.s-title,#flow") ? 1 : Math.min(1.2, Math.max(.9, 1 + (fs - 21) * .02)); if (an) an.style.width = Math.round((fs - 15) / 19 * 100) + "%";
    if (w) { w.style.zoom = z === 1 ? "" : z; w.style.setProperty("--hd", z === 1 ? "" : "calc(var(--hd0) / " + z + ")"); } // v99: जिस पेज पर लंबा पाठ नहीं, वहाँ पूरी सूची छोटी-बड़ी हो
    var bz = Math.min(1.24, Math.max(.9, 1 + (fs - 21) * .02)); document.documentElement.style.setProperty("--bz", z === 1 ? bz : 1);
    [].forEach.call(document.querySelectorAll("[data-md]"), function (b) { b.classList.toggle("on", b.getAttribute("data-md") === md); });
    document.documentElement.classList.toggle("dark", md === "1" || md === "3");
    document.documentElement.classList.toggle("kin", md === "3");
    document.documentElement.classList.toggle("bw", md === "2");
  }
  applyPrefs();
  function naamDikhe() { // v145: पट्टी में सिर्फ़ बटन और जयकारा; पेज का नाम सरकते ही जाए; किताब हो तो नाम तभी तैरे जब ऊपर वाली किताब निकल जाए
    var R0 = document.documentElement, mk0 = document.querySelector(".mukh .mk"), y = window.scrollY > 14;
    R0.classList.toggle("sarka", y); var on = !!mk0 && y && mk0.getBoundingClientRect().bottom < 50, h = on && !R0.classList.contains("naam") && document.querySelector(".top h1"); R0.classList.toggle("naam", on);
    if (h) for (var f = 17; f >= 12; f -= .5) { h.style.setProperty("--nf", f + "px"); if (h.scrollHeight <= h.clientHeight + 1) break; } // v191: लंबा नाम दो पंक्ति में पूरा आए, कटे नहीं
  }
  winOn("scroll", naamDikhe, { passive: true }); naamDikhe();

  /*SANJHA>*/ /* ---------- खोज की चाबी (v43): हिंदी, गुजराती और English अक्षर — तीनों एक ही रूप में ----------
     "नारायणदान" = "narayan dan" = "nryndn"; स्वर "अ/आ" छोड़े, इ-उ-ए-ओ रखे; ड़ को d और r दोनों मानो */
  var RK = { "क": "k", "ख": "k", "ग": "g", "घ": "g", "ङ": "n", "च": "c", "छ": "c", "ज": "j", "झ": "j", "ञ": "n", "ट": "t", "ठ": "t", "ड": "d", "ढ": "d", "ण": "n", "त": "t", "थ": "t", "द": "d", "ध": "d", "न": "n", "प": "p", "फ": "p", "ब": "b", "भ": "b", "म": "m", "य": "y", "र": "r", "ल": "l", "ळ": "l", "व": "v", "श": "s", "ष": "s", "स": "s", "ह": "h",
    "इ": "i", "ई": "i", "उ": "u", "ऊ": "u", "ए": "e", "ऐ": "i", "ओ": "o", "औ": "u", "ऋ": "ri", "ऑ": "o", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "े": "e", "ै": "i", "ो": "o", "ौ": "u", "ृ": "ri", "ॉ": "o", "ं": "n" };
  function rk2(o) { return o.replace(/([a-z])\1+/g, "$1").replace(/n(?=[pb])/g, "m").replace(/y$/, "i"); }
  function rkD(w, v) {
    var o = "", o2 = "", i, c, k;
    for (i = 0; i < w.length; i++) {
      c = w[i]; k = RK[c] !== undefined ? RK[c] : /[0-9]/.test(c) ? c : ""; o += k;
      o2 += (c === "ड" || c === "ढ") && w[i + 1] === "़" ? "r" : k;
    }
    o = rk2(o); o2 = rk2(o2); return v === 1 ? o2 : v === 0 || o2 === o ? o : o + " " + o2;
  }
  function rkL(w) {
    return rk2(w.replace(/ch+/g, "\u0001").replace(/c/g, "k").replace(/\u0001/g, "c").replace(/sh/g, "s").replace(/ph/g, "p").replace(/([kgjtdb])h/g, "$1")
      .replace(/w/g, "v").replace(/f/g, "p").replace(/z/g, "j").replace(/q/g, "k").replace(/x/g, "ks").replace(/ee|ii/g, "i").replace(/oo|uu|ou|au/g, "u").replace(/ai/g, "i").replace(/ei/g, "e").replace(/a/g, ""));
  }
  function rk(s, v) { // v: ड़ को 0 = d, 1 = r, नहीं दिया तो दोनों (सूची के लिए)
    return String(s).toLowerCase().normalize("NFD")
      .replace(/[\u0a80-\u0aff]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) - 0x180); }) // गुजराती लिपि → देवनागरी
      .replace(/[\u0966-\u096f]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) - 0x936); }) // ६ → 6
      .replace(/ज\u094dञ/g, "गय").replace(/\u0902(?![\u0900-\u097f])/g, "")
      .replace(/([a-z])(?=[\u0900-\u0963\u0970-\u097f])|([\u0900-\u0963\u0970-\u097f])(?=[a-z])/g, "$& ") // "liveआरती" = दो शब्द
      .replace(/[^\u0900-\u0963\u0970-\u097fa-z0-9]+/g, " ").trim().split(" ").map(function (w) { return /[a-z]/.test(w) ? rkL(w) : rkD(w, v); }).filter(Boolean).join(" ");
  }
  function raw(t) { return String(t).toLowerCase().normalize("NFD").replace(/[\u093c\u0901-\u0903\u200c\u200d]/g, "").replace(/\s+/g, ""); } // "रतन दान" = "रतनदान"
  function mk(t) { return { w: " " + rk(t) + " ", j: rk(t, 0).replace(/ /g, ""), r: raw(t) }; }
  var STOP = null;
  function qk(q) { // सवाल: "करणी माता की चिरजा" → सिर्फ़ "करणी"
    if (!STOP) { STOP = {}; "चिरजा चिरजाएँ भजन गीत song songs bhajan chirja video वीडियो lyrics बोल की के का को री रो रा माँ maa माता mata जी श्री".split(" ").forEach(function (w) { STOP[rk(w)] = 1; }); }
    function one(v) { var a = rk(q, v).split(" ").filter(Boolean), b = a.filter(function (t) { return !STOP[t]; }); b = b.length ? b : a; return { t: b, j: b.join("") }; }
    var k = one(0), k1 = one(1); if (k1.j !== k.j) k.alt = k1; k.r = raw(q); return k;
  }
  function sco(e, q) { // 0 = नहीं मिला; ज़्यादा = बेहतर (पूरा शब्द > शब्द की शुरुआत > बीच में)
    var s = 0, m = 0, w = e.w, n = q.t.length, i, t, v;
    for (i = 0; i < n; i++) {
      t = q.t[i];
      if (w.indexOf(" " + t + " ") >= 0) { s += 10; m++; }
      else if (t.length > 1 && w.indexOf(" " + t) >= 0) { s += 7; m++; }
      else if (t.length > 3 && t.slice(-1) === "n" && w.indexOf(" " + t.slice(0, -1) + " ") >= 0) { s += 7; m++; }
      else if (t.length > 3 && w.indexOf(t) >= 0) { s += 3; m++; }
    }
    v = m === n ? s / n : n > 2 && m / n > 0.65 ? s / n * 0.55 : 0;
    if (v && n > 1 && w.indexOf(" " + q.t.join(" ") + " ") >= 0) v += 6;
    if (v && w.indexOf(" " + q.t[0]) === 0) v += 2;
    if (q.j.length > 3) { i = e.j.indexOf(q.j); if (i === 0) v = Math.max(v, 11); else if (i > 0 && q.j.length > 4) v = Math.max(v, q.j.length > 5 ? 9 : 4); }
    if (v && q.r && e.r && q.r.length > 1 && e.r.indexOf(q.r) >= 0) v = (q.r.length > 3 ? Math.max(v, 10) : v) + 5; // जैसा लिखा, ठीक वैसा ही मिला
    if (v && e.up) v += e.up;
    if (q.alt) v = Math.max(v, sco(e, q.alt));
    return v;
  }
  function cons(x) { return x.replace(/[iueoh]/g, "").replace(/v/g, "b").replace(/([a-z])\1+/g, "$1"); }
  function noV(e) { return e.c || (e.c = { w: e.w.split(" ").map(cons).join(" "), j: cons(e.j) }); }
  function find(L, q, min, sure) { // sure: ऊपर पक्का नाम मिल चुका, तो यहाँ ढीला मिलान नहीं // [{e, s}] सबसे अच्छा पहले; न मिले तो मात्रा छोड़कर, फिर एक-दो शब्द भी मिलें तो
    var r = [], i, v, top = 0;
    function run(f) { for (i = 0; i < L.length; i++) { v = f(L[i]); if (v) { r.push({ e: L[i], s: v }); if (v > top) top = v; } } }
    run(function (e) { v = sco(e, q); return v >= (min || 3) ? v : 0; });
    if (!sure && top < 6 && q.j.length > 3) {
      var q2 = { t: q.t.map(cons).filter(function (t) { return t.length > 1; }) }; q2.j = q2.t.join("");
      if (q2.t.length && q2.j.length > 2) run(function (e) { v = sco(noV(e), q2); return v >= 7 ? v * 0.6 : 0; });
    }
    if (!sure && !r.length && !min && q.t.length > 1) run(function (e) { return q.t.reduce(function (a, t) { return a + (t.length > 2 && e.w.indexOf(" " + t + " ") >= 0 ? 2 : 0); }, 0); });
    if (top >= 10) r = r.filter(function (x) { return x.s >= top * 0.5; });
    return r.sort(function (a, b) { return b.s - a.s || a.e.o - b.e.o; });
  }
  /* पहले अक्षर वाली खोज ("ज म ब" या "जमब") — पुरानी सुविधा, वैसी ही */
  var VMAP = { "आ": "अ", "ई": "इ", "ऊ": "उ", "ऐ": "ए", "औ": "ओ", "ऋ": "र", "ण": "न", "ळ": "ल", "ष": "स", "श": "स", "व": "ब" };
  function skel(s) {
    s = s.normalize("NFD").replace(/[\u0900-\u0903\u093A-\u094F\u0951-\u0957\u0962\u0963\u200c\u200d]/g, "");
    s = s.replace(/[आईऊऐऔऋणळषशव]/g, function (c) { return VMAP[c]; });
    return s.replace(/[^\u0900-\u097F ]+/g, " ").replace(/[०-९।॥]/g, " ").replace(/\s+/g, " ").trim();
  }
  function buildIndex() {
    IDX = []; var o = 0;
    D.forEach(function (c) {
      var ti = rk(c.t);
      c.s.forEach(function (s, si) {
        s.l.forEach(function (l, li) { var e = mk(l); e.n = c; e.si = si; e.li = li; e.t = l; e.o = o++; e.top = s.k === "टेर" || rk(l).indexOf(ti.slice(0, 12)) === 0; e.ini = skel(l).split(" ").map(function (w) { return w[0] || ""; }).join(""); IDX.push(e); });
      });
    });
  }
  function search(q, sure) { // → [{c, si, li, t}] हर चिरजा एक बार, सबसे अच्छी पंक्ति के साथ
    q = q.trim(); if (!q || !D) return []; if (!IDX.length) buildIndex();
    var k = qk(q), best = {}, sq = skel(q), tk = sq.split(" ").filter(Boolean), plain = !/[a-z0-9]/i.test(q) && q.normalize("NFD") === q.normalize("NFD").replace(/[\u093A-\u094F]/g, "");
    var iq = plain && (tk.every(function (t) { return t.length === 1; }) || (tk.length === 1 && sq.length <= 8)) ? tk.join("") : "";
    function put(e, v) { if (e.top) v += 3; var b = best[e.n.n]; if (!b || b.s < v) best[e.n.n] = { e: e, s: v }; }
    if (k.j.length > 1) find(IDX, k, 0, sure).forEach(function (r) { put(r.e, r.s); });
    if (iq) IDX.forEach(function (e) { var i = e.ini.indexOf(iq); if (iq.length === 1 ? e.top && i === 0 : i === 0) put(e, 12); else if (iq.length > 2 && i > 0) put(e, 8); });
    var L = Object.keys(best).map(function (n) { return best[n]; }).sort(function (a, b) { return b.s - a.s || a.e.n.n - b.e.n.n; });
    if (L.length && L[0].s > 9) L = L.filter(function (r) { return r.s > 3.5; });
    return L.filter(function (r) { return !st.tag || inTag(r.e.n); }).slice(0, 60).map(function (r) { return { c: r.e.n, si: r.e.si, li: r.e.li, t: r.e.t, s: r.s }; });
  }

  /*<SANJHA*/
  /* ---------- 🔍 सर्व-खोज: नंबर → माँ/ग्रंथ/कलाकार → चिरजाएँ → वीडियो → साहित्य → ज्ञान-कोश ---------- */
  var RING = [["श्री करणी माँ", "करणी"], ["श्री आवड़ माँ", "आवड़"], ["श्री हिंगलाज माँ", "हिंगलाज"], ["श्री राजल माँ", "राजल"], ["श्री देवल माँ", "देवल"],
    ["श्री बायण माँ", "बायण"], ["श्री इन्द्रबाईसा", "इन्द्र बाईसा"], ["श्री सोनल माँ", "सोनल"], ["श्री मोगल माँ", "मोगल"], ["श्री खोडियार माँ", "खोडियार"],
    ["श्री तेमड़ेराय", "तेमड़ेराय"], ["श्री डूंगरराय", "डूंगरराय"], ["श्री चाळराय", "चाळराय"], ["देशनोक धाम", "देशनोक"], ["महात्मा ईसरदास जी", "ईसरदास"],
    ["हरिरस", "हरिरस"], ["देवियांण", "देवियांण"], ["रातीजगा चिरजा", "रातीजगा"], ["मेहाई महिमा", "मेहाई"], ["बीसहथी माँ", "बीसहथी"]];
  var TYPE_MSG = ["माँ की आराधना खोजें…", "चिरजा का कोई भी शब्द लिखें…", "साहित्य और छंद खोजें…", "कवि या ग्रंथ का नाम…", "जैसे: करणी, देशनोक, हरिरस…"];
  function runRing(el, dir) { // अपने-आप घूमे, छूने पर रुके, हाथ से भी सरके; dir = -1 → उल्टी दिशा; न दिखे तो सोए
    if (!el || el._r) return; el._r = 1; dir = dir || 1;
    try { if (matchMedia("(prefers-reduced-motion: reduce)").matches) return; } catch (e) {}
    if (dir < 0) setTimeout(function () { el.scrollLeft = el.scrollWidth / 2; }, 0);
    var hold = 0, last = 0, on = false, raf = 0;
    function stop() { hold = Date.now() + 2500; }
    el.addEventListener("touchstart", stop, { passive: true }); el.addEventListener("mousedown", stop); el.addEventListener("wheel", stop, { passive: true }); el.addEventListener("focusin", stop);
    function step(t) {
      raf = 0; if (!on || !document.body.contains(el)) return;
      var dt = last ? Math.min(50, t - last) : 16; last = t;
      if (Date.now() > hold) { var half = el.scrollWidth / 2; el.scrollLeft += dir * dt * 0.07; if (el.scrollLeft >= half) el.scrollLeft -= half; else if (el.scrollLeft <= 1) el.scrollLeft += half; }
      raf = requestAnimationFrame(step);
    }
    seen(el, function (v) { on = v; last = 0; if (v && !raf) raf = requestAnimationFrame(step); });
    docOn("visibilitychange", function () { if (document.visibilityState === "visible" && on && !raf) { last = 0; raf = requestAnimationFrame(step); } });
  }
  function typeAnim(set, el, empty) { // अपने-आप टाइप होता संदेश — दिखे तभी
    var m = 0, i = 0, dir = 1, on = true, t = null, round = 0, fin = 0;
    function tick() {
      t = null; if (!on || fin || !document.body.contains(el)) return;
      if (empty && !empty()) { t = setTimeout(tick, 600); return; }
      var w = TYPE_MSG[m]; i += dir; set(w.slice(0, Math.max(1, i)));
      if (i >= w.length) { dir = -1; t = setTimeout(tick, 1800); return; }
      if (i <= 0) { dir = 1; m = (m + 1) % TYPE_MSG.length; if (!m && ++round > 1) { fin = 1; set(TYPE_MSG[0]); el.classList.add("fin"); return; } } // दो चक्कर के बाद शांत — फ़ोन की बैटरी बचे
      t = setTimeout(tick, dir > 0 ? 80 : 30);
    }
    seen(el, function (v) { on = v; if (v && !t) tick(); });
  }
  /*SANJHA>*/
  function khPata(s) { var p = 0; return s.split(".").map(function (x) { return p += parseInt(x, 36); }); }
  /* v74: लंबी सूचियों की खोज टुकड़ों में (tools/khoj.py pothi). /vid/ = हर वीडियो का नाम, /chh/ = पुराने कवियों का हर छंद.
     पहले लिखे शब्दों के टुकड़े (किस शब्द में कौन-सी पंक्ति), फिर ऊपर की पंक्तियों की पोथियाँ (40-40 की). पूरी सूची (1 MB) कभी नहीं उतरती */
  function Pothi(base) {
    var S = {}, T = {}, R = {}, me = {};
    function lao(u) { return verLao().then(function () { return fetch(uv(base + u + ".json")); }).then(function (r) { if (r.status === 404) return null; if (!r.ok) throw 0; return r.json(); }); }
    function shabd(q) { return q.t.join(" ").split(" ").filter(function (t) { return t.length > 1; }); }
    function mil(q, sure) { // → {पंक्ति: अंक}
      var L = shabd(q), H = {}, n = 0, full = {}, i, M = {}, mx = 0;
      L.forEach(function (t) {
        var s = S[t.slice(0, 2)] || {}, m = {}, a, hit = 0;
        function jodo(a, v) { hit = 1; khPata(s[a]).forEach(function (i) { if (!(m[i] >= v)) m[i] = v; }); }
        if (s[t] !== undefined) jodo(t, 3);
        if (t.length > 2) for (a in s) if (a !== t && a.indexOf(t) === 0) jodo(a, 2);
        if (!hit && t.length > 3 && !sure) for (a in s) if (cons(a) === cons(t)) jodo(a, 1); // मात्रा का फ़र्क
        if (!hit && t.length < 3) return; n++; // बहुत आम छोटा शब्द सूची में नहीं
        for (i in m) { H[i] = (H[i] || 0) + 1; M[i] = (M[i] || 0) + m[i]; if (t.length > 2 && m[i] === 3) full[i] = 1; }
      });
      for (i in H) if (H[i] > mx) mx = H[i];
      var kam = mx === n ? n : n > 2 && mx / n > 0.65 ? mx : 0, O = {}; if (!n) return O;
      if (kam) { for (i in H) if (H[i] >= kam) O[i] = M[i]; } else if (!sure) for (i in full) O[i] = M[i]; // सब शब्द साथ न मिलें तो एक-दो वाले भी
      return O;
    }
    me.khojo = function (k, sure) { // → Promise {n: कुल, L: [पंक्ति-नंबर]}
      var ky = k.j + "|" + (k.alt ? k.alt.j : "") + (sure ? "!" : ""); if (R[ky]) return R[ky]; var W = [k].concat(k.alt || []), need = {};
      W.forEach(function (q) { shabd(q).forEach(function (t) { if (!(t.slice(0, 2) in S)) need[t.slice(0, 2)] = 1; }); });
      return R[ky] = Promise.all(Object.keys(need).map(function (a) { return lao(a).then(function (d) { S[a] = d || {}; }); })).then(function () {
        var B = {}; W.forEach(function (q) { var o = mil(q, sure), i; for (i in o) if (!(B[i] >= o[i])) B[i] = o[i]; });
        var L = Object.keys(B).map(Number).sort(function (a, b) { return B[b] - B[a] || a - b; }); return R[ky].ab = { n: L.length, L: L };
      }).catch(function (e) { delete R[ky]; throw e; });
    };
    me.lao = function (L) { // पंक्तियाँ: ज़रूरत की पोथियाँ लाकर
      var P = {}; L.forEach(function (i) { P[Math.floor(i / 40)] = 1; });
      return Promise.all(Object.keys(P).map(function (p) { return T[p] || (T[p] = lao("t" + p).then(function (d) { return T[p].ab = d || []; }).catch(function (e) { delete T[p]; throw e; })); })).then(function () { return me.do(L); });
    };
    me.do = function (L) { var o = []; for (var j = 0; j < L.length; j++) { var t = T[Math.floor(L[j] / 40)]; if (!t || !t.ab) return null; if (t.ab[L[j] % 40]) o.push(t.ab[L[j] % 40]); } return o; };
    return me;
  }
  /*<SANJHA*/
  var KVK = null; // कवि कोश का पेज; बाकी खोज src/khoj-w.js में
  function kvLi(r) { return '<li><a href="' + esc(r[0]) + '"><span class="n">' + ic("pen") + '</span><span><span class="t">' + esc(r[1]) + '</span><span class="tags">' + esc(r[2]) + '</span></span><i class="cv">›</i></a></li>'; } // v79: कवि कोश की पंक्ति
  function khDikhao() { // खोज से आए हों (?q=) तो वही पंक्ति सामने, हल्दी के रंग में
    var q = new URLSearchParams(location.search).get("q"), g = document.querySelector(".ptx,article.gr"); if (!q || !g) return;
    var k = qk(q), L = [].map.call(g.querySelectorAll(".gc,p,li,td,.gh,figcaption"), function (x, i) { var e = mk(x.textContent); e.x = x; e.o = i; return e; }), h = find(L, k, 0)[0]; if (!h) return;
    for (var d = h.e.x.closest("details"); d; d = d.parentElement && d.parentElement.closest("details")) d.open = true;
    if (h.e.x.classList.contains("mtl")) document.documentElement.classList.remove("noar");
    h.e.x.classList.add("mila"); setTimeout(function () { h.e.x.scrollIntoView({ block: "center" }); }, 120);
  }
  function chLi(x) { return '<li><a href="' + esc(x[0]) + "#c" + x[3] + '"><span class="n">' + ic("book") + '</span><span><span class="t">' + esc(x[1]) + '</span><span class="hit">' + esc(x[2] + ": " + x[4]) + '</span></span><i class="cv">›</i></a></li>'; }
  function vdLi(x) { var a = x[5] || "";
    return '<li><button class="bj bjl" type="button" data-v="' + x[0] + '" data-k="' + esc(x[2]) + '" data-a="' + esc(a) + '" data-n="' + (x[4] || "") + '" data-t="' + esc(x[1]) + '"' + (x[3] ? ' data-s="' + x[3] + '"' : "") + '><img class="bjt" src="https://i.ytimg.com/vi/' + x[0] + '/mqdefault.jpg" alt="" loading="lazy"><span><span class="t">' + esc(x[1]) + '</span><span class="tags">' + esc(a) + '</span></span></button></li>'; }
  function aurHtml(k, r, n, nm) { var b = Math.min(r.n, 60) - n; return b > 0 ? '<details class="kdx" data-aur="' + k + '" data-l="' + r.L.slice(n, 60).join(".") + '"><summary>और ' + b + ' ' + nm + '</summary><ul class="list"><li class="ush2">आ रहे हैं…</li></ul></details>' : ""; } // खोलने पर ही उतरें
  function recent(q) { var l = []; try { l = JSON.parse(store.get("rq", "[]")) || []; } catch (e) {} if (q) { l = [q].concat(l.filter(function (x) { return x !== q; })).slice(0, 6); store.set("rq", JSON.stringify(l)); } return l; }
  var EIC = { maa: "temple", book: "book", sant: "user", kavi: "pen", page: "list" };
  var SRC = window.SpeechRecognition || window.webkitSpeechRecognition;
  /* v145: बोली हुई बात साफ़: फालतू शब्द हटें, और Google जो नाम अक्सर ग़लत सुनता है वे सुधरें */
  var BOLF = [[/हरि\s*रस|हर\s*रस|हरी\s*रस/g, "हरिरस"], [/देव[िी]\s*(?:आन|यान|याण|यां|यांन|आण)(?=\s|$)|दिव्यान(?=\s|$)/g, "देवियांण"], [/ई?ईश्वर\s*दास|इसर\s*दास|ईसर\s*दास|इश्वर\s*दास/g, "ईसरदास"], [/चि[रड़]ं?ज[ाी]?व|चिरजी|चिड़जा|चिरचा|चिरंजा|चरजा/g, "चिरजा"], [/नारायण\s*दान/g, "नारायणदान"], [/गोविंद\s*दान/g, "गोविंददान"], [/रतन\s*दान/g, "रतनदान"], [/हिंग\s*लाज/g, "हिंगलाज"], [/आवड\s*माता|आवर\s*माता|आवाज\s*माता|आवड़\s*माता/g, "आवड़ माता"], [/तेमड़ा\s*राय|टेमड़ा\s*राय|तेमड़े\s*राय|तेमरा\s*राय/g, "तेमड़ाराय"], [/भादरिया\s*राय/g, "भादरिया राय"], [/मेहाई|मेहा\s*ई/g, "मेहाई"], [/इंद्र\s*बाई\s*सा/g, "इंद्र बाईसा"], [/डूंगर\s*राय/g, "डूंगरराय"], [/बीस\s*हथी/g, "बीसहथी"], [/सूर्य\s*मल(?=\s|$)/g, "सूर्यमल्ल"], [/बांके?\s*दास|बाकी\s*दास/g, "बांकीदास"]];
  var GIN = "एक दो तीन चार पांच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे".split(" ");
  function bolNambar(x) { // "एक सौ तेईस नंबर चिरजा" → 123; नंबर के अलावा और कुछ बोला हो तो जैसा है वैसा
    var w = x.replace(/चिरजाएँ|चिरजाएं|चिरजा|नंबर|नम्बर|संख्या|वाली|वीं/g, " ").replace(/पाँच/g, "पांच").trim().split(/\s+/), n = 0, i, k;
    if (!w[0]) return x; for (i = 0; i < w.length; i++) { k = /^\d+$/.test(w[i]) ? +w[i] : GIN.indexOf(w[i].normalize("NFC")) + 1; if (w[i] === "सौ") n = (n || 1) * 100; else if (k) n += k; else return x; }
    return /नंबर|नम्बर|चिरजा|संख्या/.test(x) || w.length === 1 ? String(n) : x;
  }
  function bolSaf(x) {
    x = " " + x.replace(/[।?!.,]+/g, " ").replace(/\s+/g, " ").trim() + " "; BOLF.forEach(function (r) { x = x.replace(r[0], r[1]); });
    var y = x.replace(/ (?:मुझे|मेरे को|मेरेको|कृपया|प्लीज|जरा|ज़रा|कोई|एक बार|खोजो|खोजिए|खोजें|खोज|ढूंढो|ढूँढो|सर्च|करो|कर दो|दिखाओ|दिखाइए|दिखा दो|सुनाओ|सुनाइए|सुना दो|सुननी|सुनना|चलाओ|चला दो|लगाओ|लगा दो|बजाओ|खोलो|खोल दो|पढ़नी|पढ़ना|चाहिए|है)(?= )/g, "").trim(); return bolNambar(y || x.trim());
  }
  var GAN = null; // खाते और रिपोर्ट के लिए पूरी गाँव-सूची (33 KB); खोज की अपनी हल्की सूची /gaon-khoj.json
  var gaonQ = null;
  function gaonLao(cb) { // v156: कई जगह से (खोज, खाता, रिपोर्ट); x = [नाम, तहसील, जिला, शाखा, दिखने वाला नाम], e.nm = सब नाम
    if (GAN && GAN.length) return cb && cb(); if (gaonQ) { if (cb) gaonQ.push(cb); return; } GAN = []; gaonQ = cb ? [cb] : [];
    getJ("/gaon.json").then(function (d) { var U = {}; (d.u || []).forEach(function (u) { (U[u[1]] = U[u[1]] || []).push(u); });
      GAN = d.g.map(function (x, i) { x = x.map(function (y) { return typeof y === "string" ? y.normalize("NFC") : y; }); var u = U[i] || [], a = u.map(function (z) { return z[0]; }), e = mk(x[0] + " " + a.join(" ") + " " + x[1] + " " + x[2]); e.x = x; e.o = i; e.nm = [x[0]].concat(a); u.forEach(function (z) { if (z[2]) e.dn = z[0]; }); return e; });
      var Q = gaonQ; gaonQ = null; Q.forEach(function (c) { c(); }); }, function () { GAN = null; gaonQ = null; });
  }
  function zs(d) { return !d ? "" : d === "पाकिस्तान" ? d : "जिला " + d; }
  function gLikho(g, d) { return (g + (g && d ? ", " : "") + zs(d)).slice(0, 80); } // खाते में यही रूप: "भादरेश, जिला बाड़मेर"
  function gTodo(v) { var m = /^(.*?)(?:,\s*)?(?:जिला (.+)|(पाकिस्तान))$/.exec(v || ""); return m ? [m[1].trim(), (m[2] || m[3]).trim()] : [v || "", ""]; }
  /* लिखा हुआ नाम किस गाँव का है: "Bhadresh", "Balewa, Barmer", "राणास (नागौर)", "sura charnan". पक्का एक ही मिले तभी; नहीं तो null */
  var GCH = /^(चारणान|चारणां|चारणों|चारणो|चारण|गाँव|गांव|ग्राम|मारवाड़|मारवाड़|राजस्थान|जिला|ज़िला|ज़िला|जि|तहसील|तह|पोस्ट|charnan|charna|charno|charnon|charan|gaon|gaun|village|vill|marwar|rajasthan|raj|district|distt|dist|jila|zila|tehsil|teh|post|po)$/i;
  function gRoop(t) { return String(t).normalize("NFD").replace(/[\u093c\u0901-\u0903\u200c\u200d]/g, "").replace(/ी/g, "ि").replace(/ू/g, "ु").replace(/[शष]/g, "स").replace(/ण/g, "न").replace(/ळ/g, "ल").replace(/([\u0915-\u0939])\u094d\1/g, "$1").replace(/[^\u0900-\u097f]/g, ""); }
  function gChabi(t) { return [rk(t, 0), rk(t, 1), rk(String(t).replace(/[\u0901\u0902]/g, ""), 0)].map(function (x) { return x.replace(/ /g, ""); }); }
  function saafGaon(v) {
    if (!GAN || !GAN.length || !v) return null; var hi = /[\u0900-\u097f]/.test(v), i, z = "", W, t = gTodo(v);
    if (!GAN.z) { GAN.z = {}; GAN.t = {}; GAN.forEach(function (e) { [e.x[1], e.x[2]].forEach(function (p) { if (p) gChabi(p).forEach(function (k) { GAN.t[k] = 1; }); }); }); GAN.forEach(function (e) { if (e.x[2] && !GAN.z[rk(e.x[2], 0)]) e.x[2].split("-").concat(e.x[2]).forEach(function (p) { gChabi(p).forEach(function (k) { GAN.z[k] = e.x[2]; }); }); }); }
    if (t[1]) { z = t[1].normalize("NFC"); v = t[0]; }
    W = v.split(/[^\u0900-\u097fa-zA-Z\u200c\u200d]+/).filter(Boolean);
    if (!z) for (i = W.length - 1; i > 0; i--) { var k = GAN.z[rk(W[i], 0)]; if (k) { z = k; W.splice(i, 1); break; } }
    var MP = [["bh", "भ"], ["dh", "धढ"], ["kh", "खष"], ["gh", "घ"], ["th", "थठ"], ["ph", "फ"], ["jh", "झ"]];
    function dhoondo(ws) {
      var t = ws.join(" "), K = gChabi(t), r = gRoop(t), low = t.toLowerCase(), M = K[0].length < 2 || !z && K.some(function (k) { return GAN.t[k]; }) ? [] : GAN.filter(function (e) {
        if (z && e.x[2] && e.x[2] !== z) return false;
        if (!e.gk) { e.gk = {}; e.gr = {}; e.nm.forEach(function (n) { n.split(/[\/(]/).forEach(function (p) { if (!p.trim()) return; gChabi(p).forEach(function (k) { e.gk[k] = 1; }); e.gr[gRoop(p)] = 1; }); }); }
        return hi ? e.gr[r] : K.some(function (k) { return e.gk[k]; }) && MP.every(function (p) { return low.indexOf(p[0]) < 0 || p[1].split("").some(function (c) { return e.nm.join("").indexOf(c) >= 0; }); }); });
      return M.length === 1 ? M[0] : null;
    }
    var N = W.filter(function (w, i) { return !i || !GCH.test(w); }), e = dhoondo(W) || (N.length < W.length ? dhoondo(N) : null);
    return e ? { g: e.dn || e.x[0], d: e.x[2] || z } : null;
  }
  function gSujhav(v) { // सिर्फ़ गाँव के नाम में खोज (तहसील और जिले में नहीं)
    if (!GAN.n) GAN.n = GAN.map(function (e) { var m = mk(e.nm.join(" ")); m.o = e.o; m.g = e; return m; });
    return find(GAN.n, qk(v), 3).slice(0, 6).map(function (r) { return { e: r.e.g }; });
  }
  function gaonKhana(v) { // खाते के फ़ॉर्म में गाँव और जिला
    var t = gTodo(v || "");
    return '<label>गाँव / ठिकाना<input name="village" maxlength="60" autocomplete="off" data-tp="gaon" placeholder="अपना गाँव" value="' + esc(t[0]) + '"></label><div class="gsug" role="listbox" aria-label="गाँव के सुझाव"></div><label>जिला<input name="zila" maxlength="30" list="zilalist" autocomplete="off" placeholder="गाँव चुनते ही अपने-आप" value="' + esc(t[1]) + '"></label><datalist id="zilalist"></datalist>';
  }
  function gaonJodo(f) { // हिंदी या English, किसी में भी लिखो: नाम और जिला; न मिले तो भी कोई रोक नहीं
    var q = f.village, z = f.zila, box = f.querySelector(".gsug"), t = null; if (!q || !box) return;
    function lao() { gaonLao(function () { var S = {}; GAN.forEach(function (e) { S[e.x[2]] = 1; }); f.querySelector("#zilalist").innerHTML = Object.keys(S).filter(Boolean).sort().map(function (d) { return '<option value="' + esc(d) + '">'; }).join(""); if (q.value && document.activeElement === q) dikhao(); }); }
    function dikhao() {
      var v = q.value.trim(); if (!GAN || !GAN.length || v.length < 2) { box.innerHTML = ""; return; }
      var L = gSujhav(v);
      box.innerHTML = L.map(function (r) { return '<button type="button" role="option" data-gi="' + r.e.o + '"><b>' + esc(r.e.dn || r.e.x[0]) + '</b><small>' + esc([r.e.x[1] && r.e.x[1] !== r.e.x[2] ? "तहसील " + r.e.x[1] : "", zs(r.e.x[2])].filter(Boolean).join(", ")) + '</small></button>'; }).join("") + '<p>' + (L.length ? "अपना गाँव दबाइए। सूची में न हो तो जैसा लिखा है वैसा ही रहने दीजिए।" : "यह गाँव सूची में नहीं है, कोई बात नहीं। नीचे जिला लिख दीजिए, हम जोड़ देंगे।") + '</p>';
    }
    q.addEventListener("focus", lao, { once: true }); z.addEventListener("focus", lao, { once: true });
    q.addEventListener("input", function () { clearTimeout(t); t = setTimeout(dikhao, 140); });
    box.addEventListener("click", function (e) { var b = e.target.closest("[data-gi]"); if (!b) return; var g = GAN[+b.getAttribute("data-gi")]; q.value = g.dn || g.x[0]; if (g.x[2]) z.value = g.x[2]; box.innerHTML = '<p class="ok">✓ ' + esc(gLikho(q.value, z.value)) + '</p>'; if (!g.x[2]) z.focus(); });
  }
  function gaonSe(f) { // v158: जिला ख़ुद लिखा हो तो वही रहे ("barmer" → बाड़मेर); कुछ भी ग़लत हो तो जैसा लिखा वैसा, रोक कभी नहीं
    var g = f.village.value.trim(), d = f.zila.value.trim().replace(/^(जिला|ज़िला)\s+/, "");
    try { saafGaon(g || "क"); if (d && GAN && GAN.z) d = GAN.z[rk(d, 0)] || d; var m = saafGaon(gLikho(g, d)); if (m) return gLikho(m.g, d || m.d); } catch (x) {} return gLikho(g, d);
  }
  function nambar(v) { v = String(v || "").replace(/[०-९]/g, function (c) { return c.charCodeAt(0) - 2406; }).replace(/\D/g, ""); return v.length > 10 ? v.replace(/^(0091|091|91|0+)(?=\d{10}$)/, "") : v; } // "+91 95095 53600", "०९५०…", "९५०९५…" सब ठीक
  /* ---------- खोज का दिमाग अलग धागे में (v197): src/khoj-w.js. स्क्रीन सिर्फ़ नतीजे दिखाती है, इसलिए लिखना कभी नहीं अटकता ---------- */
  var KHB = null, KHQ = [], KHC = {}, KHN = 0;
  function khPuchho(d, f) { d.id = ++KHN; KHC[d.id] = f; if (KHB) KHB(d); else KHQ.push(d); khChalu(); return d.id; }
  function khChalu() {
    if (KHB || khChalu.on) return; khChalu.on = 1;
    function mila(d) { var f = KHC[d.id]; if (f) f(d); }
    verLao().then(function () {
      var bheja = [], w = null, S = { shuru: { j: (VJ && VJ.j) || {}, ver: VER, gh: wahan() ? PGH : "" } };
      function seedha() { // Worker न चले तो वही फ़ाइल यहीं
        var o = document.createElement("script"); o.src = uv("/khojw.js"); o.onload = function () { KHB = window.__kcKH(mila); KHB(S); bheja.concat(KHQ.splice(0)).forEach(function (d) { KHB(d); }); }; o.onerror = function () { khChalu.on = 0; KHB = null; }; KHB = null; document.head.appendChild(o);
      }
      try { w = new Worker(uv("/khojw.js")); } catch (e) { return seedha(); }
      w.onmessage = function (e) { bheja = null; mila(e.data); }; w.onerror = function (e) { if (e.preventDefault) e.preventDefault(); if (bheja) { try { w.terminate(); } catch (x) {} seedha(); } };
      KHB = function (d) { if (bheja && !d.shuru) bheja.push(d); w.postMessage(d); }; KHB(S); KHQ.splice(0).forEach(function (d) { KHB(d); });
    });
  }
  function gaonPata(x) { return x[3] ? "/samaj/gaon/" + x[3] + "/" : "/samaj/gaon/?g=" + x[4]; }
  function openSearch(q0, bolo) {
    if (document.querySelector(".usx")) return;
    var o = document.createElement("div"); o.className = "usx"; o.setAttribute("role", "dialog"); o.setAttribute("aria-label", "सब में खोजें");
    o.innerHTML = '<div class="ush"><button class="usc" type="button" aria-label="बंद करें">‹</button><input id="uq" type="search" enterkeyhint="search" autocomplete="off" aria-label="सब में खोजें">' + (SRC ? '<button class="umic" type="button" aria-label="बोलकर खोजें">' + ic("mic") + '</button>' : "") + '</div><div class="usr" id="usr"></div>';
    document.body.appendChild(o); document.documentElement.classList.add("usopen");
    var inp = o.querySelector("#uq"), out = o.querySelector("#usr"), t = null, last = "", ab = 0, G = {}, KH = {}, kf = [], kt = 0;
    function close() { delete KHC[ab]; clearTimeout(t); clearTimeout(kt); if (KHB) KHB({}); o.remove(); document.documentElement.classList.remove("usopen"); ovShut(close); }
    o._c = close; ovOpen(close);
    function khaali() { delete KHC[ab]; ab = 0; last = ""; kf = []; out.removeAttribute("data-wait"); }
    function blank() {
      khaali(); var rq = recent();
      out.innerHTML = (rq.length ? '<h3 class="ugh">पिछली खोज</h3><div class="chips wrapc">' + rq.map(function (x) { return '<button type="button" class="chip" data-q="' + esc(x) + '">' + esc(x) + '</button>'; }).join("") + '</div>' : "") +
        '<h3 class="ugh">माँ और ग्रंथ</h3><div class="chips wrapc">' + RING.map(function (x) { return '<button type="button" class="chip" data-q="' + x[1] + '">' + x[0] + '</button>'; }).join("") + '</div>' +
        '<p class="ush2">चिरजा का नंबर, कोई भी शब्द, माँ, कलाकार, कवि, ग्रंथ या गाँव: हिंदी में लिखें या English में (karni, narayandan, bhadresh)।</p>';
    }
    typeAnim(function (x) { inp.placeholder = x; }, inp, function () { return !inp.value; });
    o.querySelector(".usc").onclick = close;
    var mic = o.querySelector(".umic"), rc = null; if (mic) mic.onclick = function () { // v69, v145: Google के पाँच अनुमान; जो अपनी सामग्री से सबसे अच्छा मिले वही खोज
      if (rc) { rc.stop(); return; }
      try { rc = new SRC(); } catch (e) { return; } rc.lang = "hi-IN"; rc.interimResults = true; rc.maxAlternatives = 5; mic.classList.add("on"); inp.value = ""; inp.placeholder = "बोलिए…"; inp.blur(); khaali();
      var pk = 0; bolDikhe("सुन रहे हैं… चिरजा, माँ, गायक, कवि या गाँव का नाम बोलिए");
      function bolDikhe(x, b) { out.innerHTML = '<div class="bol"><i></i><span></span></div>'; out.querySelector("span").textContent = x; if (b) { out.querySelector("i").remove(); } }
      rc.onresult = function (e) {
        var r = e.results[e.results.length - 1], s = ""; for (var i = 0; i < e.results.length; i++) s += e.results[i][0].transcript; if (!s.trim()) return;
        if (!r.isFinal) { inp.value = s; bolDikhe(s); return; }
        var A = []; if (e.results.length === 1) for (i = 0; i < r.length; i++) A.push(r[i].transcript); else A = [s];
        inp.value = bolSaf(A[0]); pk = 1; bolDikhe(inp.value); bolChuno(A, function (x) { if (pk !== 1 || !document.body.contains(o)) return; pk = 2; inp.value = x; run(); if (x.length > 1) recent(x); });
      };
      rc.onerror = function (e) { var x = { "not-allowed": "माइक की अनुमति नहीं है। Chrome में ऊपर ताले के निशान पर दबाकर माइक चालू करें।", "service-not-allowed": "माइक की अनुमति नहीं है। Chrome में ऊपर ताले के निशान पर दबाकर माइक चालू करें।", network: "बोलकर खोजने के लिए नेट चाहिए।", "no-speech": "आवाज़ नहीं आई। माइक दबाकर थोड़ा पास से बोलिए।", "audio-capture": "फ़ोन का माइक नहीं मिला।" }[e.error]; if (x) { pk = 3; bolDikhe(x, 1); } };
      rc.onend = function () { rc = null; mic.classList.remove("on"); inp.placeholder = "लिखिए या माइक दबाकर बोलिए"; if (!pk) { if (inp.value.trim()) { inp.value = bolSaf(inp.value); run(); } else bolDikhe("आवाज़ नहीं आई। माइक दबाकर थोड़ा पास से बोलिए।", 1); } }; try { rc.start(); } catch (e) { rc = null; mic.classList.remove("on"); }
    };
    o.addEventListener("click", function (e) {
      var c = e.target.closest("[data-q]"); if (c) { inp.value = c.getAttribute("data-q"); run(); inp.blur(); return; }
      var gk = e.target.closest("[data-gkh]"); if (gk) { gk.disabled = true; gk.querySelector("small").textContent = "पाठ आ रहा है…"; pura(1); return; }
      var uj = e.target.closest("[data-usj]"); if (uj) { var ue = document.getElementById(uj.getAttribute("data-usj")); if (ue) ue.scrollIntoView({ block: "start" }); return; }
      if (e.target.closest("a[href],button.bj") && inp.value.trim().length > 1) recent(inp.value.trim());
    });
    o.addEventListener("toggle", function (e) { // "और 34 वीडियो": खोलने पर ही उनके नाम उतरें; बाकी लंबी सूचियाँ भी खोलने पर ही बनें
      var d = e.target; if (!d.open || !d.hasAttribute || d._f) return; if (d._L) { d._f = 1; d.querySelector("ul,div").innerHTML = d._L(); paintFav(d); return; } if (!d.hasAttribute("data-aur")) return; d._f = 1; var v = d.getAttribute("data-aur"), u = d.querySelector("ul");
      khPuchho({ lao: v, L: d.getAttribute("data-l").split(".").map(Number) }, function (r) { delete KHC[r.id]; if (r.bad) { d._f = 0; u.innerHTML = '<li class="ush2">नेट जाँचकर फिर खोलें</li>'; } else u.innerHTML = r.R.map(v === "v" ? vdLi : chLi).join(""); });
    }, true);
    ovLinks(o);

    /* हर हिस्से की अपनी जगह: जो बदला वही दोबारा बनता है, और एक बार में एक ही, ताकि कोई रुकावट लंबी न हो */
    var HISSE = ["tabs", "paas", "top", "ka", "ch", "vd", "sh", "gn", "kh", "kv", "full", "chh", "khatm"], AUR = {};
    function khane() { out.innerHTML = HISSE.map(function (k) { return '<div data-h="' + k + '"></div>'; }).join(""); G = {}; AUR = {}; KH = {}; }
    function rakho(k, h, L) { if (!KH[k]) KH[k] = out.querySelector('[data-h="' + k + '"]'); if (!KH[k] || G[k] === h) return; G[k] = h; AUR[k] = L; kf = kf.filter(function (x) { return x !== k; }); if (k === "top") lagao(k); else { kf.push(k); if (!kt) kt = setTimeout(agla, 0); } }
    function lagao(k) { var d = KH[k], x; if (!d) return; d.innerHTML = G[k]; if (AUR[k]) { x = d.querySelector("details[data-der]"); if (x) x._L = AUR[k]; } if (k === "ch" || k === "sh" || k === "kh") paintFav(d); }
    function agla() { kt = 0; var k = kf.shift(); if (!k) return; lagao(k); if (kf.length) kt = setTimeout(agla, 0); }
    function der(n, nm, tg) { return n > 0 ? '<details class="kdx usk" data-der><summary>और ' + n + ' ' + nm + '</summary><' + (tg || 'ul class="list card"') + '></' + (tg || "ul").split(" ")[0] + '></details>' : ""; }
    function card(u, i, a, b, c) { return '<a class="card srow' + (c || "") + '" href="' + esc(u) + '"><span class="n">' + i + '</span><span class="ax"><b>' + esc(a) + '</b><small>' + esc(b) + '</small></span><i class="cv">›</i></a>'; }
    function kr(x) { return '<a class="card srow" href="/kalakar/' + esc(x[0]) + '/">' + (x[4] ? '<img class="kav sm" src="https://i.ytimg.com/vi/' + x[4] + '/mqdefault.jpg" alt="" loading="lazy">' : '<span class="n">' + ic("mic") + '</span>') + '<span class="ax"><b>' + esc(x[1]) + '</b><small>' + esc([x[2], x[3] + " वीडियो"].filter(Boolean).join(" · ")) + '</small></span><i class="cv">›</i></a>'; }
    function gTag(x) { return [x[1] ? "तहसील " + x[1] : "", zs(x[2])].filter(Boolean).join(", "); }
    function gLi(x) { return '<li><a href="' + gaonPata(x) + '"><span class="n">' + ic("home") + '</span><span><span class="t">' + esc(x[0]) + '</span><span class="tags">' + esc(gTag(x)) + '</span></span><i class="cv">›</i></a></li>'; }
    function cLi(r) { var c = r.c, y = c.yv; if (y.length) { y = [y[0]]; y.length = c.nv; c.yv = y; } return row(c, r.r && rk(r.r[2]) !== rk(c.t) ? r.r[2] : "", "/c/" + c.n + "/" + (r.r ? "?l=" + r.r[0] + "-" + r.r[1] : "")); }
    function upr(r) {
      var x = r.x; if (r.k === "num") return card("/c/" + r.c.n + "/", r.c.n, "चिरजा " + r.c.n, r.c.t, " usn");
      if (r.k === "ch") return card("/c/" + r.c.n + "/" + (r.r ? "?l=" + r.r[0] + "-" + r.r[1] : ""), ic("diya"), r.r ? r.r[2] : r.c.t, "चिरजा " + r.c.n + (r.r && rk(r.r[2]).indexOf(rk(r.c.t)) < 0 ? " · " + r.c.t : ""));
      if (r.k === "kal") return kr(x); if (r.k === "gaon") return card(gaonPata(x), ic("home"), x[0], "गाँव · " + gTag(x));
      return card(x[1], ic(EIC[x[0]] || "list"), x[2], x[3]);
    }
    function gsir(i, c, nm, n) { return '<h3 class="ugh" id="us' + i + '">' + ic(c) + " " + nm + ' <small>' + n + '</small></h3>'; }
    var BANAO = {
      top: function (d) { return d.R.map(upr).join(""); },
      paas: function (d) { return d.R.length ? '<h3 class="ugh">क्या आप यह ढूँढ रहे थे?</h3><div class="chips wrapc">' + d.R.map(function (x) { return '<button type="button" class="chip" data-q="' + esc(x) + '">' + esc(x) + '</button>'; }).join("") + '</div>' : ""; },
      ka: function (d) { return d.n ? [der(d.n, "कलाकार", "div"), function () { return d.R.map(kr).join(""); }] : ""; },
      ch: function (d) { return d.n ? [gsir(1, "diya", "चिरजाएँ", d.n) + '<ul class="list card">' + d.R.slice(0, 8).map(cLi).join("") + "</ul>" + der(Math.min(d.R.length, 40) - 8, "चिरजाएँ"), function () { return d.R.slice(8, 40).map(cLi).join(""); }] : ""; },
      vd: function (d) { return d.n ? gsir(2, "play", "वीडियो", d.n) + '<div class="card kbx"><ul class="list">' + d.R.slice(0, 6).map(vdLi).join("") + '</ul>' + aurHtml("v", d, 6, "वीडियो") + '</div>' : ""; },
      sh: function (d) { function li(x) { return '<li><a href="' + esc(x[0]) + '"><span class="n">' + ic("book") + '</span><span><span class="t">' + esc(x[2]) + ' — ' + esc(x[1]) + '</span><span class="hit">' + esc(x[3].slice(0, 90)) + '</span></span><i class="cv">›</i></a></li>'; }
        return d.n ? [gsir(3, "book", "साहित्य", d.n) + '<ul class="list card">' + d.R.slice(0, 8).map(li).join("") + "</ul>" + der(d.R.length - 8, "छंद"), function () { return d.R.slice(8).map(li).join(""); }] : ""; },
      gn: function (d) { return d.n ? [gsir(8, "home", "गाँव", d.n) + '<ul class="list card">' + d.R.slice(0, 6).map(gLi).join("") + "</ul>" + der(d.R.length - 6, "गाँव"), function () { return d.R.slice(6).map(gLi).join(""); }] : ""; },
      kh: function (d) { return d.n ? [gsir(4, "books", "ज्ञान-कोश", d.n) + '<ul class="list card klist">' + d.R.slice(0, 8).map(kRow).join("") + "</ul>" + der(d.R.length - 8, "रचनाएँ और लेख"), function () { return d.R.slice(8).map(kRow).join(""); }] : ""; },
      kv: function (d) { return d.R.length ? '<h3 class="ugh" id="us7">कवि कोश <small>' + d.n + '</small></h3><ul class="list card">' + d.R.slice(0, 6).map(kvLi).join("") + (d.n > 6 ? '<li><a href="/samaj/kavi/?q=' + encodeURIComponent(last) + '"><span class="n">' + ic("list") + '</span><span><span class="t">सब ' + d.n + ' कवि देखें</span></span><i class="cv">›</i></a></li>' : "") + "</ul>" : ""; }
    }, TAB = [["ch", "चिरजाएँ", 1], ["vd", "वीडियो", 2], ["sh", "साहित्य", 3], ["gn", "गाँव", 8], ["kh", "कोश", 4], ["kv", "कवि", 7]], N = {}, puraH = 0;
    function tabs() { var L = TAB.filter(function (x) { return N[x[0]]; }); rakho("tabs", L.length > 1 ? '<div class="hub usj">' + L.map(function (x) { return '<button type="button" data-usj="us' + x[2] + '">' + x[1] + ' <small>' + N[x[0]] + '</small></button>'; }).join("") + '</div>' : ""); }
    function khatm(d) { // सब हिस्से आ गए: कुछ न मिला हो तो भी रास्ता खुला रहे
      if (d.ho) out.removeAttribute("data-wait"); tabs();
      rakho("khatm", !d.ho ? '<p class="ush2">' + (d.kuch ? "और खोज रहे हैं…" : "खोज रहे हैं…") + '</p>' : d.kuch ? "" : '<div class="pempty"><b>"' + esc(last) + '" नाम से कुछ नहीं मिला</b><p>' + (d.num ? "" : "ऊपर का बटन दबाकर सब रचनाओं के पूरे पाठ में खोजिए, या ") + 'दूसरी वर्तनी से देखिए।' + (d.bad ? "<br>नेट कमज़ोर है, इसलिए पूरी खोज नहीं हो पाई।" : "") + '</p><a class="btn go" target="_blank" rel="noopener" href="https://wa.me/919509553600?text=' + encodeURIComponent("जय माता जी री सा, साइट पर यह नहीं मिला: " + last) + '">' + ic("chat") + ' विक्रम जी को बताइए</a></div>');
    }
    function pura(jao) { // पूरे पाठ में: रचनाएँ, लेख, अर्थ; फिर पुराने कवियों के छंद
      puraH = 1; var q = last; if (!jao) rakho("full", '<p class="ush2">पूरे पाठ में खोज रहे हैं…</p>');
      khPuchho({ pura: q }, function (d) {
        if (q !== last || !document.body.contains(o)) { delete KHC[d.id]; return; }
        if (d.p === "chh") { delete KHC[d.id]; rakho("chh", '<h3 class="ugh" id="us5">पुराने कवियों के छंदों में <small>' + d.n + '</small></h3>' + (d.n ? '<ul class="list card">' + d.R.map(chLi).join("") + '</ul>' + aurHtml("c", d, 15, "छंद") : '<p class="ush2">इन शब्दों का कोई छंद नहीं मिला।</p>')); return; }
        if (d.bad) { delete KHC[d.id]; puraH = 0; G.full = ""; rakho("full", pbtn("इसके लिए नेट चाहिए, फिर दबाएँ")); return; }
        function li(p) { return '<li><a href="' + esc(p[0]) + "?q=" + encodeURIComponent(q) + '"><span class="n">' + ic("book") + '</span><span><span class="t">' + esc(p[1]) + '</span><span class="tags">' + esc(p[2]) + '</span></span><i class="cv">›</i></a></li>'; }
        rakho("full", '<h3 class="ugh" id="us6">रचनाओं और लेखों के पाठ में <small>' + d.n + '</small></h3>' + (d.n ? '<ul class="list card">' + d.R.slice(0, 15).map(li).join("") + '</ul>' + der(d.R.length - 15, "पेज") + (d.J.length ? '<details class="kdx usk" data-j><summary>मिलते-जुलते शब्द वाले ' + d.J.length + ' पेज</summary><ul class="list card"></ul></details>' : "") : '<p class="ush2">किसी पाठ में ये सब शब्द साथ नहीं मिले।</p>'), function () { return d.R.slice(15).map(li).join(""); });
        setTimeout(function () { var j = out.querySelector("[data-j]"), u = document.getElementById("us6"); if (j) j._L = function () { return d.J.map(li).join(""); }; if (jao && u) u.scrollIntoView({ block: "start" }); }, 30);
      });
    }
    function pbtn(m) { return '<button type="button" class="card srow gkh" data-gkh=""><span class="n">' + ic("book") + '</span><span class="ax"><b>पूरे पाठ में भी खोजें</b><small>' + (m || "__KN__ रचनाओं, लेखों और अर्थों के हर शब्द में") + '</small></span><i class="cv">›</i></button>'; }
    function run() {
      clearTimeout(t); var q = inp.value.trim(); if (!q) { blank(); return; } if (q === last) return;
      delete KHC[ab]; last = q; N = {}; if (!out.querySelector("[data-h]")) khane(); o.scrollTop = 0; out.setAttribute("data-wait", "");
      var num = /^\D{0,16}[\d०-९]{1,3}\D{0,3}$/.test(q), naya = 1;
      ab = khPuchho({ q: q }, function (d) {
        if (!document.body.contains(o)) { delete KHC[d.id]; return; }
        if (d.p === "adha" || d.p === "end") { khatm(d); return; }
        if (naya) { naya = 0; ["full", "chh"].forEach(function (k) { rakho(k, ""); }); if (puraH && !num) setTimeout(function () { if (q === last) pura(); }, 500); else rakho("full", num || q.length < 2 ? "" : pbtn()); } // पिछली खोज के नतीजे नए आने तक रहें, स्क्रीन न झपके
        var h = BANAO[d.p] ? BANAO[d.p](d) : ""; if (d.p !== "top" && d.p !== "paas" && d.p !== "ka") N[d.p] = d.p === "kv" && !d.R.length ? 0 : d.n; if (typeof h === "string") rakho(d.p, h); else rakho(d.p, h[0], h[1]);
        if (d.p === "top") ["vd", "kv", "sh"].forEach(function (k) { if (N[k] === undefined) rakho(k, ""); });
      });
    }
    inp.addEventListener("input", function () { clearTimeout(t); t = setTimeout(run, 30); });
    inp.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); run(); var a = out.querySelector(".usn"); if (a) ovNav(a.getAttribute("href")); else inp.blur(); } });
    if (q0) { inp.value = q0; run(); } else { blank(); if (bolo && mic) setTimeout(function () { mic.click(); }, 60); else setTimeout(function () { inp.focus(); }, 50); }
    khChalu();
  }
  function bolChuno(A, cb) { khPuchho({ bol: A.map(bolSaf) }, function (d) { delete KHC[d.id]; cb(d.bol); }); } // कौन-सा अनुमान सबसे अच्छा मिला, यह src/khoj-w.js बताता है
  function homeBits() { // मुख्य पेज: खोज-पट्टी का चलता संदेश, घूमते नाम, मेरी पसंद
    var tw = document.getElementById("tw"); if (tw && !tw._t) { tw._t = 1; typeAnim(function (x) { tw.textContent = x; }, tw); }
    runRing(document.querySelector("#ringh .ring")); runRing(document.querySelector("#ringk .ring"), -1);
    var hf = document.getElementById("hfav"); if (hf && !hf._d) { hf._d = 1; var fl = favs();
      if (fl.length) hf.innerHTML = '<div class="sech"><h2>मेरी पसंद</h2><a href="/pasand/">सभी ' + fl.length + ' ›</a></div><ul class="list card klist">' + fl.slice(0, 5).map(function (f) { var ext = /^https?:/.test(f.u);
        return '<li><a href="' + esc(f.u) + '"' + (ext ? ' target="_blank" rel="noopener"' : "") + '><span class="n">' + ic(/^\/c\//.test(f.u) ? "diya" : /^\/sahitya\//.test(f.u) ? "book" : "books") + '</span><span><span class="t">' + esc(f.t || f.u) + '</span><span class="tags">' + esc(f.s || "") + '</span></span><i class="cv">›</i></a></li>'; }).join("") + '</ul>'; }
  }
  docOn("click", function (e) { var b = e.target.closest && e.target.closest(".usb,.usbig,.kmic"); if (b) { e.preventDefault(); openSearch("", b.classList.contains("kmic")); } });
  docOn("click", function (e) { var b = e.target.closest && e.target.closest("[data-ndr]"); if (b) { var t = new Date(); copyText(b.getAttribute("data-ndr") + " (देखा: " + t.getDate() + "-" + (t.getMonth() + 1) + "-" + t.getFullYear() + ")").then(function () { toast("संदर्भ कॉपी हो गया"); }); } }); // v199
  if (!SRC) [].forEach.call(document.querySelectorAll(".kmic"), function (b) { b.remove(); });

  /* ---------- 📤 आगे भेजिए (v158): संदेश, फ़ोटो और QR का काम src/share.js में, दबाने पर ही उतरता है ---------- */
  var WASVG = ic("wa"), SHQ = null;
  function copyText(t) {
    try { if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(t); } catch (e) {}
    return new Promise(function (ok) { var a = document.createElement("textarea"); a.value = t; a.style.position = "fixed"; a.style.opacity = "0"; document.body.appendChild(a); a.select(); try { document.execCommand("copy"); } catch (e) {} a.remove(); ok(); });
  }
  function SH(cb) {
    var cb0 = cb; cb = function (S) { S.bhasha(function () { cb0(S); }); }; // v182: गुजराती हो तो पहले गुजराती बोल
    if (window.__kcSH) return cb(window.__kcSH); if (SHQ) { SHQ.push(cb); return; } SHQ = [cb];
    verLao().then(function () { var o = document.createElement("script"); o.src = uv("/share.js"); o.onload = function () { window.__kcSH = window.__kcShare({ ic: ic, esc: esc, toast: toast, copyText: copyText, store: store, ga: ga, getJ: getJ, uv: uv, lipi: lipi, guj: guj, ghar: function (u) { return wahan() ? PGH + u : ""; }, terOf: terOf, dn: dn, goTo: goTo, ovOpen: ovOpen, ovShut: ovShut, D: function () { return D; } }); var Q = SHQ; SHQ = null; Q.forEach(function (c) { c(window.__kcSH); }); }; o.onerror = function () { SHQ = null; toast("नेट जाँचें"); }; document.head.appendChild(o); });
  }
  function closeShs() { if (window.__kcSH) window.__kcSH.band(); }
  function decorShr(root) {
    [].forEach.call((root || document).querySelectorAll(".shr:empty"), function (d) {
      var dil = d.closest(".gbi") ? '<button class="ib fvb" type="button" data-fu="' + esc(d.getAttribute("data-su")) + '" data-t="' + esc(d.getAttribute("data-st")) + '" data-s="' + (/^\/kosh\//.test(d.getAttribute("data-su")) ? "ज्ञान-कोश" : "साहित्य") + '" aria-label="पसंद">' + ic("heart") + '</button>' : ""; // v73: रचना के पेज से भी पसंद
      d.innerHTML = dil + '<button class="ib wa" type="button" data-sh="wa" aria-label="WhatsApp पर भेजें">' + WASVG + '</button><button class="ib" type="button" data-sh="sheet" aria-label="शेयर — लिंक, QR, दूसरे ऐप">📤</button>';
    });
    if (document.querySelector(".gbi .fvb")) paintFav();
  }
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-sh]"); if (!b) return;
    e.preventDefault();
    var wa = b.getAttribute("data-sh") === "wa";
    (/^\/c\/\d/.test(location.pathname) || b.closest("article[data-n]") ? DP().catch(function () {}) : Promise.resolve()).then(function () { SH(function (S) { var it = S.itemOf(b); if (wa) { ga("share", { method: "whatsapp", item_id: it.u }); S.whatsapp(S.naya(it)); } else S.open(it); }); });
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
    SH(function (S) { S.whatsapp(S.naya(S.itemOf(b))); });
  });

  /* 📊 v32: Google Analytics घटनाएँ (gtag हो तभी) */
  function ga(name, p) { try { if (window.gtag) window.gtag("event", name, p || {}); } catch (e) {} }
  /* ---------- 👤 v35 अपना खाता (मोबाइल + PIN) — Firebase, ज़रूरत पर ही लोड ---------- */
  function fbReady(cb) {
    if (!window.KC_FB) { toast("खाते की सुविधा जल्दी शुरू होगी 🙏"); return; }
    if (window.KCFB) return cb(window.KCFB);
    window.addEventListener("kcfb", function () { cb(window.KCFB); }, { once: true });
    if (!document.getElementById("fbjs")) { var sc = document.createElement("script"); sc.id = "fbjs"; sc.src = uv("/fb.js"); sc.onerror = function () { toast("नेट जाँचें"); sc.remove(); }; document.head.appendChild(sc); }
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
    if (d.village && !gTodo(d.village)[1]) gaonLao(function () { // v156: पहले लिखा नाम पक्का एक ही गाँव का हो तो सही वर्तनी और जिला अपने-आप
      var m = saafGaon(d.village), u = me(); if (!m || !u || u.phone !== phone) return; var g = gLikho(m.g, m.d); if (g === d.village) return;
      F.save(phone, { village: g }).then(function () { setMe(Object.assign({}, me(), { village: g })); toast("🏡 आपका गाँव “" + g + "” लिख दिया। सही न हो तो “खाता” में बदल लीजिए।"); }, function () {});
    });
    if (d.lipi && !store.get("lipichuni", "")) { store.set("lipi", d.lipi === "g" ? "gu" : ""); store.set("lipichuni", "1"); lipiLagao(); }
    else if (store.get("lipichuni", "") && d.lipi !== (lipi() ? "g" : "d")) F.save(phone, { lipi: lipi() ? "g" : "d" }).catch(function () {});
    paintFav(); paintVfav(); redrawP();
  }
  var ERR = { "auth/email-already-in-use": "यह नंबर पहले से जुड़ा है। अपना पुराना 6 अंकों का PIN यहीं डालिए, खाता खुल जाएगा। PIN भूल गए हों तो “खाता खोलें” में नीचे WhatsApp का बटन है।", "auth/invalid-credential": "मोबाइल नंबर या PIN सही नहीं है।", "auth/wrong-password": "PIN सही नहीं है।", "auth/user-not-found": "इस नंबर से कोई खाता नहीं — \"नया खाता\" बनाइए।", "auth/too-many-requests": "बहुत बार कोशिश हुई — थोड़ी देर बाद फिर कीजिए।", "auth/network-request-failed": "नेट नहीं चल रहा — जाँचकर फिर कीजिए।", "auth/operation-not-allowed": "खाते अभी चालू नहीं हुए — विक्रम जी को बताइए।", "auth/requires-recent-login": "सुरक्षा के लिए एक बार बाहर निकलकर फिर खाता खोलें, फिर मिटाएँ।", "permission-denied": "अनुमति नहीं मिली — विक्रम जी को बताइए।" };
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
  function closeAcc() { var w = document.getElementById("acc"); if (w) w.remove(); document.documentElement.classList.remove("shsopen"); ovShut(closeAcc); }
  function welcome(box, u, cb) {
    box.innerHTML = '<div class="wlc"><div class="wjai">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</div><div class="wpad">पधारो सा 🙏</div><div class="wname"></div><div class="wvil"></div><div class="wph"></div></div>';
    var t = (u.name || "") + " हुकुम", i = 0, el = box.querySelector(".wname");
    (function ty() { el.textContent = t.slice(0, ++i); if (i < t.length) setTimeout(ty, 70); else { box.querySelector(".wvil").textContent = u.village ? "🏡 " + u.village : ""; box.querySelector(".wph").textContent = "📱 " + mask(u.phone); if (cb) setTimeout(cb, 900); } })();
  }
  function malikHai() { return store.get("kcowner", "") === "1"; } // इस फ़ोन में एडमिन लॉगिन है
  function openAcc(mode) {
    if (malikHai() && !me()) { goTo("/sankalankarta/"); return; } // v179: एडमिन से "खाता बनाइए" नहीं कहना
    closeShs(); closeAcc();
    var u = me(), w = document.createElement("div"); w.id = "acc"; w.className = "shs noprint"; w.setAttribute("role", "dialog");
    w.innerHTML = '<div class="shb acb"><button class="mb shx" type="button" aria-label="बंद करें">✕</button><div class="acbody"></div></div>';
    document.body.appendChild(w); document.documentElement.classList.add("shsopen"); ovOpen(closeAcc); ovLinks(w);
    var B = w.querySelector(".acbody");
    w.addEventListener("click", function (e) { if (e.target === w || e.target.closest(".shx")) closeAcc(); });
    function form(tab) {
      B.innerHTML = '<div class="shh">👤 अपना खाता</div><p class="acwhy">आपकी पसंद, प्लेलिस्ट और रुचि हमेशा सुरक्षित — फ़ोन बदलें तब भी।</p>' +
        '<div class="ptabs"><button type="button" data-at="new" class="' + (tab === "new" ? "on" : "") + '">✨ नया खाता</button><button type="button" data-at="in" class="' + (tab === "in" ? "on" : "") + '">🔑 खाता खोलें</button></div>' +
        '<form class="acf" autocomplete="on" novalidate>' + (tab === "new" ? '<label>शुभ नाम (ज़रूरी)<input name="name" required maxlength="60" autocomplete="name" placeholder="आपका शुभ नाम लिखिए"></label>' + gaonKhana("") : "") +
        '<label>मोबाइल नंबर (ज़रूरी)<input name="phone" required data-tp="phone" inputmode="tel" maxlength="20" autocomplete="tel-national" placeholder="10 अंकों का नंबर"></label>' +
        '<label>' + (tab === "new" ? "अपना 6 अंकों का PIN बनाइए" : "6 अंकों का PIN") + '<input name="pin" required data-tp="pin" inputmode="numeric" type="password" maxlength="6" autocomplete="' + (tab === "new" ? "new-password" : "current-password") + '" placeholder="••••••"></label>' +
        '<label class="acc2"><input type="checkbox" data-dikh> PIN दिखाएँ, ताकि भूल न हो</label>' +
        '<button class="acgo" type="submit">' + (tab === "new" ? "खाता बनाएँ" : "खाता खोलें") + '</button><div class="acerr"></div>' +
        '<p class="acnote">' + (tab === "new" ? "PIN आपका ताला है — याद रखिए। खाता बनाने पर आपका नाम, गाँव और मोबाइल नंबर संकलनकर्ता विक्रम चारण जी के पास रहेगा; वे समाज, जागरण व नई रचनाओं की सूचना के लिए आपसे संपर्क कर सकते हैं। यह जानकारी किसी और को नहीं दी जाती।" : "PIN भूल गए? <a href=\"https://wa.me/919509553600?text=" + encodeURIComponent("जय माँ करणी, चिरजा साइट पर मेरा PIN भूल गया, नंबर: ") + "\">WhatsApp कीजिए</a> — पुरानी पसंद नए PIN के साथ वापस मिल जाएगी।") + '</p></form>';
      B.querySelectorAll("[data-at]").forEach(function (b) { b.onclick = function () { form(b.getAttribute("data-at")); }; });
      B.querySelector("[data-dikh]").onchange = function () { B.querySelector("[name=pin]").type = this.checked ? "text" : "password"; };
      B.querySelectorAll("[data-tp]").forEach(typePh); if (tab === "new") gaonJodo(B.querySelector("form"));
      B.querySelector("form").onsubmit = function (e) {
        e.preventDefault();
        var f = e.target, er = B.querySelector(".acerr"), go = B.querySelector(".acgo");
        var ph = nambar(f.phone.value), pin = nambar(f.pin.value), nm = tab === "new" ? f.name.value.trim().slice(0, 60) : "", vl = tab === "new" ? gaonSe(f) : "";
        if (!/^[6-9]\d{9}$/.test(ph)) { er.textContent = "सही 10 अंकों का मोबाइल नंबर लिखिए।"; return; }
        if (!/^\d{6}$/.test(pin)) { er.textContent = "PIN ठीक 6 अंकों का हो।"; return; }
        if (tab === "new") {
          if (!nm) { er.textContent = "शुभ नाम लिखिए।"; return; }
        }
        go.disabled = true; go.textContent = "⏳ कृपया रुकिए…"; er.textContent = "";
        fbReady(function (F) {
          var p = tab === "new" ? F.signup(ph, pin, { name: nm, village: vl }).catch(function (x) { // v158: नंबर पहले से जुड़ा हो और PIN वही हो तो सीधा अंदर; खाता बन गया पर ब्योरा न लिखा जा सका तो भी अंदर, ब्योरा अगली बार
            if (x && x.code === "auth/email-already-in-use") return F.login(ph, pin).catch(function (y) { throw y && /credential|password/.test(y.code) ? { code: "auth/email-already-in-use" } : y; }); if (x && /^auth\//.test(x.code || "")) throw x;
          }) : F.login(ph, pin);
          p.then(function () { return F.load(ph).catch(function () { return null; }); }).then(function (d) {
            d = d || { name: nm, village: vl }; accMerge(F, ph, d); ga(tab === "new" ? "sign_up" : "login", { method: "phone_pin" });
            welcome(B, { name: d.name, village: d.village, phone: ph }, function () { showMe(); });
          }).catch(function (x) { go.disabled = false; go.textContent = tab === "new" ? "खाता बनाएँ" : "खाता खोलें"; er.textContent = errMsg(x); });
        });
      };
    }
    function showMe() {
      var u = me(); if (!u) return form("in");
      var nf = favs().length, nv = vfavs().length;
      B.innerHTML = '<div class="wlc sm"><div class="wpad">पधारो सा 🙏</div><div class="wname">' + esc(u.name) + ' हुकुम</div><div class="wvil">' + (u.village ? "🏡 " + esc(u.village) : "") + '</div><div class="wph">📱 ' + mask(u.phone) + '</div></div>' +
        lipiPuchho() + '<a class="acrow" href="/khata/">❤️ मेरी पसंद <small>' + nv + ' वीडियो · ' + nf + ' पाठ</small><i>›</i></a>' +
        '<form class="acf ace"><label>शुभ नाम<input name="name" maxlength="60" value="' + esc(u.name || "") + '"></label>' + gaonKhana(u.village) + '<button class="acgo" type="submit">बदलाव सेव करें</button><div class="acerr"></div></form>' +
        '<div class="acbtns"><button type="button" data-ac="out">' + ic("exit") + ' बाहर निकलें</button><button type="button" data-ac="del" class="danger">' + ic("trash") + ' खाता मिटाएँ</button></div>';
      gaonJodo(B.querySelector(".ace"));
      B.querySelector(".ace").onsubmit = function (e) {
        e.preventDefault(); var f = e.target, er = B.querySelector(".acerr");
        if (!f.name.value.trim()) { er.textContent = "शुभ नाम लिखिए।"; return; }
        var d = { name: f.name.value.trim().slice(0, 60), village: gaonSe(f) };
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
    if (malikHai()) [].forEach.call(document.querySelectorAll(".hacc"), function (a) { a.classList.add("andar"); a.setAttribute("href", "/sankalankarta/"); a.setAttribute("aria-label", "एडमिन"); a.firstChild.innerHTML = "<b>वि</b>"; a.lastChild.textContent = "एडमिन"; }); // v179: एडमिन लॉगिन है तो यहीं से सीधे
    else [].forEach.call(document.querySelectorAll(".hacc"), function (a) { var u = me(), nm = u && (u.name || "").trim(); a.classList.toggle("andar", !!u); a.firstChild.innerHTML = u ? '<b>' + esc((nm.match(/^.[\u0900-\u0903\u093a-\u094c\u094e\u094f\u0a81-\u0a83\u0abe-\u0acc]*/) || ["✓"])[0]) + '</b>' : ic("user"); a.lastChild.textContent = u ? (nm.split(" ")[0] || "खाता").slice(0, 8) : "खाता"; });
    var wrap = document.querySelector("#pasand, #khata"); if (!wrap) return; // v180: मुख्य पेज पर खाता सिर्फ़ ऊपर की पट्टी में, दो जगह नहीं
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
    var u = me(), info = k.querySelector(".kinfo"); if (malikHai() && !k.querySelector(".kmal")) k.insertAdjacentHTML("afterbegin", '<a class="card srow kmal" href="/sankalankarta/"><span class="ax"><b>एडमिन लॉगिन चालू है</b><small>रिपोर्ट, खाते और पसंद यहाँ देखिए</small></span><i class="cv">›</i></a>');
    if (!info) { info = document.createElement("div"); info.className = "kinfo"; k.appendChild(info); }
    info.innerHTML = (u ? '<div class="kgrid"><button type="button" class="kb" data-acc="">' + ic("pen") + ' नाम / गाँव बदलें</button><a class="kb" href="#pasand">🎵 मेरी प्लेलिस्ट</a></div>'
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
      if (document.getElementById("acc") || document.getElementById("shs") || document.querySelector(".nudge")) return;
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
    var ck = +store.get("accchk", "0"); // v43: 6 घंटे में एक बार (और खाता/पसंद पेज पर हमेशा) — 400KB का Firebase कोड हर पेज पर नहीं
    if (u && !window.__kcAccChecked && (Date.now() - ck > 216e5 || /^\/(khata|pasand)\//.test(location.pathname))) { // लॉगिन बचा है तो चुपचाप मिलान
      window.__kcAccChecked = 1; store.set("accchk", String(Date.now()));
      setTimeout(function () { fbReady(function (F) { F.onUser(function (fu) {
        if (!fu) { setMe(null); return; }
        var ph = F.phoneOf(fu); if (!ph) return;
        F.load(ph).then(function (d) { if (d) accMerge(F, ph, d); else if (u.name) F.save(ph, { phone: ph, name: u.name.slice(0, 60), village: (u.village || "").slice(0, 80), created: new Date() }).catch(function () {}); if (last !== today) F.visit(ph).catch(function () {}); }).catch(function () {});
      }); }); }, 2500);
    }
  }
  /* ---------- 🔐 संकलनकर्ता रिपोर्ट (v38) — अलग Firebase instance, सिर्फ़ असली Google लॉगिन पर ---------- */
  function ownerReport(box, L) { // गाँव की सूची न उतरे तो भी रिपोर्ट
    var ho = 0; function b() { if (ho || !window.__kcAdmin) return; ho = 1; window.__kcAdmin({ ic: ic, copyText: copyText, ovOpen: ovOpen, ovShut: ovShut, esc: esc, toast: toast, getJ: getJ, fbReady: fbReady, errMsg: errMsg, store: store, saafGaon: saafGaon, gTodo: gTodo, gLikho: gLikho, dikhao: ownerReport })(box, L); }
    function g() { gaonLao(b); setTimeout(b, 6000); } if (window.__kcAdmin) return g();
    var o = document.createElement("script"); o.src = uv("/admin.js"); o.onload = g; o.onerror = function () { box.innerHTML = '<p class="acerr">नेट जाँचें</p>'; }; document.head.appendChild(o);
  }
  function ownerLoad(box, onNo) { // असली लॉगिन है तो रिपोर्ट, वरना onNo
    fbReady(function (F) { F.ownerUser(function (u) {
      if (!u) { store.set("kcowner", ""); return onNo && onNo(); }
      box.innerHTML = '<p class="intro">रिपोर्ट आ रही है…</p>';
      F.allUsers().then(function (L) { store.set("kcowner", "1"); ownerReport(box, L); }, function (x) { box.innerHTML = '<p class="acerr">' + errMsg(x) + '</p>'; });
    }); });
  }
  function malik() {
    var box = document.getElementById("malik"); if (!box) return;
    if (!window.KC_FB) { box.innerHTML = '<p class="intro">खाते अभी चालू नहीं (Firebase config बाकी)।</p>'; return; }
    function loginBox() {
      box.innerHTML = '<div class="pempty"><div style="font-size:40px">🔐</div><p><b>एडमिन लॉगिन</b><br>सिर्फ़ विक्रम चारण के Google ईमेल से खुलता है। आम खाते के लिए ऊपर “खाता” दबाइए।</p><button class="acgo" type="button" id="mlog">ईमेल (Google) से लॉगिन करें</button><div class="acerr"></div></div>';
      document.getElementById("mlog").onclick = function () {
        fbReady(function (F) { F.ownerLogin().then(function () { ownerLoad(box, loginBox); }, function (x) { box.querySelector(".acerr").textContent = (x && x.code === "owner/wrong" ? "यह ईमेल संकलनकर्ता का नहीं है।" : errMsg(x)) + " — यह पेज सिर्फ़ एडमिन के ईमेल से खुलता है।"; }); });
      };
    }
    box.innerHTML = '<p class="intro">जाँच हो रही है…</p>';
    ownerLoad(box, loginBox);
  }

  /* ---------- helpers ---------- */
  /* v221: रचना की छोटी-छोटी जानकारी, खोलने पर ही उतरती है (tools/jankari.py) */
  document.addEventListener("toggle", function (ev) {
    var d = ev.target, N = ["किस्से और मौके", "माँ और देवी", "कवि और सम्मान", "तारीख और जगह", "दूसरी रचनाएँ और पोथियाँ", "पाठ-भेद", "मूल पंक्ति और उसका अर्थ", "छपाई और पाठ की बात", "कठिन शब्द"];
    if (!d.open || !d.hasAttribute || !d.hasAttribute("data-jnk") || d._f) return; d._f = 1; var b = d.querySelector(".jnd"), k = d.getAttribute("data-k"); b.textContent = "खुल रहा है…";
    getJ("/jankari/" + d.getAttribute("data-jnk") + ".json").then(function (L) {
      if (k) L = L.filter(function (x) { return String(x[1]) === k; });
      b.innerHTML = N.map(function (n, i) {
        var G = L.filter(function (x) { return x[0] === i; }); if (!G.length) return "";
        return '<details class="jng"' + (L.length < 60 || i < 2 && G.length < 12 ? " open" : "") + "><summary>" + n + " <small>" + G.length + "</small></summary><ul>" + G.map(function (x) {
          var s = [x[5], x[7], x[6] ? "पन्ना " + x[6] : "", x[4]].filter(Boolean).join(" · ");
          return "<li>" + (x[2] ? "<b>" + esc(x[2]).replace(/ \/ /g, "<br>") + "</b>" : "") + (x[2] && x[3] ? (i === 8 ? " = " : "<br>") : "") + esc(x[3]) + (s ? "<small>" + esc(s) + "</small>" : "") + "</li>";
        }).join("") + "</ul></details>";
      }).join("");
    }).catch(function () { d._f = 0; b.textContent = "नेट जाँचकर फिर खोलें"; });
  }, true);
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function toast(m, act, fn) { // एक समय में एक ही सूचना; act = "वापस लाएँ" जैसा बटन
    var o = document.querySelector(".toast"), t = document.createElement("div"); if (o) o.remove();
    t.className = "toast" + (act ? " ta" : ""); t.setAttribute("role", "status"); t.textContent = m;
    if (act) { var b = document.createElement("button"); b.type = "button"; b.textContent = act; b.onclick = function () { t.remove(); fn(); }; t.appendChild(b); }
    document.body.appendChild(t); setTimeout(function () { t.remove(); }, act ? 5000 : Math.max(2200, m.length * 55));
  }
  /* ---------- नया संस्करण आते ही अपने आप नया (रीफ़्रेश की ज़रूरत नहीं) ---------- */
  var NEWV = false;
  function verDekho(reloadNow, j) {
    if (!j.v) return; VD0 = VD0 || j.d; // खुला पेज जिस दिन का है
    if (j.v !== VER || (CSSV && j.c && j.c !== CSSV) || (j.d && j.d !== VD0)) { NEWV = true; if (reloadNow) location.reload(); }
  }
  function checkVer(reloadNow) {
    if (!VER || !window.fetch) return;
    verLao(1).then(verDekho.bind(null, reloadNow));
  }
  setTimeout(function () { verLao().then(verDekho.bind(null, false)); }, 1500);
  setInterval(function () { if (live()) checkVer(false); }, 5 * 60 * 1000);
  docOn("visibilitychange", function () {
    if (document.visibilityState !== "visible") return;
    if (NEWV) location.reload(); else checkVer(true);
  });
  function goTo(u) { if (keepP()) softGo(u, true); else location.href = u; }
  function nav(u) { if (D && !document.querySelector("[data-sahitya],[data-home]") && /^\/(c\/\d+|chirja)\//.test(u)) go(u); else goTo(u); }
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

  var JAI = '<div class="jai">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</div><button class="lpb hindi noprint" type="button" aria-pressed="false" aria-label="पूरी साइट गुजराती लिपि में देखें"><i></i><b>ગુજરાતી</b></button>';
  var FOOT = '<div class="foot">संकलन एवं सेवा: <b>विक्रम चारण</b>, बाड़मेर (राजस्थान)<br><a class="fwa" href="https://wa.me/919509553600">💬 सुझाव / संपर्क: 9509553600</a> · <a href="/about/" data-go>परिचय</a></div>';

  /* ---------- 📲 ऐप की तरह सेव (PWA) ---------- */
  function standalone() { try { return matchMedia("(display-mode: standalone)").matches || navigator.standalone === true; } catch (e) { return false; } }
  // v64: इंस्टॉल का मौक़ा window.__kcDP में (पेज के <head> में ही पकड़ा जाता है; पेज बदलने पर खोता नहीं)
  function canInst() { if (!standalone() && store.get("inst", "") === "done") store.set("inst", ""); } // Chrome यह तभी भेजता है जब ऐप फ़ोन में न हो → हटाया गया ऐप, बटन लौटे
  winOn("beforeinstallprompt", function (e) { e.preventDefault(); window.__kcDP = e; canInst(); showInstall(); });
  function instDone() { store.set("inst", "done"); window.__kcDP = null; showInstall(); }
  winOn("appinstalled", function () { instDone(); toast("✓ ऐप फ़ोन में सेव हो गया"); });
  function showInstall() {
    if (window.__kcDP) canInst();
    if (standalone()) store.set("inst", "done");
    else if (!window.__kcIR && navigator.getInstalledRelatedApps) { window.__kcIR = 1; navigator.getInstalledRelatedApps().then(function (r) { if (r && r.length) instDone(); }).catch(function () {}); }
    var no = standalone() || store.get("inst", "") === "done", hide = no || Date.now() < +store.get("instx", "0"), bs = document.querySelectorAll(".inst");
    document.documentElement.classList.toggle("noinst", no);
    [].forEach.call(document.querySelectorAll(".instbtn"), function (b) { b.hidden = no; });
    [].forEach.call(document.querySelectorAll(".happ"), function (b) { b.lastChild.textContent = no ? "ऐप है ✓" : "ऐप सेव"; b.setAttribute("aria-label", no ? "ऐप फ़ोन में सेव है" : "ऐप के रूप में सेव करें"); });
    if (!no) yaad();
    if (bs.length) { if (hide) [].forEach.call(bs, function (b) { b.remove(); }); return; }
    if (hide) return;
    var art = document.querySelector("#flow article .xb"); if (!art) return; // बाकी पेजों पर सिर्फ़ चिरजा के बाद — पढ़ने के बीच नहीं
    var b = document.createElement("div"); b.className = "inst noprint";
    b.innerHTML = '<span class="ii">माँ</span><span class="it"><b>इसे ऐप की तरह सेव करें</b><small>फ़ोन में रहेगा · बिना नेट भी खुलेगा</small></span><button class="go1" type="button" data-inst>सेव करें</button><button class="ix" type="button" aria-label="बंद करें">✕</button>';
    art.appendChild(b);
  }
  /* v99: ऐप सेव की याद. पहली बार 25 सेकंड या दूसरा पेज; "अभी नहीं" पर 1, 3, फिर हर 7 दिन. गाना बजे, कोई खिड़की खुली हो, लिख रहे हों या जागरण में: नहीं */
  function vyast() { var A = window.__kcAU; return (A && !A.paused) || document.hidden || OV.length || document.querySelector("#acc,.sheet,.nudge,#jagran") || document.querySelector("iframe") || /^(INPUT|TEXTAREA)$/.test((document.activeElement || {}).tagName); }
  function yaad() {
    if (window.__kcYD || Date.now() < +store.get("yaad", "0")) return; window.__kcYD = 1;
    var pj = 0; try { pj = +(sessionStorage.getItem("pj") || 0) + 1; sessionStorage.setItem("pj", pj); } catch (e) {}
    var bar = 0; (function dekho(ms) { setTimeout(function () {
      if (!live() || standalone() || store.get("inst", "") === "done") return; if (vyast()) { if (++bar < 20) dekho(15000); return; }
      var n = +store.get("yaadn", "0"), w = document.createElement("div"); w.className = "nudge yaad noprint"; w.setAttribute("role", "dialog"); w.setAttribute("aria-label", "ऐप सेव करें");
      w.innerHTML = '<img src="/icon-192.png" alt="" width="52" height="52"><span><b>इसे फ़ोन में ऐप बनाकर रखिए</b><small>अगली बार नाम ढूँढना नहीं पड़ेगा, एक टैप में माँ की चिरजाएँ। बिना नेट भी खुलेगा।</small></span><div><button type="button" class="ny">ऐप सेव करें</button><button type="button" class="nn">अभी नहीं</button></div>';
      store.set("yaad", String(Date.now() + [1, 3, 7][Math.min(2, n)] * 864e5)); store.set("yaadn", String(n + 1)); document.body.appendChild(w); ga("app_yaad", { baar: n + 1 });
      w.querySelector(".ny").onclick = function () { w.remove(); doInstall(); }; w.querySelector(".nn").onclick = function () { w.remove(); };
    }, ms); })(pj > 1 ? 6000 : 25000);
  }
  function doInstall(k) { // पेज अभी-अभी खुला हो तो Chrome का मौक़ा आने तक 2 सेकंड रुको, फिर कदम
    if (!window.__kcDP && "onbeforeinstallprompt" in window && (k || performance.now() < 6000) && (k || 0) < 10) { setTimeout(function () { doInstall((k || 0) + 1); }, 200); return; }
    swChalu(); if (document.querySelector(".isteps")) return;
    var dp = window.__kcDP; if (dp) { window.__kcDP = null; dp.prompt(); dp.userChoice.then(function (r) { if (r.outcome === "accepted") instDone(); }); return; }
    var ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua), inapp = /WhatsApp|FBAN|FBAV|Instagram|Line\/|; wv\)/.test(ua), steps;
    if (inapp) steps = ["यह पेज अभी WhatsApp या किसी ऐप के अंदर खुला है।", "ऊपर दाएँ <b>⋮</b> दबाएँ → <b>Chrome में खोलें</b> (iPhone पर <b>Safari में खोलें</b>)।", "फिर वहाँ फिर से <b>सेव करें</b> दबाएँ।"];
    else if (ios) steps = ["नीचे बीच में <b>शेयर ⬆</b> बटन दबाएँ।", "सूची में <b>होम स्क्रीन पर जोड़ें</b> (Add to Home Screen) चुनें।", "ऊपर <b>जोड़ें</b> दबाएँ — फ़ोन में ‘चिरजाएँ’ ऐप आ जाएगा।"];
    else steps = ["ऊपर दाएँ Chrome का <b>⋮</b> मेन्यू दबाएँ।", "<b>ऐप इंस्टॉल करें</b> या <b>होम स्क्रीन में जोड़ें</b> चुनें।", "<b>इंस्टॉल / जोड़ें</b> दबाएँ — फ़ोन में ‘चिरजाएँ’ ऐप आ जाएगा।"];
    var sh = document.createElement("div"); sh.className = "sheet";
    var kr = inapp && /Android/.test(ua) ? '<a class="btn krm" href="intent://' + location.host + location.pathname + '#Intent;scheme=https;package=com.android.chrome;end">Chrome में खोलें</a>' : ""; // WhatsApp के अंदर से सीधे Chrome
    sh.innerHTML = '<button class="sx" aria-label="बंद करें">✕</button><b>📲 फ़ोन में ऐप की तरह सेव करें</b>' + kr + '<ol class="isteps">' + steps.map(function (x) { return "<li>" + x + "</li>"; }).join("") + '</ol>' + (inapp ? "" : '<button class="btn sm isdone" type="button">✓ मैंने सेव कर लिया</button>');
    document.body.appendChild(sh);
    function shut() { sh.remove(); ovShut(shut); } ovOpen(shut);
    sh.onclick = function (e) { if (e.target.closest(".isdone")) { instDone(); shut(); } else if (e.target.closest(".sx")) shut(); };
  }
  docOn("click", function (e) {
    if (!e.target.closest) return;
    if (e.target.closest("[data-app]")) { e.preventDefault(); if (document.documentElement.classList.contains("noinst")) toast(standalone() ? "आप ऐप में ही हैं" : "ऐप फ़ोन में सेव है, होम स्क्रीन पर ‘चिरजाएँ’ देखिए"); else doInstall(); return; }
    if (e.target.closest(".hacc") && window.KC_FB) { e.preventDefault(); openAcc(); return; }
    if (e.target.closest("[data-inst],.instbtn")) { e.preventDefault(); doInstall(); return; }
    if (e.target.closest(".inst .ix")) { store.set("instx", String(Date.now() + 30 * 864e5)); var b = document.querySelector(".inst"); if (b) b.remove(); }
  });

  /* ---------- मुख पेज: पहले से बना है, सिर्फ़ नंबर-डिब्बा और आज की चिरजा ---------- */
  function landing() {
    var f = document.getElementById("nf"), cont = document.getElementById("cont"), max = __N__, K = jari(), lc = null, ls = null, h = "";
    try { lc = JSON.parse(store.get("lastc", "null")); ls = JSON.parse(store.get("lasts", "null")); } catch (e) {}
    var pr = function (x) { return '<i class="pr0"><i style="width:' + Math.round(x.t / x.d * 100) + '%"></i></i>'; };
    if (K.sp && KSPH[K.sp.n]) h += '<a class="jari" href="/c/' + K.sp.n + '/" data-sp="' + K.sp.n + '" data-v="' + esc(K.sp.v) + '" data-t0="' + K.sp.t + '"><i class="pb">' + ic("play") + '</i><span><small>यहीं से आगे सुनें · ' + fmtT(K.sp.t) + ' / ' + fmtT(K.sp.d) + '</small><b>' + esc(K.sp.m) + '</b>' + pr(K.sp) + '</span></a>';
    var rd = ls && (!lc || (ls.w || 0) > (lc.w || 0)) ? ls : lc;
    if (rd && !(K.sp && rd.u === "/c/" + K.sp.n + "/")) h += '<a class="jari" href="' + esc(rd.u) + '"><i class="n">' + ic("book") + '</i><span><small>पढ़ना जारी रखें</small><b>' + esc(rd.t) + '</b></span></a>';
    if (cont) cont.innerHTML = h;
    [].forEach.call(document.querySelectorAll("[data-pr]"), function (s) { var x = K[s.getAttribute("data-pr")]; if (!x) return; s.textContent = "छंद " + x.c + " से आगे"; s.closest(".po").insertAdjacentHTML("beforeend", pr(x)); });
    if (f) f.onsubmit = function (e) {
      e.preventDefault(); var n = parseInt(document.getElementById("ni").value, 10);
      if (n >= 1 && n <= max) goTo("/c/" + n + "/"); else toast("1 से " + max + " तक नंबर डालें");
    };
  }
  /* v42: मुख्य पेज की चलती फ़ोटो + नंबर-डिब्बे का उदाहरण */
  function homeShow() {
    var sh = document.getElementById("show"), ni = document.getElementById("ni"), sp = document.getElementById("steps");
    if (sp && ni && !sp._d) { sp._d = 1; // "नंबर क्यों": तीनों कदम और डिब्बे का उदाहरण साथ-साथ
      var ex = ["1–__N__", "1–__N__", "जैसे 2", "जैसे 23", "जैसे 23", "जैसे 23"], k = 0, sv = false, base = ni.placeholder;
      seen(sp, function (v) { sv = v; });
      var iv2 = setInterval(function () {
        if (!live() || !document.body.contains(ni)) { clearInterval(iv2); return; }
        if (document.hidden || !sv) return; k = (k + 1) % ex.length; ni.placeholder = document.activeElement === ni ? base : ex[k];
        if (!(k % 2)) [].forEach.call(sp.children, function (x, i) { x.classList.toggle("on", i === k / 2); });
      }, 1000);
    }
    if (!sh || sh._d) return; sh._d = 1;
    var w = sh.querySelector(".shw"), S = [].slice.call(w.children), dt = [].slice.call(sh.querySelectorAll(".dots i")), pb = sh.querySelector(".shp"), cur = 0, hold = 0, vis = true, stop = store.get("shp", "0") === "1";
    try { if (matchMedia("(prefers-reduced-motion: reduce)").matches) stop = true; } catch (e) {}
    var utri = {}, nayi = 0; try { utri = JSON.parse(store.get("shl", "{}")) || {}; } catch (e) {} // v74: जो तस्वीरें इस फ़ोन में पहले उतर चुकीं
    function src(i) { return S[(i + S.length) % S.length].querySelector("img").getAttribute("data-src"); }
    function load(i) { var u = src(i), im; if (!u) return; im = S[(i + S.length) % S.length].querySelector("img"); chitrLao(im, u); im.removeAttribute("data-src"); if (!utri[u]) { utri[u] = 1; nayi++; store.set("shl", JSON.stringify(utri)); } }
    function agli() { for (var j = 1; j < S.length; j++) { var i = (cur + j) % S.length, u = src(i); if (!u || utri[u] || nayi < 2) return i; } return cur; } // अपने-आप एक बार में दो ही नई उतरें, बाकी अगली बार; उँगली से खिसकाओ तो सब
    function mark() { var i = Math.round(w.scrollLeft / (w.clientWidth || 1)); if (i === cur || !S[i]) return; load(i); if (Date.now() < hold) load(i + 1); S[cur].classList.remove("on"); dt[cur].classList.remove("on"); cur = i; S[cur].classList.add("on"); dt[cur].classList.add("on"); }
    function pz() { sh.classList.toggle("off", stop || !vis); if (pb) { pb.innerHTML = ic(stop ? "play" : "pause"); pb.setAttribute("aria-pressed", stop ? "true" : "false"); } }
    var raf = 0; w.addEventListener("scroll", function () { if (!raf) raf = requestAnimationFrame(function () { raf = 0; mark(); }); }, { passive: true });
    ["touchstart", "pointerdown", "wheel", "focusin"].forEach(function (t) { w.addEventListener(t, function () { hold = Date.now() + 9000; load(cur + 1); load(cur - 1); }, { passive: true }); });
    if (pb) pb.onclick = function () { stop = !stop; store.set("shp", stop ? "1" : "0"); pz(); };
    seen(sh, function (v) { vis = v; pz(); }); pz();
    if (S.length < 2) return;
    setTimeout(function () { if (vis && !stop && !document.hidden) load(agli()); }, 3400); // एक झलक देखकर जाने वाले पर दूसरी तस्वीर ख़र्च नहीं
    var iv = setInterval(function () {
      if (!live() || !document.body.contains(sh)) { clearInterval(iv); return; }
      if (stop || !vis || document.hidden || Date.now() < hold || document.documentElement.classList.contains("bw")) return;
      var n = agli(); if (n === cur) return; load(n);
      w.scrollTo({ left: n * w.clientWidth, behavior: n === cur + 1 ? "smooth" : "auto" });
    }, 4500);
  }
  function duurKi() { // v74: मुख्य पेज के नीचे वाले चित्र तब उतरें जब आदमी उनके पास पहुँचे (build.py data-lz)
    var L = document.querySelectorAll("img[data-lz]"); if (!L.length) return;
    function do_(im) { var u = im.getAttribute("data-lz"); if (u) { chitrLao(im, u); im.removeAttribute("data-lz"); } }
    if (!window.IntersectionObserver) { [].forEach.call(L, do_); return; }
    var O = new IntersectionObserver(function (X) { X.forEach(function (x) { if (x.isIntersecting) { do_(x.target); O.unobserve(x.target); } }); }, { rootMargin: "700px 300px" }); [].forEach.call(L, function (im) { O.observe(im); });
  }
  function markTab() {
    setTimeout(homeShow, 0); setTimeout(duurKi, 0);
    navTrack();
    setTimeout(homeBits, 0); setTimeout(decorShr, 0); setTimeout(taalMode, 0); setTimeout(accBoot, 0); setTimeout(malik, 0);
    var p = location.pathname, k = p === "/" ? "/" : /^\/(chirja|c|mata)\//.test(p) ? "/chirja/" : /^\/special\//.test(p) ? "/special/" : /^\/(sahitya|kosh|vishay|samaj)\//.test(p) ? "/sahitya/" : /^\/kalakar\//.test(p) ? "/kalakar/" : "";
    [].forEach.call(document.querySelectorAll(".tabbar a"), function (a) { var on = a.getAttribute("data-tab") === k; a.classList.toggle("on", on); if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
  }

  /* ---------- चिरजा सूची /chirja/ ---------- */
  function inTag(c) { return st.tag === "★" ? !!c.sy : c.tags.indexOf(st.tag) >= 0; }
  function chirjaList() {
    stopReader();
    var qs = new URLSearchParams(location.search), had = document.getElementById("res"), n0 = +qs.get("n");
    st.tag = qs.get("d") || "";
    if (n0 >= 1 && n0 <= __N__) { location.replace("/c/" + n0 + "/"); return; }
    if (st.tag || !had) document.title = (st.tag === "★" ? "★ स्पेशल चिरजाएँ" : st.tag ? dn(st.tag) + " की चिरजाएँ" : "सभी __N__ चिरजाएँ") + " | करणी माँ की चिरजाएँ";
    if (!had) { // दूसरी चिरजा से लौटे: build.py के SBAR जैसा ही रूप
      var tg = tagsOf(), keys = "क ख ग घ च छ ज झ ट ठ ड ढ त थ द ध न प फ ब भ म य र ल स ह अ इ उ ए ओ".split(" ");
      app.innerHTML =
        hdr('href="/" aria-label="मुख्य"', "चिरजाएँ") +
        '<div class="sbar"><div class="srch"><span class="si">' + ic("search") + '</span><input id="q" type="search" enterkeyhint="go" autocomplete="off" placeholder="नंबर, शब्द, पहले अक्षर या karni" aria-label="चिरजा खोजें">' +
        '</div>' +
        '<div class="kp" id="kp">' + keys.map(function (k) { return '<button type="button" data-k="' + k + '">' + k + '</button>'; }).join("") +
        '<button type="button" class="w" data-k=" ">खाली</button><button type="button" class="w" data-k="⌫">⌫ मिटाएँ</button></div>' +
        '<div class="chips" id="chips"><button class="chip kpbc" id="kpb" type="button" aria-label="पहले अक्षर से खोजें">क ख</button><button class="chip on" type="button" data-t="">सभी <small>' + D.length + '</small></button>' + (KSP.length ? '<button class="chip spc" type="button" data-t="★">★ स्पेशल <small>' + KSP.length + '</small></button>' : "") + tg.map(function (t) { return '<button class="chip" type="button" data-t="' + t + '">' + dn(t) + ' <small>' + D.filter(function (c) { return c.tags.indexOf(t) >= 0; }).length + '</small></button>'; }).join("") + '</div></div>' +
        '<div class="wrap"><div id="mtop"></div><ul class="list card" id="res"></ul><div id="kdevi"></div>' +
        FOOT + '</div>';
    }
    [].forEach.call(document.getElementById("chips").children, function (b) { b.classList.toggle("on", b.getAttribute("data-t") === st.tag); });
    var q = document.getElementById("q"); if (st.q && !q.value) q.value = st.q; else st.q = q.value;
    q.onkeydown = function (e) { if (e.key === "Enter") { var n = parseInt(q.value, 10); if (/^\s*\d+\s*$/.test(q.value) && n >= 1 && n <= __N__) nav("/c/" + n + "/"); else q.blur(); } };
    q.oninput = function () { st.q = q.value; DP().then(list, function () { toast("नेट जाँचें"); }); };
    document.getElementById("kpb").onclick = function () { var on = document.getElementById("kp").classList.toggle("on"); if (!on && q.value) { q.value = st.q = ""; DP().then(list, function () {}); } };
    document.getElementById("kp").onclick = function (e) {
      var k = e.target.getAttribute("data-k"); if (!k) return;
      if (k === "⌫") q.value = q.value.replace(/\s*\S$/, "");
      else if (k === " ") q.value += " ";
      else q.value = (q.value && !/\s$/.test(q.value) ? q.value + " " : q.value) + k;
      st.q = q.value; DP().then(list, function () {});
    };
    document.getElementById("chips").onclick = function (e) {
      var tb = e.target.closest("[data-t]"), t = tb && tb.getAttribute("data-t"); if (!tb) return;
      st.tag = t; history.replaceState({}, "", "/chirja/" + (t ? "?d=" + encodeURIComponent(t) : "")); navHere(); [].forEach.call(this.children, function (b) { b.classList.toggle("on", b.getAttribute("data-t") === t); }); DP().then(function () { list(); kdevi(); }, function () { toast("नेट जाँचें"); });
    };
    if (!had || st.tag || st.q) DP().then(function () { list(); kdevi(); }, function () {});
  }
  function list() {
    var ul = document.getElementById("res"); if (!ul) return;
    var q = st.q.trim(), h = "";
    if (/^\d+$/.test(q)) {
      var n = +q;
      h = n >= 1 && n <= D.length ? row(D[n - 1], "", "/c/" + n + "/") : '<li class="empty">इस नंबर की चिरजा नहीं है।</li>';
    } else if (q) {
      h = search(q).map(function (x) { return row(x.c, rk(x.t) === rk(x.c.t) ? "" : x.t, "/c/" + x.c.n + "/?l=" + x.si + "-" + x.li); }).join("") || '<li class="empty">चिरजाओं में नहीं मिला। कम अक्षर लिखकर देखें, या <button type="button" class="lk" id="q2all">पूरी साइट में खोजें</button></li>';
    } else {
      h = D.filter(function (c) { return !st.tag || inTag(c); }).map(function (c) { return row(c, "", "/c/" + c.n + "/"); }).join("");
    }
    ul.innerHTML = h; var qa = document.getElementById("q2all"); if (qa) qa.onclick = function () { openSearch(q); };
  }
  function kav(k, v, c) { // गायक की गोल तस्वीर — build.py gk() जैसी
    return KAVX[k] ? '<span class="' + c + ' kt0"><img src="https://i.ytimg.com/vi/' + KAVX[k][0] + '/hqdefault.jpg" style="' + KAVX[k][1] + '" alt="" width="480" height="360" loading="lazy" decoding="async"></span>' : '<img class="' + c + '" src="https://i.ytimg.com/vi/' + v + '/mqdefault.jpg" alt="" loading="lazy" decoding="async">';
  }
  function cth(c) { // चिरजा की छोटी तस्वीर: दबाओ तो बजे — build.py cth() जैसी
    var im = function (v) { return '<img src="https://i.ytimg.com/vi/' + v + '/mqdefault.jpg" alt="" loading="lazy" width="320" height="180"><i class="pb">' + ic("play") + '</i>'; }, r = (c.yv || [])[0];
    if (c.sy) return '<button class="cth sp noprint" type="button" data-sp="' + c.n + '" data-v="' + c.sy.v[0][0] + '" data-k="' + c.sy.v[0][2] + '" data-a="' + esc(c.sy.v[0][1]) + '" aria-label="चिरजा ' + c.n + ' सुनें, पंक्ति साथ चलेगी">' + im(c.sy.v[0][0]) + '</button>';
    return r ? '<button class="yt bj cth noprint" type="button" data-v="' + r[0] + '" data-n="' + c.n + '" data-k="' + r[1] + '" data-a="' + esc(r[2]) + '" data-t="' + esc(r[4]) + '"' + (r[7] ? ' data-s="' + r[7] + '"' : "") + ' aria-label="चिरजा ' + c.n + ' सुनें">' + im(r[0]) + '</button>' : "";
  }
  function crow(c, x, href, hit) { return '<li class="cr"><a href="' + (href || "/c/" + c.n + "/") + '" data-go><span class="n">' + c.n + '</span><span><span class="t">' + esc(c.t) + '</span>' + (hit ? '<span class="hit">' + esc(hit) + '</span>' : x ? '<span class="tags">' + x + '</span>' : "") + '</span></a>' + cth(c) + '</li>'; }
  function nvid(c) { return c.yv && c.yv.length ? c.yv.length + " वीडियो" : ""; }
  function row(c, hit, href) { return crow(c, c.tags.map(dn).concat(nvid(c) || []).join(" · "), href, hit); }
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
    pos.innerHTML = '<button class="rt" hidden></button><div class="pp"><span class="pl"></span><i class="bar"><i></i></i><button class="as" type="button" aria-label="अपने आप चलाएँ">' + ic("play") + '</button></div>';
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
      if (busy || dead || document.documentElement.classList.contains("safull")) return;
      var y = window.scrollY, H = document.documentElement.scrollHeight, vh = window.innerHeight;
      if (hi < o.keys.length - 1 && y + vh > H - vh * 1.3) { add(hi + 1, false); return; }
      if (userScrolled && lo > 0 && y < vh * 0.7) { add(lo - 1, true); return; }
      if (auto && hi === o.keys.length - 1 && y + vh >= H - 2) as.onclick();
    }
    function current() {
      if (dead || document.documentElement.classList.contains("safull")) return; // बंद हो चुकी धारा पता न बदले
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
      if (Math.abs(cur - anchor) >= 2) { rt.hidden = false; rt.innerHTML = ic("undo") + ' आप <b>' + esc(o.text(anchor)) + '</b> पढ़ रहे थे · <u>वापस जाएँ</u>'; }
      else rt.hidden = true;
    }
    function onScroll() { if (raf) return; raf = requestAnimationFrame(function () { raf = 0; if (dead) return; if (window.scrollY > 30) userScrolled = true; current(); check(); }); }
    self.go = function (i) {
      var el = box.querySelector('[data-i="' + i + '"]');
      if (el) { anchor = i; rt.hidden = true; window.scrollTo({ top: el.getBoundingClientRect().top + window.scrollY - topH() - 6, behavior: "smooth" }); }
    };
    rt.onclick = function () { self.go(anchor); };
    as.onclick = function () {
      if (auto) { clearInterval(auto); auto = null; as.innerHTML = ic("play"); as.classList.remove("on"); as.setAttribute("aria-label", "अपने आप चलाएँ"); return; }
      as.innerHTML = ic("pause"); as.classList.add("on"); as.setAttribute("aria-label", "रोकें");
      auto = setInterval(function () { window.scrollBy(0, 1); }, Math.max(28, 75 - (fs - 21) * 3));
    };
    var idT = null; // v43: रुकते ही पट्टी सिमटकर सिर्फ़ ▶ रह जाए, बोल न ढके
    function wakeP() { if (auto && pos.classList.contains("idle")) return; pos.classList.remove("idle"); clearTimeout(idT); idT = setTimeout(function () { pos.classList.add("idle"); }, 2200); }
    var off = winOn("scroll", function () { onScroll(); wakeP(); }, { passive: true }); wakeP();
    self.stop = function () { dead = true; off(); clearInterval(auto); clearTimeout(dwellT); clearTimeout(idT); pos.remove(); };
    if (o.initialEl) { mark(o.initialEl, o.start); setTimeout(function () { current(); check(); o.ready && o.ready(); }, 30); }
    else add(o.start, false).then(function () { current(); o.ready && o.ready(); });
    return self;
  }

  /* ---------- चिरजा: एक लेख ---------- */
  function terOf(c) { for (var i = 0; i < c.s.length; i++) if (c.s[i].k === "टेर") return c.s[i]; return null; }
  /* ---------- ज्ञान-कोश से देवी-वार रचनाएँ (kosh-rel.json) ---------- */
  var RELP = null;
  function rel() { RELP = RELP || getJ("/kosh-rel.json").catch(function () { return null; }); return RELP; }
  var VIC = { "चिरजा": "🪔", "गीत": "🎶", "छंद": "📿", "दोहे": "✒️", "कवित्त-सवैया": "📜", "काव्य": "🌼", "कविता": "🖋️", "ग़ज़ल": "🎼", "बात": "🗣️", "लेख": "📰", "जीवनी": "👤", "वीडियो": "▶️", "ग्रंथ-सूची": "📚" };
  function ytB(v) { return '<button class="yt bj" data-v="' + v[0] + '" data-n="" data-k="" data-a="' + esc(v[1] || "वीडियो") + '" data-t="' + esc(v[1]) + '" type="button" aria-label="वीडियो: ' + esc(v[1]) + '"><img src="https://i.ytimg.com/vi/' + v[0] + '/mqdefault.jpg" alt="" loading="lazy" width="320" height="180"><span class="pl">▶</span><b>' + esc(v[1]) + '</b></button>'; }
  function kRow(r) { // [शीर्षक, कवि, विधा, 0, वीडियो?, हमारा पेज]
    return '<li class="kr"><a href="' + esc(r[5]) + '"><span class="n">' + (VIC[r[2]] || "📄") + '</span><span><span class="t">' + esc(r[0]) + '</span><span class="tags">' + esc([r[2], r[1]].filter(Boolean).join(" · ")) + (r[4] ? " · " + ic("play") : "") + '</span></span><i class="cv">›</i></a><button class="fv" type="button" aria-label="पसंद">♡</button></li>';
  }
  function koshMore(c) {
    var t = c.tags[0]; return '<details class="kdet noprint" data-d="' + t + '"><summary>' + ic("books") + ' ' + dn(t) + ' की और रचनाएँ <small>ज्ञान-कोश से</small></summary></details>';
  }
  function fillRel(box) {
    if (box._f) return; box._f = 1; var w = document.createElement("div"); w.innerHTML = '<p class="ush2">आ रहा है…</p>'; box.appendChild(w);
    rel().then(function (R) {
      var t = box.getAttribute("data-d"), g = R && R[t];
      if (!g || !g.c) { w.innerHTML = '<p class="ush2">' + (R ? "अभी कुछ नहीं जुड़ा।" : "इसके लिए नेट चाहिए।") + '</p>'; if (!R) { box._f = 0; RELP = null; } return; }
      w.innerHTML = '<ul class="list klist">' + g.r.slice(0, 6).map(kRow).join("") + '</ul>' + (g.v.length ? '<div class="ytg">' + g.v.slice(0, 4).map(ytB).join("") + '</div>' : "") +
        '<a class="kmore" href="/chirja/?d=' + encodeURIComponent(t) + '#kdevi">सभी ' + g.c + ' रचनाएँ देखें ›</a>';
      paintFav(w);
    });
  }
  docOn("toggle", function (e) { // खुलने वाले खाने: खोलते ही भरें
    var d = e.target; if (!d.open || !d.classList) return;
    if (d.classList.contains("kdx")) { dil(d); paintFav(d); }
    if (d.classList.contains("kdet") && d.getAttribute("data-d")) fillRel(d);
    if (d.classList.contains("xtra")) { var b = d.querySelector(".xb"), a = d.closest("article"); if (b && !b.firstChild && a) DP().then(function () { var n = +a.getAttribute("data-n"); b.innerHTML = xtraHTML(D[n - 1], n); paintFav(b); }); }
  }, true);
  var MATAP = null;
  function mataLink(t) {
    MATAP = MATAP || getJ("/mata.json").catch(function () { return {}; });
    return MATAP.then(function (M) { var m = M && M[t]; return m ? '<a class="card srow" href="/mata/' + m[0] + '/"><span class="n">🎵</span><span class="ax"><b>' + dn(t) + ' का पूरा पेज</b><small>' + m[1] + ' वीडियो · कलाकार · साहित्य</small></span><i class="cv">›</i></a>' : ""; });
  }
  function kdevi() {
    var box = document.getElementById("kdevi"); if (!box) return;
    var t = st.tag, mt = document.getElementById("mtop"); box.innerHTML = ""; if (mt) mt.innerHTML = "";
    if (!t || !box) return;
    Promise.all([rel(), mataLink(t)]).then(function (X) { var R = X[0], ml = X[1];
      var g = R && R[t]; if (st.tag !== t) return; if (mt) mt.innerHTML = ml; if (!g || !g.c) return;
      var by = {}, order = ["चिरजा", "गीत", "छंद", "दोहे", "कवित्त-सवैया", "काव्य", "कविता", "ग़ज़ल", "बात", "लेख", "जीवनी", "वीडियो", "ग्रंथ-सूची", "अन्य"];
      g.r.forEach(function (r) { (by[r[2]] = by[r[2]] || []).push(r); });
      box.innerHTML = '<h2 class="sec kdh">📚 ' + dn(t) + ' — ज्ञान-कोश से <small class="cnt">' + g.c + ' रचनाएँ</small></h2>' +
        (g.v.length ? '<div class="box"><b>▶ वीडियो</b><div class="ytg">' + g.v.map(ytB).join("") + '</div></div>' : "") +
        order.filter(function (v) { return by[v]; }).map(function (v) { return '<div class="box kgrp"><b>' + (VIC[v] || "📄") + " " + v + ' <small class="cnt">' + by[v].length + '</small></b><ul class="list klist">' + by[v].map(kRow).join("") + '</ul></div>'; }).join("");
      paintFav(box);
      if (location.hash === "#kdevi") setTimeout(function () { box.scrollIntoView(); }, 50);
    });
  }
  /* ---------- 🎵 चिरजा: कलाकारों की आवाज़ में, पाठ साथ-साथ ---------- */
  function vfmt(x) { return x >= 1e7 ? (+(x / 1e7).toFixed(1)) + " करोड़" : x >= 100000 ? (+(x / 100000).toFixed(1)) + " लाख" : x >= 1000 ? Math.floor(x / 1000) + " हज़ार" : String(x); }
  function bjCard(v, n, sy) {
    return '<button class="yt bj" type="button" data-v="' + v[0] + '" data-n="' + n + '" data-k="' + v[1] + '" data-a="' + esc(v[2]) + '" data-t="' + esc(v[4]) + '"' + (v[7] ? ' data-s="' + v[7] + '"' : "") + ' aria-label="' + esc(v[2]) + ' की आवाज़ में सुनें">' +
      '<img src="https://i.ytimg.com/vi/' + v[0] + '/mqdefault.jpg" alt="" loading="lazy" width="320" height="180"><span class="pl">▶</span>' + (sy ? '<i class="syb">★</i>' : "") + '<b>' + esc(v[2]) + '</b><small>' + (v[5] ? vfmt(v[5]) + " बार सुना गया" : esc(v[3])) + '</small></button>';
  }
  var MSL = { "करणी": "karni", "आवड़": "aavad", "हिंगलाज": "hinglaj", "राजल": "rajal", "देवल": "deval", "बायण": "bayan", "इंद्र बाईसा": "indra-baisa", "माताजी": "mataji", "चंदू": "chandu", "सैणी": "saini", "चाळकनेची": "chalkanechi" };
  function turl(t) { return MSL[t] ? "/mata/" + MSL[t] + "/" : "/chirja/?d=" + encodeURIComponent(t); }
  function bhajanRow(c, n) {
    if (!c.yv || !c.yv.length) return "";
    var main = c.yv.filter(function (v) { return v[6] !== "अन्य"; }), oth = c.yv.filter(function (v) { return v[6] === "अन्य"; });
    return '<div class="bhj noprint" id="bhj' + n + '"><div class="bhh">🎵 सुनें — ' + c.yv.length + ' वीडियो <small>टैप करें, वीडियो चलता रहेगा, पाठ साथ पढ़ें</small></div><div class="bjr">' +
      main.map(function (v) { return bjCard(v, n); }).join("") + '</div>' +
      (oth.length ? '<details class="bjo"><summary>🎤 अन्य कलाकार (' + oth.length + ')</summary><div class="bjr">' + oth.map(function (v) { return bjCard(v, n); }).join("") + '</div></details>' : "") + '</div>';
  }
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest("button.more[data-more]"); if (!b) return;
    var np = +(b.getAttribute("data-np") || 0);
    if (np) { // v39: टुकड़ों वाली सूची — हर दबाने पर अगला टुकड़ा (48 वीडियो)
      if (b.disabled) return;
      var pi = +(b.getAttribute("data-i") || 0), left = +b.getAttribute("data-left");
      b.disabled = true; b.textContent = "…";
      return getJ(b.getAttribute("data-more") + pi + ".json").then(function (L) {
        b.previousElementSibling.insertAdjacentHTML("beforeend", L.join("")); left -= L.length; b.disabled = false;
        b.setAttribute("data-i", pi + 1); b.setAttribute("data-left", left);
        if (pi + 1 >= np || left <= 0) b.remove(); else b.textContent = "▼ और " + left + " वीडियो दिखाएँ";
      }, function () { b.disabled = false; b.textContent = "नेट जाँचकर फिर दबाएँ"; });
    }
    var put = function (L) { var g = b.previousElementSibling, i = +(b.getAttribute("data-i") || 0), n = Math.min(i + 36, L.length);
      g.insertAdjacentHTML("beforeend", L.slice(i, n).join("")); b.setAttribute("data-i", n);
      if (n >= L.length) b.remove(); else b.textContent = "और " + (L.length - n) + " वीडियो दिखाएँ"; };
    if (b._L) return put(b._L);
    b.textContent = "…"; getJ(b.getAttribute("data-more")).then(function (L) { b._L = L; put(L); }, function () { b.textContent = "नेट जाँचकर फिर दबाएँ"; });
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
  /* v97: पूरे ग्रंथ वाले पेज पर सारे अर्थ एक साथ. हरिरस और देवियांण (रोज़ का पाठ) में छिपे, बाकी में दिखते हैं */
  var AJ = null;
  function applyArtJ() {
    var b = document.querySelector("[data-artj]"); if (!b) return; var on = arVal(b) !== "0"; arRang();
    [].forEach.call(document.querySelectorAll(".rca"), function (x) { x.remove(); }); [].forEach.call(document.querySelectorAll("a.rcn.on"), function (x) { x.classList.remove("on"); });
    if (!on) return;
    var u = b.getAttribute("data-artj"); if (!AJ || AJ.u !== u) AJ = { u: u, p: fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }) };
    return AJ.p.then(function (J) {
      [].forEach.call(document.querySelectorAll(".rc"), function (rc) {
        var a = rc.querySelector("a.rcn"), h = a && J[a.getAttribute("href")], nx = rc.nextElementSibling; if (!h || nx && nx.classList.contains("rca")) return;
        var d = document.createElement("div"); d.className = "rca"; d.innerHTML = h; rc.parentNode.insertBefore(d, nx); a.classList.add("on");
      });
    }).catch(function () { AJ = null; toast("अर्थ नहीं खुले, इंटरनेट देखकर फिर दबाइए"); });
  }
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
  function keepP() { return document.getElementById("mini") || document.getElementById("amini") || document.getElementById("samini"); }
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
    if (pb && pb._p !== A.paused) { pb._p = A.paused; pb.innerHTML = ic(A.paused ? "play" : "pause"); pb.setAttribute("aria-label", A.paused ? "चलाएँ" : "रोकें"); }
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
    closeSa();
    var mi = document.getElementById("mini"); if (mi) { mi.remove(); document.documentElement.classList.remove("mpopen"); }
    var src = b.getAttribute("data-src"), A = window.__kcAU;
    ga("audio_play", { item_id: b.getAttribute("data-u"), title: b.getAttribute("data-ti") });
    if (!A || A.__src !== src) {
      if (A) A.pause();
      var gh = ghHai(); A = new Audio(gh ? PGH + src : src); A.preload = "auto"; A.__src = src; A.__do = gh ? src : PGH && PGH + src; window.__kcAU = A; // v74: एक जगह न खुले तो दूसरी से
      ["timeupdate", "play", "pause", "loadedmetadata", "seeked"].forEach(function (ev) { A.addEventListener(ev, function () { audPaint(A); }); });
      A.addEventListener("ended", function () { audPaint(A); toast("🙏 वांणी पूरी हुई"); });
      A.addEventListener("error", function () { var u = A.__do, t = A.currentTime; if (!u) { toast("ऑडियो नहीं चला — नेट जाँचें"); return; } A.__do = ""; A.src = u; if (t) A.currentTime = t; A.play().catch(function () {}); });
    }
    A.__T = JSON.parse(b.getAttribute("data-t") || "[]"); A.__u = b.getAttribute("data-u"); A.__key = ""; A.__w = b.getAttribute("data-w") === "1";
    var ti = b.getAttribute("data-ti"), ar = b.getAttribute("data-ar");
    var m = document.getElementById("amini");
    if (!m) { m = document.createElement("div"); m.id = "amini"; m.className = "amini noprint"; document.body.appendChild(m); }
    m.innerHTML = '<div class="ah"><span class="mg" aria-label="पकड़कर खिसकाएँ">' + ic("grip") + '</span><a class="att" href="' + esc(A.__u) + '">' + ic("mic") + ' ' + esc(ti) + '<span class="apd"></span></a><button class="mb" type="button" id="ax" aria-label="बंद करें">✕</button></div>' +
      '<div class="ac"><button class="mb" type="button" id="aprev" aria-label="पिछला पद">' + ic("prev") + '</button><button class="mb" type="button" id="ab10" aria-label="10 सेकंड पीछे">' + ic("back10") + '</button>' +
      '<button class="apb" type="button" aria-label="चलाएँ या रोकें">▶</button><button class="mb" type="button" id="af10" aria-label="10 सेकंड आगे">' + ic("fwd10") + '</button><button class="mb" type="button" id="anext" aria-label="अगला पद">' + ic("next") + '</button>' +
      '<button class="mb afl' + (store.get("afollow", "1") === "1" ? " on" : "") + '" type="button" id="afl" aria-label="पंक्ति के साथ पेज चले">' + ic("sync") + '</button></div>' +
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
      copyText(t).then(function () { toast("📋 कॉपी हो गया"); });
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
  /* ---------- 🟡 साथ-साथ पाठ (v56): रिकॉर्डिंग की घड़ी से पंक्ति-पंक्ति चमक; टैप → वहीं से; स्पीड बदले तो भी वही घड़ी ---------- */
  var SARATE = [1, 1.25, 1.5, 2], SAF = {}, SAJ = {};
  function saBtn() { return document.querySelector("button.saath"); }
  function saLoad(b) { var u = b.getAttribute("data-tf"); return SAF[u] || (SAF[u] = fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }).catch(function (e) { delete SAF[u]; throw e; }).then(function (J) { SAJ[u] = J; return J; })); }
  function saCmd(f, a) {
    var i = document.getElementById("saif"); try { i.contentWindow.postMessage(JSON.stringify({ event: "command", func: f, args: a || [], id: 1, channel: "widget" }), "*"); } catch (e) {} }
  function saNow(S) { if (S.A) return S.sk !== null ? S.sk : S.A.currentTime; return S.st === 1 ? S.base + Math.min((performance.now() - S.at) / 1000 * S.rate, 3) : S.base; }
  function saSet(S, t) { S.base = t; S.at = performance.now(); }
  function saIdx(S, t) { // T = [शुरू, छंद, पंक्ति, अंत] बढ़ते क्रम में
    var T = S.T, a = 0, z = T.length - 1, i = -1; t += 0.12;
    while (a <= z) { var m = (a + z) >> 1; if (T[m][0] <= t) { i = m; a = m + 1; } else z = m - 1; }
    return i === T.length - 1 && i >= 0 && t > T[i][3] + 1.5 ? T.length : i;
  }
  function saPage(S) { return S.n ? !!csArt(S.n) : location.pathname.indexOf(S.u) === 0; }
  function saEls(S, i) { var x = S.T[i]; if (x && S.n) { spNaksha(S); return S.els[i] ? [S.els[i]] : []; } return x ? [].slice.call(document.querySelectorAll('[data-al="' + x[1] + "-" + x[2] + '"]')) : []; }
  function saClear() { [].forEach.call(document.querySelectorAll(".sa-now,.sa-done"), function (x) { x.classList.remove("sa-now", "sa-done"); }); }
  /* v67: पीली पंक्ति हमेशा सामने — स्क्रीन पर नीचे उतरती जाए, तीन-चौथाई पर पहुँचे तो पेज पलटकर उसे ऊपर ले आए */
  function saFollow(S) {
    var n = Date.now(); if (n < (S.hold || 0) || n < (S.scAt || 0)) return;
    var k = Math.max(0, Math.min(S.T.length - 1, S.i + (S.gap ? 1 : 0))), el = saEls(S, k)[0]; if (!el) return;
    var tb = document.getElementById("sabar"), W = document.getElementById("samini"), w = W && W.getBoundingClientRect(), a = tb ? tb.getBoundingClientRect().bottom : 0, z = innerHeight;
    if (w && w.top > innerHeight / 2) z = w.top; else if (w && w.bottom < innerHeight / 2) a = Math.max(a, w.bottom);
    var h = z - a, r = el.getBoundingClientRect(); if (!S.snap && r.top >= a + 4 && r.bottom <= a + Math.max(h * 0.75, r.height + 8)) return;
    var y = Math.max(0, Math.min(document.documentElement.scrollHeight - innerHeight, Math.round(scrollY + r.top - a - Math.max(6, Math.min(h * 0.14, h - r.height - 10))))), d = Math.abs(y - scrollY);
    if (d < 3) { S.snap = 0; return; }
    S.scAt = n + (S.snap ? 60 : 900); scrollTo({ top: y, behavior: S.snap || d > innerHeight * 1.6 ? "instant" : "smooth" }); S.snap = 0;
  }
  /* पूरी स्क्रीन: ऊपर A− · नाम और गायक (दबाने पर विकल्प) · A+; अक्षर का यह नाप अलग याद रहता है */
  function spSize(d) { var z = Math.max(18, Math.min(60, +store.get("spfs", fs + 4) + (d || 0))); if (d) store.set("spfs", z); document.documentElement.style.setProperty("--fs", z + "px"); }
  function saFull(on, S) {
    var H = document.documentElement, was = H.classList.contains("safull"), b = document.getElementById("sabar");
    if (on && !b) {
      b = document.createElement("div"); b.id = "sabar"; b.className = "noprint"; b.setAttribute("role", "toolbar"); b.setAttribute("aria-label", "अक्षर का नाप");
      b.innerHTML = '<button type="button" id="saam" aria-label="अक्षर छोटे करें">A−</button><button type="button" id="sagk" aria-label="गायक बदलें, दोहराएँ और दूसरे विकल्प"><b></b><small></small></button><button type="button" id="saap" aria-label="अक्षर बड़े करें">A+</button>'; document.body.appendChild(b); saBarHand();
      b.querySelector("b").textContent = saNaam(S); b.querySelector("small").textContent = (S.J.a || "") + " ▾";
    }
    if (on === was) return; H.classList.toggle("safull", on);
    if (on) { if (S.n) csArt(S.n).classList.add("sp-on"); spSize(0); S.snap = 1; S.hold = 0; try { history.scrollRestoration = "manual"; } catch (e) {} ovOpen(saBack); }
    else { if (b) b.remove(); [].forEach.call(document.querySelectorAll(".sp-on"), function (x) { x.classList.remove("sp-on"); }); applyPrefs(); ovShut(saBack); setTimeout(function () { try { history.scrollRestoration = "auto"; } catch (e) {} }, 600); }
  }
  function saBack() { closeSa(); }
  function saNaam(S) { var h = S.n && csArt(S.n), c = h && h.querySelector(".ctitle"); return c ? c.textContent : S.n ? "चिरजा " + S.n : S.J.t || ""; }
  function saBarHand() { var gk = document.getElementById("sagk"); if (gk) gk.onclick = function () { if (window.__kcSA) saVikalp(window.__kcSA); }; [["saam", -3], ["saap", 3]].forEach(function (x) { var b = document.getElementById(x[0]); if (b) b.onclick = function () { spSize(x[1]); var S = window.__kcSA; if (S) { S.snap = 1; S.hold = 0; S.scAt = 0; saFollow(S); } }; }); }
  /* चिरजा का नक्शा: टेर या पुरानी पंक्ति फिर गाई जाए तो उसी अंतरे के नीचे उसका दोहराव (अक्षरशः), पेज ऊपर न कूदे */
  function spNaksha(S) {
    var a = csArt(S.n); if (!a || S.els && S.art === a) return; S.art = a; S.els = []; [].forEach.call(a.querySelectorAll(".spe"), function (x) { x.remove(); });
    var st = [].slice.call(a.querySelectorAll(".lyr>.paper>.st")), cur = -1, gaya = {}, doh = {};
    S.T.forEach(function (x, i) {
      var k = x[1] + "-" + x[2], ln = a.querySelector('.lyr [data-l="' + k + '"]'), tek = st[x[1]] && st[x[1]].classList.contains("tek"); if (!ln) { S.els.push(null); return; }
      if (cur < 0 || x[1] >= cur || !tek && !gaya[k]) { gaya[k] = 1; cur = x[1]; S.els.push(ln); return; }
      var d = doh[cur] || (doh[cur] = {}); (d[k] || (d[k] = { ln: ln, a: x[1], b: x[2], tek: tek, i: [] })).i.push(i); S.els.push([cur, k]);
    });
    Object.keys(doh).forEach(function (c) {
      var L = Object.keys(doh[c]).map(function (k) { return doh[c][k]; }).sort(function (p, q) { return p.a - q.a || p.b - q.b; }), bx = document.createElement("div");
      bx.className = "st spe noprint" + (L[0].tek ? " tek" : ""); bx.setAttribute("aria-hidden", "true"); bx.innerHTML = '<i class="spel">' + (L[0].tek ? "फिर टेर" : "दोहराव") + '</i>';
      L.forEach(function (o) { var y = o.ln.cloneNode(true); y.removeAttribute("data-l"); y.classList.remove("sa-now", "sa-done", "hl"); y.setAttribute("data-ei", o.i[0]); bx.appendChild(y); o.i.forEach(function (i) { S.els[i] = y; }); });
      st[c].parentNode.insertBefore(bx, st[c].nextSibling);
    });
  }
  /* v69: "⋯" — आवाज़ बदलना, दोहराना, अपने-आप बंद, पूरी होने पर */
  function saGhera(S, k, i) { // दोहराने का हिस्सा: यह पंक्ति या यह अंतरा/छंद
    var T = S.T, a, b; i = Math.max(0, Math.min(T.length - 1, i)); a = b = i;
    if (k === "a") { while (a > 0 && T[a - 1][1] === T[i][1]) a--; while (b + 1 < T.length && T[b + 1][1] === T[i][1]) b++; }
    return [Math.max(0, T[a][0] - 0.3), b + 1 < T.length ? Math.min(T[b][3] + 0.4, T[b + 1][0] - 0.05) : T[b][3] + 0.4];
  }
  function saVikalp(S) {
    var m = document.getElementById("samini"), o = document.getElementById("saop"); if (!m) return; if (o) { o.remove(); return; }
    var V = (S.n && CSJ[S.n]) || [], C = {}, ns = window.__kcNS || 0;
    var row = function (nm, k, L, cur) { return '<div class="sao"><span>' + nm + '</span><div>' + L.map(function (x) { return '<button type="button" data-k="' + k + '" data-x="' + x[0] + '"' + (String(x[0]) === String(cur) ? ' class="on" aria-pressed="true"' : "") + '>' + x[1] + '</button>'; }).join("") + '</div></div>'; };
    o = document.createElement("div"); o.id = "saop";
    o.innerHTML = (V.length > 1 ? row("आवाज़", "av", V.map(function (r) { var a = r[1].replace(/ जी$/, ""), c = C[a] = (C[a] || 0) + 1; return [r[0], esc(a) + (c > 1 ? " (" + c + ")" : "")]; }), S.v) : "") +
      row("दोहराएँ", "lp", [["", "नहीं"], ["l", "यह पंक्ति"], ["a", S.n ? "यह अंतरा" : "यह छंद"], ["p", S.n ? "पूरी चिरजा" : "पूरा पाठ"]], S.lp || "") +
      row("अपने-आप बंद", "ns", [["0", "नहीं"], ["15", "15 मिनट"], ["30", "30 मिनट"], ["60", "1 घंटा"]], ns ? window.__kcNSm : "0") +
      (S.n ? row("पूरी होने पर", "nx", [["1", "अगली ★ चिरजा"], ["0", "रुक जाएँ"]], store.get("spnext", "1")) : "");
    m.insertBefore(o, m.firstChild);
    o.onclick = function (e) {
      var b = e.target.closest("button"); if (!b) return; var k = b.getAttribute("data-k"), x = b.getAttribute("data-x"), S = window.__kcSA; if (!S) return;
      if (k === "av") { if (x === S.v) return; var ln = S.T[Math.max(0, Math.min(S.T.length - 1, S.i))], id = [ln[1], ln[2]], r = CSJ[S.n].filter(function (y) { return y[0] === x; })[0]; openSp(S.n, x, S.i >= 0 && r[3].some(function (y) { return y[1] === id[0] && y[2] === id[1]; }) ? id : 0); return; }
      if (k === "lp") { S.lp = x; S.lr = x === "l" || x === "a" ? saGhera(S, x, S.i) : null; if (S.lr) toast(x === "l" ? "यह पंक्ति दोहराई जाएगी" : S.n ? "यह अंतरा दोहराया जाएगा" : "यह छंद दोहराया जाएगा"); }
      if (k === "ns") { window.__kcNSm = x; window.__kcNS = +x ? Date.now() + x * 6e4 : 0; if (+x) toast((x === "60" ? "1 घंटे" : x + " मिनट") + " बाद आवाज़ अपने-आप बंद होगी"); }
      if (k === "nx") store.set("spnext", x);
      [].forEach.call(b.parentNode.children, function (y) { y.classList.toggle("on", y === b); });
    };
  }
  /* जहाँ छोड़ा वहीं से: kcjari = {sp:{n,v,t,d,a,m}, hariras:{t,d,c}, deviyaan:{…}} — सिर्फ़ इसी फ़ोन में */
  function jari() { try { return JSON.parse(store.get("kcjari", "{}")) || {}; } catch (e) { return {}; } }
  function saYaad(S, t) {
    var K = jari(), k = S.n ? "sp" : (S.u.split("/")[3] || "p"), x = S.T[Math.max(0, Math.min(S.T.length - 1, S.i))];
    if (t < 20 || t > S.dur - 15) delete K[k]; else K[k] = S.n ? { n: S.n, v: S.v, t: Math.round(t), d: S.dur, a: S.J.a, m: S.nm || (S.nm = saNaam(S)) } : { t: Math.round(t), d: Math.round(S.dur), c: x[1] };
    store.set("kcjari", JSON.stringify(K));
  }
  function saPaint(S, force) {
    var m = document.getElementById("samini"); if (!m) return;
    var t = saNow(S);
    if (S.lr && S.sk === null && S.want && t >= S.lr[1]) { saSeek(S, S.lr[0], 1); return; }
    if (window.__kcNS && Date.now() > window.__kcNS) { window.__kcNS = 0; if (S.want) { saPlay(S, false); toast("🌙 तय समय पूरा हुआ, आवाज़ बंद"); if (wlM) { try { wlM.release(); } catch (e) {} wlM = null; } return; } }
    if (S.want && S.st === 1 && Date.now() - (S.yd || 0) > 4000) { S.yd = Date.now(); saYaad(S, t); }
    var i = saIdx(S, t), n = Date.now(), pg = saPage(S), gap = !!S.n && i >= 0 && i < S.T.length && t > S.T[i][3] + 0.6; // gap = सिर्फ़ संगीत
    saFull(pg, S); // पाठ के पेज पर पूरी स्क्रीन
    if (force || i !== S.i || gap !== S.gap) {
      S.i = i; S.gap = gap; saClear();
      if (pg) {
        (S.n ? [i + 1] : S.w ? [i - 1, i + 1] : [i - 1, i - 2]).forEach(function (j) { if (j >= 0 && j < S.T.length) saEls(S, j).forEach(function (x) { x.classList.add("sa-done"); }); }); // v60 हरिरस: ऊपर-नीचे दोनों
        if (!gap) saEls(S, i).forEach(function (x) { x.classList.remove("sa-done"); x.classList.add("sa-now"); });
      }
      var x = S.T[Math.min(i, S.T.length - 1)], lb = m.querySelector(".sal"); if (lb) lb.textContent = S.n ? "चिरजा " + S.n : i < 0 ? "वंदना" : i >= S.T.length ? "पूर्ण 🙏" : "छंद " + x[1] + " / " + S.T[S.T.length - 1][1];
    }
    if (pg) saFollow(S);
    if (S.A) m.classList.toggle("wait", S.want && S.A.readyState < 3);
    if (n - (S.ui || 0) > 240 || force) {
      S.ui = n; var pr = m.querySelector(".apr"), pb = m.querySelector(".apb"), tm = m.querySelector(".atm");
      if (!pr.__drag) pr.value = S.dur ? Math.round(t / S.dur * 1000) : 0;
      if (!pr.__drag) tm.textContent = fmtT(t) + " / " + fmtT(S.dur);
      if (pb._p !== S.want) { pb._p = S.want; pb.innerHTML = ic(S.want ? "pause" : "play"); pb.setAttribute("aria-label", S.want ? "रोकें" : "चलाएँ"); }
      [].forEach.call(m.querySelectorAll("[data-r]"), function (b) { b.classList.toggle("on", +b.getAttribute("data-r") === S.rate); });
    }
  }
  function saSeek(S, t, ph) { t = Math.max(0, Math.min(S.dur - 1, t)); if (S.lr && !ph) S.lr = saGhera(S, S.lp, saIdx(S, t + 0.45)); // हाथ से कहीं और गए → वहीं का हिस्सा दोहराओ
    S.sk = t; S.skAt = performance.now(); S.hold = 0; saSet(S, t); if (S.A) { if (S.A.readyState) S.A.currentTime = t; } else saCmd("seekTo", [t, true]); saPlay(S, true); saPaint(S, true); }
  function saPlay(S, on) { S.want = on; if (!on && S.st === 1) { saSet(S, saNow(S)); S.st = 2; } if (S.A) saAplay(S, on); else saCmd(on ? "playVideo" : "pauseVideo"); saPaint(S, true); }
  function saRate(S, r) {
    saSet(S, saNow(S)); S.rate = r; if (!S.n) store.set("sarate", r);
    if (S.A) S.A.defaultPlaybackRate = S.A.playbackRate = r; else saCmd("setPlaybackRate", [r]); saPaint(S, true);
  }
  function saJump(S, d) { // पिछला/अगला छंद या अंतरा (दोहराव सहित)
    var T = S.T, i = Math.max(0, Math.min(T.length - 1, S.i)), j = i;
    if (d > 0) { if (S.i >= 0) while (j < T.length && T[j][1] === T[i][1]) j++; if (j >= T.length) return; }
    else { while (j > 0 && T[j - 1][1] === T[i][1]) j--; if (saNow(S) - T[j][0] < 3 && j > 0) { j--; while (j > 0 && T[j - 1][1] === T[j][1]) j--; } }
    saSeek(S, T[j][0] - (S.n ? 0.4 : 0.1));
  }
  /* v62: अपनी आवाज़ (J.src) — YouTube नहीं; स्क्रीन बंद हो तब भी चले; न खुले तो उसी जगह से YouTube */
  function saAplay(S, on) {
    if (!on) { S.A.pause(); return; }
    var p = S.A.play(); if (p && p.catch) p.catch(function (e) { if (e && e.name === "NotAllowedError") { S.want = false; if (window.__kcSA === S) saPaint(S, true); } });
  }
  function awSuchi(J) { // इस फ़ोन में जो बजे, हल्की पहले. v74: GitHub पहुँच में हो तो पहले वहाँ से; न हो तो अपनी, और वह भी न खुले तो आख़िर में GitHub
    var A = document.createElement("audio"), L = (J.srcs || [[J.src, "audio/mp4"]]).filter(function (x) { return A.canPlayType(x[1]); }), gh = ghHai(), G; if (!L.length) L = [[J.src, "audio/mp4"]];
    G = PGH ? L.map(function (x) { return [PGH + x[0].split("?")[0], x[1]]; }) : [];
    return J._fon ? L : bachat() ? (gh ? G : []) : gh ? G.concat(L) : L.concat(G);
  }
  /* v74: आवाज़ उतनी ही उतरे जितनी सुनी जाए. सीधे चलाने पर Chrome 15 सेकंड के लिए भी 9 MB खींच लेता है; यहाँ 40 सेकंड आगे तक ही, 20-20 सेकंड के टुकड़ों में.
     ix = J.tk (tools/webm_suchi.py): [शुरू का हिस्सा, कुल बाइट, [टुकड़ों का समय, ms], [टुकड़ों के बाइट]]. न चले तो no() → सीधे, पहले जैसा */
  function saTukde(S, A, u, ix, no) {
    var M = new MediaSource(), sb = null, busy = 0, band = 0, bhul = 0, pich = -1, bar = 0, ac = null, N = ix[2].length, U = URL.createObjectURL(M);
    function mera() { return !band && window.__kcSA === S && S.A === A; }
    function chhodo(x) { if (band) return; band = 1; if (ac) ac.abort(); if (x && window.__kcSA === S && S.A === A) no(); }
    function utaro(a, z, c) { return fetch(u, { headers: { Range: "bytes=" + a + "-" + (z - 1) }, signal: c && c.signal }).then(function (r) { if (r.status !== 206) throw 0; return r.arrayBuffer(); }); }
    function kaun(t) { var i = 0; while (i + 1 < N && ix[2][i + 1] <= t * 1000 + 10) i++; return i; } // इस समय का टुकड़ा
    function tak(t) { var B = sb.buffered, i; for (i = 0; i < B.length; i++) if (B.start(i) <= t + 0.4 && B.end(i) > t) return B.end(i); return -1; } // यहाँ से कहाँ तक है
    function ruko() { return new Promise(function (ok) { if (!sb.updating) ok(); else sb.addEventListener("updateend", function () { ok(); }, { once: true }); }); }
    function dalo(B) { return ruko().then(function () { sb.appendBuffer(B); return ruko(); }); }
    function abhi() { return S.sk !== null && (A.readyState < 1 || A.seeking) ? S.sk : A.currentTime; }
    function chalo() {
      if (!mera()) return chhodo(); if (busy || !sb) return;
      var t = abhi(), e = tak(t), k; if (e >= S.dur - 0.7) { if (M.readyState === "open" && !sb.updating) try { M.endOfStream(); } catch (x) {} return; }
      if (e >= 0 && e - t > 40 * Math.max(1, S.rate)) return; k = kaun(e < 0 ? t : e + 0.3); bar = k === pich ? bar + 1 : 0; if (bar > 1) { if (k + 1 < N) k++; else return; } pich = k;
      busy = 1; var c = ac = window.AbortController ? new AbortController() : null;
      utaro(ix[3][k], k + 1 < N ? ix[3][k + 1] : ix[1], c).then(function (B) {
        if (!mera()) return; var b0 = sb.buffered.length ? sb.buffered.start(0) : t;
        return (t - b0 > 180 ? ruko().then(function () { sb.remove(0, t - 100); return ruko(); }) : Promise.resolve()).then(function () { return dalo(B); }); // सुना हुआ पुराना हिस्सा हटे, फ़ोन की याददाश्त न भरे
      }).then(function () { busy = 0; bhul = 0; chalo(); }, function (x) { busy = 0; if (!mera()) return; if (x && x.name === "AbortError") { pich = -1; return chalo(); } if (++bhul > 4) return chhodo(1); setTimeout(chalo, 700 * bhul); });
    }
    M.addEventListener("sourceopen", function () {
      if (sb || !mera()) return; URL.revokeObjectURL(U);
      try { sb = M.addSourceBuffer('audio/webm; codecs="opus"'); M.duration = S.dur; } catch (x) { return chhodo(1); }
      busy = 1; utaro(0, ix[0]).then(dalo).then(function () { busy = 0; chalo(); }, function () { chhodo(1); });
    });
    ["timeupdate", "waiting", "playing"].forEach(function (v) { A.addEventListener(v, chalo); });
    A.addEventListener("seeking", function () { if (!mera() || !sb) return; if (busy && ac && tak(A.currentTime) < 0) ac.abort(); chalo(); });
    A.src = U;
  }
  function saAwaz(S, J, kr) {
    var L = awSuchi(J), A = S.A = new Audio(); kr = kr || 0; A.preload = "auto"; A.defaultPlaybackRate = A.playbackRate = S.rate;
    if (J.tk && !J._fon && !S.sidha && /webm/.test(L[kr][1]) && window.MediaSource && MediaSource.isTypeSupported && MediaSource.isTypeSupported(L[kr][1])) saTukde(S, A, L[kr][0], J.tk, function () { S.sidha = 1; var t = saNow(S); if (t > 0.5) S.sk = t; saAwaz(S, J, kr); });
    else A.src = L[kr][0];
    var on = function (k, f) { A.addEventListener(k, function () { if (window.__kcSA === S && S.A === A) f(); }); };
    var wahan = !!PGH && L[kr][0].indexOf(PGH) === 0 && ghHai() && !bachat(); // GitHub से चल रही है; वहाँ न खुले या अटके तो अपनी जगह से, शुरू की हल्की फ़ाइल से
    function idhar() { store.set("gh", "0"); store.set("ght", String(Date.now())); swKaho({ gh: 0 }); S.A = null; A.removeAttribute("src"); A.load(); saAwaz(S, J, 0); }
    if (wahan) setTimeout(function () { if (window.__kcSA === S && S.A === A && A.readyState < 1) idhar(); }, 7000);
    on("loadedmetadata", function () { A.playbackRate = S.rate; if (S.sk !== null) A.currentTime = S.sk; });
    on("seeked", function () { if (S.sk !== null && Math.abs(A.currentTime - S.sk) < 1) S.sk = null; });
    on("playing", function () { S.st = 1; S.want = true; S.first = 0; saPaint(S, true); });
    on("pause", function () { S.st = 2; S.want = false; saPaint(S, true); });
    on("ended", function () { S.st = 0; S.want = false; saPaint(S, true); spPoora(S); });
    on("error", function () { var t = saNow(S), k = {}; if (wahan) { S.sk = t > 0.5 ? t : null; idhar(); return; } if (L[kr + 1]) { S.sk = t > 0.5 ? t : null; saAwaz(S, J, kr + 1); return; } for (var x in J) if (x !== "src" && x !== "srcs") k[x] = J[x]; closeSa(); toast("आवाज़ नहीं खुली — YouTube से चला रहे हैं"); saKholo(k, t); });
    if ("mediaSession" in navigator) try {
      var ms = navigator.mediaSession; ms.metadata = new MediaMetadata({ title: J.t + " — साथ-साथ पाठ", artist: J.a, album: "करणी माँ की चिरजाएँ · साहित्य", artwork: [{ src: "/icon-512.png", sizes: "512x512", type: "image/png" }] });
      [["play", function () { saPlay(S, true); }], ["pause", function () { saPlay(S, false); }], ["previoustrack", function () { saJump(S, -1); }], ["nexttrack", function () { saJump(S, 1); }], ["seekbackward", function () { saSeek(S, saNow(S) - 10); }], ["seekforward", function () { saSeek(S, saNow(S) + 10); }], ["seekto", function (d) { saSeek(S, d.seekTime); }]].forEach(function (x) { try { ms.setActionHandler(x[0], x[1]); } catch (e) {} });
    } catch (e) {}
    saAplay(S, true);
  }
  function closeSa() { var S0 = window.__kcSA, e0 = S0 && document.documentElement.classList.contains("safull") && saEls(S0, Math.max(0, Math.min(S0.T.length - 1, S0.i)))[0]; window.__kcSA = null; if (S0 && S0.A) { S0.A.pause(); S0.A.removeAttribute("src"); S0.A.load(); if ("mediaSession" in navigator) try { navigator.mediaSession.metadata = null; ["play", "pause", "previoustrack", "nexttrack", "seekbackward", "seekforward", "seekto"].forEach(function (k) { navigator.mediaSession.setActionHandler(k, null); }); } catch (e) {} } var m = document.getElementById("samini"); if (m) m.remove(); window.__kcSA = null; saClear(); document.documentElement.classList.remove("saopen"); saFull(false);
    if (e0) { if (e0.closest(".spe")) e0 = e0.closest(".spe").previousElementSibling; [].forEach.call(document.querySelectorAll(".spe"), function (x) { x.remove(); }); while (e0 && e0.classList.contains("spe")) e0 = e0.previousElementSibling; if (e0 && e0.isConnected) scrollTo({ top: Math.max(0, scrollY + e0.getBoundingClientRect().top - innerHeight * 0.3), behavior: "instant" }); } // वही जगह
     if (wlM) { try { wlM.release(); } catch (e) {} wlM = null; } }
  function saWake() { try { if (navigator.wakeLock && window.__kcSA && document.visibilityState === "visible") navigator.wakeLock.request("screen").then(function (w) { wlM = w; }).catch(function () {}); } catch (e) {} }
  docOn("visibilitychange", saWake);
  function saTick() { if (!live() || !window.__kcSA) return; saPaint(window.__kcSA); setTimeout(saTick, 60); }
  function saDrag(m, S) { // पूरी खिड़की कहीं से भी पकड़कर कहीं भी; बिना खिसकाए वीडियो पर टैप = रोकें/चलाएँ
    dragP(m, m, "sadock"); var x = 0, y = 0, on = false;
    m.addEventListener("pointerdown", function (e) { on = !!e.target.closest(".sacv"); x = e.clientX; y = e.clientY; });
    m.addEventListener("pointerup", function (e) { if (on && Math.abs(e.clientX - x) + Math.abs(e.clientY - y) < 8) saPlay(S, !S.want); on = false; });
  }
  function saHand() { // हर पीढ़ी के app.js में बटन फिर से जोड़ना
    var m = document.getElementById("samini"), S = window.__kcSA; if (!m || !S) return;
    var q = function (c, f) { m.querySelector(c).onclick = f; };
    q(".apb", function () { saPlay(S, !S.want); }); q("#sax", function () { closeSa(); }); q("#sapv", function () { saJump(S, -1); }); q("#sanx", function () { saJump(S, 1); }); q("#samo", function () { saVikalp(window.__kcSA || S); });
    [].forEach.call(m.querySelectorAll("[data-r]"), function (b) { b.onclick = function () { saRate(S, +b.getAttribute("data-r")); }; }); saBarHand();
    var pr = m.querySelector(".apr");
    pr.oninput = function () { pr.__drag = 1; m.querySelector(".atm").textContent = fmtT(pr.value / 1000 * S.dur) + " / " + fmtT(S.dur); };
    pr.onchange = function () { pr.__drag = 0; saSeek(S, pr.value / 1000 * S.dur); };
    if (document.documentElement.classList.contains("safull") && OV.indexOf(saBack) < 0) ovOpen(saBack); // पुरानी पीढ़ी ने पूरी स्क्रीन खोली हो तब भी "वापस" इसे बंद करे
    document.documentElement.classList.add("saopen"); saPaint(S, true); saTick();
  }
  function openSaath(b, t0) {
    closeAud(); var mi = document.getElementById("mini"); if (mi) { mi.remove(); document.documentElement.classList.remove("mpopen"); } window.__kcPL = null;
    var J0 = SAJ[b.getAttribute("data-tf")]; // तैयार हो तो टैप के उसी पल — देर होने पर फ़ोन अपने-आप चलना रोक देता है
    if (J0) return saKholo(J0, t0);
    saLoad(b).then(function (J) { saKholo(J, t0); }).catch(function () { toast("पाठ का समय नहीं खुला — नेट जाँचें"); });
  }
  function saKholo(J, t0) {
      if (J.src && !awSuchi(J).length) { var k0 = {}, x0; for (x0 in J) if (x0 !== "src" && x0 !== "srcs") k0[x0] = J[x0]; J = k0; } // बचत चालू: YouTube से
      if (t0 && t0.push) { var f = J.T.filter(function (x) { return x[1] === t0[0] && x[2] === t0[1]; })[0]; if (!f) { toast("यह पंक्ति इस रिकॉर्डिंग में नहीं पढ़ी गई"); return; } t0 = f[0] - (J.n ? 0.4 : 0.1); }
      t0 = Math.max(0, t0 || 0);
      if (window.__kcSA && window.__kcSA.v === J.v && document.getElementById("samini")) { saSeek(window.__kcSA, t0); return; }
      closeSa(); ga("video_play", { video_id: J.v, chirja: J.n || "", artist: J.a, mode: "saath" });
      if (J.n) { var mi = document.getElementById("mini"); if (mi) { mi.remove(); document.documentElement.classList.remove("mpopen"); } closeAud(); window.__kcPL = null; }
      var S = window.__kcSA = { v: J.v, T: J.T, dur: J.d, u: J.u, w: J.w, st: -1, want: true, base: t0, at: performance.now(), n: J.n || 0, J: J, rate: J.n || SARATE.indexOf(+store.get("sarate", "1")) < 0 ? 1 : +store.get("sarate", "1"), i: -9, sk: t0 > 0.5 ? t0 : null, skAt: performance.now(), first: 1 };
      var m = document.createElement("div"); m.id = "samini"; m.className = "amini samini noprint" + (J.src ? " au" : "");
      m.innerHTML = '<div class="sav">' + (J.src ? '<b class="sal"></b>' : '<div class="saw"><iframe id="saif" src="' + ytEmbed(J.v, Math.floor(t0)) + '" title="' + esc(J.t) + '" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe><i class="sacv"></i></div>') +
        '<button class="apb" type="button"></button><div class="srs" role="group" aria-label="स्पीड">' + SARATE.map(function (r) { return '<button type="button" data-r="' + r + '" aria-label="' + r + ' गुना स्पीड">' + r + '×</button>'; }).join("") + '</div><button class="mb" type="button" id="sax" aria-label="बंद करें">✕</button></div>' +
        '<p class="sahi">वीडियो पर एक बार ▶ दबाएँ</p><div class="sam"><button class="mb" type="button" id="sapv" aria-label="पिछला अंतरा">' + ic("prev") + '</button><input class="apr" type="range" min="0" max="1000" value="0" aria-label="पाठ में आगे-पीछे"><span class="atm"></span><button class="mb" type="button" id="sanx" aria-label="अगला अंतरा">' + ic("next") + '</button><button class="mb" type="button" id="samo" aria-label="गायक, दोहराना और दूसरे विकल्प">⋯</button></div>';
      document.body.appendChild(m); saDrag(m, S);
      S.t00 = Date.now(); if (J.src) saAwaz(S, J); else saSuno(S);
      saHand(); saWake();
  }
  function saSuno(S) { // YouTube जवाब दे तब तक पुकारते रहना; फ़ोन ने अपने-आप चलना रोका तो खिड़की बड़ी
    if (window.__kcSA !== S) return;
    var fr = document.getElementById("saif"), m = document.getElementById("samini"), g = Date.now() - S.t00; if (!fr || !m) return;
    if (!S.heard) { try { fr.contentWindow.postMessage(JSON.stringify({ event: "listening", id: 1, channel: "widget" }), "*"); } catch (e) {} ["onStateChange", "onError"].forEach(function (x) { saCmd("addEventListener", [x]); }); }
    else if (S.first && S.st !== 3 && g > 1500 && !S.pv) { S.pv = 1; saCmd("playVideo"); }
    if (S.first && g > 5000 && S.st !== 3 && !m.classList.contains("big")) { m.classList.add("big"); placeP(m, "sadock"); }
    if (S.first || !S.heard) setTimeout(function () { saSuno(S); }, 400);
  }
  winOn("message", function (e) {
    var S = window.__kcSA, fr = document.getElementById("saif"), d; if (!S || !fr || e.source !== fr.contentWindow || !/youtube(-nocookie)?\.com$/.test((e.origin || "").replace(/^https?:\/\//, ""))) return;
    try { d = typeof e.data === "string" ? JSON.parse(e.data) : e.data; } catch (x) { return; }
    if (!d) return;
    S.heard = 1;
    if (d.event === "onError") { var v = S.v; closeSa(); toast("यह वीडियो यहाँ नहीं चल पाया", "YouTube पर खोलें", function () { window.open("https://www.youtube.com/watch?v=" + v, "_blank", "noopener"); }); return; }
    var I = d.event === "onStateChange" ? { playerState: d.info } : d.info && typeof d.info === "object" ? d.info : {}, now = performance.now();
    if (I.playerState !== undefined && I.playerState !== S.st) {
      saSet(S, saNow(S)); S.st = I.playerState;
      if (S.st === 1) { S.want = true; var mm = document.getElementById("samini"); if (mm) { mm.classList.add("ran"); if (mm.classList.contains("big")) { mm.classList.remove("big"); placeP(mm, "sadock"); } } if (S.first) { S.first = 0; if (S.rate !== 1) saCmd("setPlaybackRate", [S.rate]); if (S.sk !== null) { S.skAt = now; saCmd("seekTo", [S.sk, true]); } } }
      if (S.st === 2) S.want = false;
      if (S.st === 0) { S.want = false; spPoora(S); }
      saPaint(S, true);
    }
    if (typeof I.playbackRate === "number" && !S.first && I.playbackRate !== S.rate) { saSet(S, saNow(S)); S.rate = I.playbackRate; }
    if (typeof I.currentTime === "number") {
      var t = I.currentTime, lag = I.currentTimeLastUpdated_ ? Date.now() / 1000 - I.currentTimeLastUpdated_ : 0;
      if (S.st === 1 && lag > 0 && lag < 1.5) t += lag * S.rate;
      if (S.sk !== null) { if (Math.abs(t - S.sk) < 1.2 && now - S.skAt > 80 || now - S.skAt > 4000) S.sk = null; else return; }
      var g = t - saNow(S); saSet(S, Math.abs(g) < 0.3 && S.st === 1 ? saNow(S) + g * 0.35 : t);
    }
  });
  ["touchmove", "wheel"].forEach(function (ev) { winOn(ev, function (e) { var S = window.__kcSA; if (S && !(e.target.closest && e.target.closest("#samini"))) S.hold = Date.now() + 5000; }, { passive: true }); }); // हाथ से सरकाया → 5 सेकंड पेज नहीं खिंचेगा
  docOn("click", function (e) {
    var c = e.target.closest; if (!c) return; var b = e.target.closest("button.saath");
    if (b) { e.preventDefault(); e.stopImmediatePropagation(); openSaath(b, +(b.getAttribute("data-c") || 0) ? [+b.getAttribute("data-c"), 1] : +(b.getAttribute("data-t0") || 0)); return; }
    var l = e.target.closest("[data-al]"); b = saBtn();
    if (!l || !b || e.target.closest("a,button") || String(getSelection && getSelection() || "")) return;
    openSaath(b, l.getAttribute("data-al").split("-").map(Number));
  }, true);
  function granthJari() { // हरिरस/देवियांण का बटन: "छंद 143 से आगे"
    var b = saBtn(), k = location.pathname.split("/")[3], x = jari()[k]; if (!b || !x || +(b.getAttribute("data-c") || 0) || b._j) return; b._j = 1;
    b.setAttribute("data-t0", x.t); var s = b.querySelector("small"), h = b.querySelector("b"); if (h) h.textContent = "छंद " + x.c + " से आगे सुनें"; if (s) s.textContent = fmtT(x.t) + " / " + fmtT(x.d);
    var z = document.createElement("button"); z.type = "button"; z.className = "chip szero noprint"; z.textContent = "शुरू से सुनें"; b.insertAdjacentElement("afterend", z);
    z.onclick = function () { b.removeAttribute("data-t0"); z.remove(); openSaath(b, 0); };
  }
  granthJari();
  /* v69: "फ़ोन में रखें" — मूल आवाज़ एक बार उतरे, फिर बिना नेट (sw.js kc-awaz से टुकड़े देता है) */
  function awazRakho() {
    var b = saBtn(); if (!b || +(b.getAttribute("data-c") || 0) || b._r || !("caches" in window) || !navigator.serviceWorker) return; b._r = 1;
    saLoad(b).then(function (J) {
      if (!J.srcs || !live()) return; var A0 = document.createElement("audio"), u = (J.srcs.filter(function (x) { return A0.canPlayType(x[1]); })[0] || J.srcs[J.srcs.length - 1])[0]; ghOk();
      caches.open("kc-awaz").then(function (C) {
        C.keys().then(function (K) { K.forEach(function (r) { var p = new URL(r.url); if (p.pathname === u.split("?")[0] && p.pathname + p.search !== u) C.delete(r); }); }); // पुराना संस्करण हटे
        C.match(u).then(function (m) {
          var z = document.createElement("button"); z.type = "button"; z.className = "chip rakho noprint"; (document.querySelector(".szero") || b).insertAdjacentElement("afterend", z); J._fon = !!m; put(m ? 2 : 0);
          function put(s, p) { z._s = s; z.classList.toggle("on", s === 2); z.innerHTML = s === 1 ? "उतर रही है… " + p + "%" : ic(s ? "ok" : "save") + (s ? " फ़ोन में है, बिना नेट चलेगी" : " आवाज़ फ़ोन में रखें <small>" + J.mb + " MB</small>"); }
          function sw() { try { navigator.serviceWorker.controller.postMessage({ aw: 1 }); } catch (e) {} }
          z.onclick = function () {
            if (z._s === 1) return;
            if (z._s === 2) { toast("आवाज़ फ़ोन में है", "हटाएँ", function () { C.delete(u).then(function () { J._fon = false; put(0); sw(); }); }); return; }
            put(1, 0); if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(function () {});
            swChalu(); ghOk().then(function (gh) { if (!gh && bachat()) throw 0; return gh ? fetch(PGH + u.split("?")[0], { credentials: "omit" }).then(function (r) { if (!r.ok) throw 0; return r; }).catch(function () { return fetch(u); }) : fetch(u); }).then(function (r) {
              if (!r.ok) throw 0; var n = +r.headers.get("content-length") || J.mb * 1e6, g = 0, P = [], R = r.body.getReader(), ty = r.headers.get("content-type") || "";
              return R.read().then(function f(x) { if (x.done) return new Blob(P, { type: ty }); P.push(x.value); g += x.value.length; put(1, Math.min(99, Math.round(g / n * 100))); return R.read().then(f); });
            }).then(function (B) { return C.put(u, new Response(B, { headers: { "Content-Type": B.type, "Content-Length": String(B.size) } })); }).then(function () { J._fon = true; put(2); sw(); toast("✓ अब बिना नेट भी सुन सकते हैं"); }).catch(function () { put(0); toast("पूरी नहीं उतरी — नेट या फ़ोन की जगह देखें"); });
          };
        });
      });
    }).catch(function () {});
  }
  awazRakho();
  if (saBtn()) { saLoad(saBtn()).catch(function () {}); try { indexedDB.deleteDatabase("kc-audio"); } catch (e) {} } // v57 की सेव प्रति साफ़
  if (window.__kcSA) saHand();
  /* ---------- ★ स्पेशल: चिरजा का साथ-साथ पाठ (v67) — खिड़की, चमक, स्क्रॉल ऊपर वाले sa* से ही ---------- */
  var CSF = {}, CSJ = {}; // CSJ[n] = [[वीडियो, गायक, लंबाई, [[शुरू, अंतरा, पंक्ति, अंत]…]]…]
  function csArt(n) { return document.querySelector('article[data-n="' + n + '"]'); }
  function csLoad(n, h) { var u = "/samay/c/" + n + ".json?v=" + h; return CSF[u] || (CSF[u] = fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (J) { CSJ[n] = J; return J; }).catch(function (e) { delete CSF[u]; throw e; })); }
  function csTaiyar(a) { var l = a && a.querySelector(".lyr[data-sy]"); return l ? csLoad(+a.getAttribute("data-n"), l.getAttribute("data-sy")) : Promise.reject(0); }
  function openSp(n, v, id) { // id = [अंतरा, पंक्ति] या कुछ नहीं
    var L = CSJ[n]; if (!L) { csTaiyar(csArt(n)).then(function () { openSp(n, v, id); }).catch(function () { toast("पंक्तियों का समय नहीं खुला — नेट जाँचें"); }); return; }
    var g = function (r) { return !(id && id.push) || r[3].some(function (x) { return x[1] === id[0] && x[2] === id[1]; }); }, r = L.filter(function (r) { return (!v || r[0] === v) && g(r); })[0];
    if (!r) { toast("यह पंक्ति इस रिकॉर्डिंग में नहीं गाई गई"); return; }
    saKholo({ v: r[0], a: r[1], d: r[2], T: r[3], n: n, u: "/c/" + n + "/", t: "चिरजा " + n }, id || 0);
  }
  function agli(n) { // अगली ★: चल रही सूची में, जागरण हो तो जागरण के क्रम में (साधारण चिरजा हो तो उसका पेज), वरना सम्राट-क्रम में
    var J = !window.__kcSQ && jagChalu(), ji = J ? J.l.indexOf(n) : -1; if (ji >= 0) { var m = J.l[ji + 1]; return m ? [m, "", !KSPH[m]] : null; }
    var Q = window.__kcSQ, L = Q || KSP.map(function (x) { return [x, ""]; }), i = -1; L.forEach(function (x, j) { if (x[0] === n) i = j; });
    return L[i + 1] || (Q ? null : L[0]);
  }
  function spPoora(S) {
    var m = document.getElementById("samini"); if (S.lp === "p") { saSeek(S, 0); return; } if (!S.n || !m) { toast("🙏 पाठ पूरा हुआ"); return; }
    if (m.querySelector(".spend")) return; var op = document.getElementById("saop"); if (op) op.remove();
    var nx = agli(S.n), b = document.createElement("div"), tm = 0, nm = nx && D && D[nx[0] - 1] ? D[nx[0] - 1].t : ""; b.className = "spend";
    var auto = nx && store.get("spnext", "1") === "1";
    b.innerHTML = '<b>🙏 चिरजा ' + S.n + ' पूरी</b>' + (nx ? '<button type="button" class="spn">' + (auto ? '<i class="gin"></i>' : "") + '<span>अगली ' + (nx[2] ? "" : "★ ") + nx[0] + (nm ? '<small>' + esc(nm) + '</small>' : "") + '</span></button>' : "") + (auto ? '<button type="button" class="spk0">रुकें</button>' : "") + '<button type="button" class="spr">फिर से</button>'; m.insertBefore(b, m.firstChild);
    function go() { clearTimeout(tm); if (window.__kcSA !== S) return; closeSa(); setTimeout(function () { if (nx[2]) goTo("/c/" + nx[0] + "/"); else spGo(nx[0], nx[1], window.__kcSQ); }, 140); } // "वापस" वाला history-कदम पहले हट जाए
    b.querySelector(".spr").onclick = function () { clearTimeout(tm); b.remove(); saSeek(S, 0); };
    if (nx) b.querySelector(".spn").onclick = go;
    if (auto) { tm = setTimeout(function () { if (b.isConnected && S.st === 0) go(); }, 6000); b.querySelector(".spk0").onclick = function () { clearTimeout(tm); this.remove(); var g = b.querySelector(".gin"); if (g) g.remove(); }; }
  }
  /* v69: कहीं से भी एक टैप — आवाज़ और चिरजा का पेज साथ-साथ खुलते हैं; Q = [[चिरजा, वीडियो], …] लगातार वाली सूची */
  function spGo(n, v, Q, t0) {
    window.__kcSQ = Q && Q.length > 1 ? Q : null;
    if (csArt(n)) { openSp(n, v || "", t0); return; }
    window.__kcSPGO = [n, v || "", t0 || 0];
    csLoad(n, KSPH[n]).then(function () { if (!live() || !window.__kcSPGO) return; window.__kcSPGO = 0; openSp(n, v || "", t0); }).catch(function () {});
    softGo("/c/" + n + "/", true);
  }
  function going(b) { b.classList.add("going"); setTimeout(function () { b.classList.remove("going"); }, 7000); }
  docOn("pointerdown", function (e) { var b = e.target.closest && e.target.closest("[data-sp]"); if (b && KSPH[b.getAttribute("data-sp")]) csLoad(+b.getAttribute("data-sp"), KSPH[b.getAttribute("data-sp")]).catch(function () {}); }, { passive: true });
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-sp],[data-sun]"); if (!b || e.ctrlKey || e.metaKey) return;
    e.preventDefault(); e.stopImmediatePropagation(); going(b); var ux = document.querySelector(".usx"); if (ux) ux._c();
    if (b.hasAttribute("data-sun")) { window.__kcSUN = 1; softGo(b.getAttribute("href"), true); return; }
    var n = +b.getAttribute("data-sp"), g = b.closest("#spg"), Q = g ? spDikhe(g) : null, f = function () { spGo(n, b.getAttribute("data-v") || "", Q, +(b.getAttribute("data-t0") || 0)); };
    if (ux) setTimeout(f, 140); else f();
  }, true);
  function spDikhe(g) { return [].filter.call(g.children, function (x) { return !x.hidden; }).map(function (x) { return [+x.getAttribute("data-sp"), x.getAttribute("data-v")]; }); }
  docOn("click", function (e) {
    var c = e.target.closest && e.target, b = c && c.closest(".spb,.spv"), S = window.__kcSA;
    if (b) { e.preventDefault(); openSp(+b.closest("article").getAttribute("data-n"), b.getAttribute("data-v")); return; }
    if (!c || c.closest("a,button") || String(getSelection && getSelection() || "")) return;
    var d = c.closest(".spe [data-ei]"); if (d && S) { saSeek(S, S.T[+d.getAttribute("data-ei")][0] - 0.4); return; }
    var l = c.closest(".lyr[data-sy] .ln[data-l]"); if (!l) return;
    var n = +l.closest("article").getAttribute("data-n"), id = l.getAttribute("data-l").split("-").map(Number);
    if (S && S.n === n) { var x = S.T.filter(function (r) { return r[1] === id[0] && r[2] === id[1]; }); if (x.length) saSeek(S, Math.max(0, x[0][0] - 0.4)); else toast("यह पंक्ति इस रिकॉर्डिंग में नहीं गाई गई"); return; }
    openSp(n, "", id);
  }, true);
  [].forEach.call(document.querySelectorAll("article[data-n]"), function (a) { csTaiyar(a).catch(function () {}); });
  if (window.__kcSPGO) { var spg = window.__kcSPGO; window.__kcSPGO = 0; setTimeout(function () { if (csArt(spg[0]) && !(window.__kcSA && window.__kcSA.n === spg[0])) openSp(spg[0], spg[1], spg[2]); }, 0); }
  if (window.__kcSUN) { window.__kcSUN = 0; setTimeout(function () { var b = saBtn(); if (b) b.click(); }, 0); }
  /* v179 (निर्देश 6): जिस पाठ में गाना साथ चलता है, उसकी पहली पंक्तियाँ ख़ुद पीली होकर दिखाएँ; दबाते ही वहीं से चले. आवाज़ अपने-आप कभी नहीं */
  function peeliJhalak() {
    var b = saBtn() || document.querySelector(".spb"), r = b && document.querySelector(".gr.lyr, .lyr[data-sy], .paper.lyr, .lyr"); if (!r || r._pj) return; r._pj = 1;
    var L = [].filter.call(r.querySelectorAll(".ln"), function (x) { return x.getClientRects().length; }).slice(0, 4); if (!L.length) return;
    var p = document.createElement("button"); p.type = "button"; p.className = "sgb noprint"; p.innerHTML = '<i>★</i><span><b>सुनते हुए पढ़िए</b><small>यहाँ दबाइए, गाना और पाठ साथ चलेंगे</small></span>' + ic("play");
    p.onclick = function () { band(); b.click(); }; r.parentNode.insertBefore(p, r);
    var i = 0, t = 0, n = 0; function band() { clearTimeout(t); n = 99; L.forEach(function (x) { x.classList.remove("sgl"); }); }
    function chal() { if (!live() || n > 1 || window.__kcSA || !r.isConnected) return band(); L.forEach(function (x, k) { x.classList.toggle("sgl", k === i); }); i++; if (i > L.length) { i = 0; n++; } t = setTimeout(chal, 1500); }
    if (matchMedia("(prefers-reduced-motion:reduce)").matches || !window.IntersectionObserver) return;
    var o = new IntersectionObserver(function (E) { if (E[0].isIntersecting) { o.disconnect(); t = setTimeout(chal, 500); } }, { threshold: 1 }); o.observe(L[0]);
    r.addEventListener("click", band, { once: true });
  }
  setTimeout(peeliJhalak, 300);
  /* v180: छँटाई के बटन (टॉप ट्रेंडिंग, पोथीघर): एक समय में एक पट्टी */
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-chn]"); if (!b) return; var g = b.parentNode, k = b.getAttribute("data-chn");
    [].forEach.call(g.children, function (x) { var on = x === b, p = document.querySelector('[data-chp="' + x.getAttribute("data-chn") + '"]'); x.setAttribute("aria-selected", on ? "true" : "false"); if (p) p.hidden = !on; });
    var P = document.querySelector('[data-chp="' + k + '"]'); if (P) duurKi(P); b.scrollIntoView({ block: "nearest", inline: "center", behavior: "smooth" });
  });
  /* "लोगों की पसंद": साइट के ♡ की कुल गिनती (jan/pasand, एडमिन के रिपोर्ट खोलने पर ताज़ा). इसमें किसी का नाम या नंबर नहीं; 5 से कम चीज़ें हों तो दिखे ही नहीं */
  function pasandLao() {
    var T = document.getElementById("trend"), C = window.KC_FB, now = Date.now(); if (!T || !C || !window.fetch) return;
    function lagao(L) {
      L = L.filter(function (x) { return Array.isArray(x) && /^\/[\w\-\/]+$/.test(x[0]) && x[1] && x[2] > 1; }); if (L.length < 5) return;
      T.querySelector('[data-chn="pasand"]').hidden = false;
      T.querySelector('[data-chp="pasand"]').innerHTML = '<div class="hs psd">' + L.map(function (x, i) { return '<a href="' + esc(x[0]) + '"><i class="tkn">' + (i + 1) + '</i><b>' + esc(x[1]) + '</b><small>♥ ' + (+x[2]) + ' लोगों की पसंद</small></a>'; }).join("") + '</div>';
    }
    var s = {}; try { s = JSON.parse(store.get("janpas", "{}")); } catch (x) {} if (s.L) lagao(s.L); if (now - (s.t || 0) < (s.L ? 216e5 : 864e5)) return;
    fetch("https://firestore.googleapis.com/v1/projects/" + C.projectId + "/databases/(default)/documents/jan/pasand?key=" + C.apiKey).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
      var L = null; try { L = JSON.parse(j.fields.t.stringValue); } catch (x) {} store.set("janpas", JSON.stringify({ t: now, L: L })); if (L && !s.L) lagao(L);
    }, function () {});
  }
  /* धीरे चलती पट्टी: बाएँ से दाएँ, आख़िर में लौटे; छूते ही रुके और फिर न चले; कम हलचल माँगने वालों पर नहीं */
  function chalti() {
    var E = document.querySelector(".chal"); if (!E || E._c || !window.IntersectionObserver || matchMedia("(prefers-reduced-motion:reduce)").matches) return; E._c = 1;
    var d = 1, on = false, x = 0, t0 = 0; function ruk() { on = null; }
    ["touchstart", "pointerdown", "wheel", "focusin"].forEach(function (k) { E.addEventListener(k, ruk, { passive: true }); });
    function chal(t) { if (!on || !live() || !E.isConnected) return; var dt = Math.min(50, t - (t0 || t)); t0 = t; x += d * dt * .022; if (x >= E.scrollWidth - E.clientWidth) d = -1; else if (x <= 0) { d = 1; x = 0; } E.scrollLeft = x; requestAnimationFrame(chal); }
    new IntersectionObserver(function (L) { if (on === null) return; var v = L[0].isIntersecting && !document.hidden; if (v && !on) { on = true; t0 = 0; x = E.scrollLeft; requestAnimationFrame(chal); } else if (!v) on = false; }, { threshold: .6 }).observe(E);
  }
  setTimeout(function () { chalti(); pasandLao(); }, 1200);
  /* ---------- मुख्य पेज: ★ की पंक्तियाँ असली चाल से पीली होती हुई ---------- */
  function gaaye() {
    var g = document.getElementById("gaa"), d = document.getElementById("gaad"); if (!g || !d || g._d) return; g._d = 1;
    var J = JSON.parse(d.textContent), L = J[0], now = new Date(), k = Math.floor((now - new Date(now.getFullYear(), 0, 0)) / 864e5) % L.length, i = 0, vis = true, tm = 0, calm = false;
    try { calm = matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) {}
    var bar = g.querySelector(".gat i"), ch = 0;
    function on(c) { [].forEach.call(g.querySelectorAll(".gal p"), function (p, j) { p.classList.toggle("on", j === c); p.style.setProperty("--r", j - c); }); }
    function agla(n) { clearTimeout(tm); g.classList.add("jata"); setTimeout(function () { k = (k + n + L.length) % L.length; put(); g.classList.remove("jata"); step(); }, calm ? 0 : 230); }
    function put() {
      var x = L[k], u = "/c/" + x[0] + "/", h = g.querySelector(".gah"), a = g.querySelector(".gap"), P = g.querySelectorAll(".gal p");
      h.href = a.href = u; a.setAttribute("data-sp", x[0]); a.classList.remove("going"); h.querySelector(".kav").outerHTML = J[1][x[3]]; h.querySelector("b").textContent = x[1]; h.querySelector("small").textContent = x[2]; h.querySelector(".n").textContent = x[0];
      g.querySelector(".gal").classList.toggle("z1", !!x[6]); g.querySelector(".gam").textContent = x[7];
      [].forEach.call(P, function (p, j) { p.textContent = x[4][j]; }); on(0); i = 0; ch = 0;
    }
    function step() {
      clearTimeout(tm); if (!live() || !document.body.contains(g)) return; var q = L[k][5], c = q[i % q.length], ok = vis && !document.hidden;
      if (ok && ch >= q.length) { agla(1); return; } // एक फेरा पूरा: अगली चिरजा अपने-आप
      if (ok) { on(c[0]); i++; ch++; if (bar) bar.style.width = ch / q.length * 100 + "%"; }
      if (!calm) tm = setTimeout(step, ok ? Math.max(620, c[1] * 560) : 900);
    }
    on(0); if (k) put(); step(); seen(g, function (v) { vis = v; });
    g.querySelector(".gan").onclick = function () { agla(1); };
  }
  gaaye();
  /* ---------- /special/: गायक और माँ से छँटाई, सब लगातार ---------- */
  (function () {
    var G = document.getElementById("spg"), F = document.getElementById("spf"); if (!G || !F || G._d) return; G._d = 1;
    var qs = new URLSearchParams(location.search), g = qs.get("g") || "", m = qs.get("m") || "", T = [].slice.call(G.children);
    function put(js) {
      var c = 0;
      T.forEach(function (x) {
        var V = x.getAttribute("data-vs").split("|").map(function (y) { return y.split("~"); }), r = g ? V.filter(function (y) { return y[1] === g; })[0] : V[0], ok = !!r && (!m || x.getAttribute("data-m") === m);
        x.hidden = !ok; if (!ok) return; c++; if (x.getAttribute("data-v") === r[0]) return;
        x.setAttribute("data-v", r[0]); x.querySelector("img").src = "https://i.ytimg.com/vi/" + r[0] + "/mqdefault.jpg"; x.querySelector("em").textContent = r[3]; x.querySelector("small").textContent = r[2];
      });
      [].forEach.call(F.children, function (b) { b.classList.toggle("on", b.hasAttribute("data-g") ? b.getAttribute("data-g") === g : b.getAttribute("data-mm") === m); });
      document.getElementById("spn").textContent = c ? c + " चिरजाएँ" : "इस छँटाई में कोई चिरजा नहीं"; document.getElementById("spall").hidden = !c;
      if (js) try { history.replaceState(history.state, "", "/special/" + (g || m ? "?" + [g && "g=" + g, m && "m=" + m].filter(Boolean).join("&") : "")); navHere(); } catch (e) {}
    }
    F.onclick = function (e) { var b = e.target.closest("button"); if (!b) return; if (b.hasAttribute("data-g")) { g = b.getAttribute("data-g"); if (!g) m = ""; } else m = m === b.getAttribute("data-mm") ? "" : b.getAttribute("data-mm"); put(1); };
    document.getElementById("spall").onclick = function () { var Q = spDikhe(G); if (Q.length) { store.set("spnext", "1"); going(this); spGo(Q[0][0], Q[0][1], Q); } };
    if (g || m) { put(); var on = F.querySelector(".on"); if (on) F.scrollLeft = on.offsetLeft - 16; }
  })();
  function openMini(b) {
    var n1 = +(b.getAttribute("data-n") || 0); if (n1 && !b.__pl && !b.__auto && csArt(n1) && CSJ[n1] && CSJ[n1].some(function (r) { return r[0] === b.getAttribute("data-v"); })) { openSp(n1, b.getAttribute("data-v")); return; }
    var sb = saBtn(); if (sb && sb.getAttribute("data-yv") === b.getAttribute("data-v") && !b.__pl) { openSaath(sb, 0); return; }
    closeSa(); closeAud();
    ga("video_play", { video_id: b.getAttribute("data-v"), chirja: b.getAttribute("data-n") || "", artist: b.getAttribute("data-a") || "" });
    var v = b.getAttribute("data-v"), st0 = +(b.getAttribute("data-s") || 0), k = b.getAttribute("data-k"), a = b.getAttribute("data-a"), n = b.getAttribute("data-n"), t = b.getAttribute("data-t");
    var m = document.getElementById("mini");
    if (!m) { m = document.createElement("div"); m.id = "mini"; m.className = "mini noprint"; document.body.appendChild(m); }
    var sm0 = store.get("minis2", "1") === "1"; m.classList.toggle("sm", sm0);
    var mala = store.get("mala", "0") === "1";
    m.setAttribute("data-n", n || "");
    if (!b.__pl && !b.__auto) window.__kcBad = 0;
    if (!b.__pl) window.__kcPL = null; // हाथ से दूसरा वीडियो → प्लेलिस्ट रुकी
    m._it = vitOf(b); m._ending = 0; var PL = window.__kcPL; // v43: हर नए वीडियो पर गिनती नए सिरे से — पहले प्लेलिस्ट/माला दूसरे वीडियो के बाद रुक जाती थी
    m.innerHTML = '<div class="mh"><span class="mg" aria-label="पकड़कर खिसकाएँ">' + ic("grip") + '</span><span class="mt"></span>' +
      (n ? '<button class="mb ml' + (mala ? " on" : "") + '" type="button" id="minim" aria-label="चिरजा-माला: एक खत्म होते ही अगली" title="चिरजा-माला">' + ic("loop") + '</button>' : "") +
      '<button class="mb' + (isVfav(v) ? " on" : "") + '" type="button" id="minif" aria-label="पसंद के वीडियो में जोड़ें">' + ic("heart") + '</button>' +
      (PL ? '<button class="mb" type="button" id="minin" aria-label="प्लेलिस्ट का अगला">' + ic("next") + '</button>' : "") +
      '<button class="mb" type="button" id="minis" aria-label="छोटा या बड़ा करें">' + ic(sm0 ? "grow" : "shrink") + '</button>' +
      '<a class="mb" href="https://www.youtube.com/watch?v=' + v + (st0 ? '&t=' + st0 + 's' : "") + '" target="_blank" rel="noopener" aria-label="YouTube पर खोलें">↗</a><button class="mb" type="button" id="minix" aria-label="बंद करें">✕</button></div>' +
      '<div class="mrow' + (n ? "" : " no") + '">' + (PL ? '<b class="plc">' + (PL.i + 1) + "/" + PL.l.length + '</b>' : "") + (n ? '<a href="/c/' + esc(n) + '/">' + ic("book") + ' चिरजा ' + esc(n) + ' के बोल ›</a>' : "") + (k ? '<a class="mra" href="/kalakar/' + esc(k) + '/">' + ic("mic") + ' ' + esc(a) + '</a>' : '<span class="mra">' + esc(t || a) + '</span>') + '</div>' +
      '<iframe id="miniif" src="' + ytEmbed(v, st0) + '" title="' + esc(t || a) + '" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>';
    document.documentElement.classList.add("mpopen");
    var ifr = document.getElementById("miniif");
    ifr.onload = function () { try { ifr.contentWindow.postMessage(JSON.stringify({ event: "listening", id: 1, channel: "widget" }), "*"); ["onStateChange", "onError"].forEach(function (x) { ifr.contentWindow.postMessage(JSON.stringify({ event: "command", func: "addEventListener", args: [x], id: 1, channel: "widget" }), "*"); }); } catch (e) {} };
    document.getElementById("minix").onclick = function () { m.remove(); document.documentElement.classList.remove("mpopen"); if (wlM) { try { wlM.release(); } catch (e) {} wlM = null; } };
    document.getElementById("minis").onclick = function () { var sm = !m.classList.contains("sm"); m.classList.toggle("sm", sm); store.set("minis2", sm ? "1" : "0"); this.innerHTML = ic(sm ? "grow" : "shrink"); placeP(m, "minipos"); };
    dragP(m, m.querySelector(".mh"), "minipos");
    document.getElementById("minif").onclick = function () { toggleVfav(m._it); };
    if (PL) document.getElementById("minin").onclick = function () { plNext(); };
    var mb = document.getElementById("minim");
    if (mb) mb.onclick = function () { var on = store.get("mala", "0") !== "1"; store.set("mala", on ? "1" : "0"); mb.classList.toggle("on", on); toast(on ? "🔁 चिरजा-माला चालू — यह खत्म होते ही अगली चिरजा" : "चिरजा-माला बंद"); };
    miniWake();
  }
  function playRow(r, n) { // [वीडियो, कलाकार-पता, नाम, उपाधि, शीर्षक, सुने, समूह, शुरू]
    var f = document.createElement("button"); f.setAttribute("data-v", r[0]); f.setAttribute("data-k", r[1]); f.setAttribute("data-a", r[2]); f.setAttribute("data-t", r[4] || ""); f.setAttribute("data-n", n); if (r[7]) f.setAttribute("data-s", r[7]); f.__auto = 1; openMini(f);
  }
  function miniBad() { // YouTube से हटा या यहाँ रोका हुआ वीडियो: प्लेलिस्ट में अगला; चिरजा में अगले कलाकार की आवाज़
    var m = document.getElementById("mini"); if (!m || m._ending) return; m._ending = 1; window.__kcBad = (window.__kcBad || 0) + 1;
    var v = m._it.v, n = +(m.getAttribute("data-n") || 0), no = "यह वीडियो यहाँ नहीं चल पाया", P = window.__kcPL;
    function yt() { toast(no, "YouTube पर खोलें", function () { window.open("https://www.youtube.com/watch?v=" + v, "_blank", "noopener"); }); }
    if (window.__kcBad > 3) return yt(); // लगातार तीन नहीं चले तो दिक्कत वीडियो की नहीं — पूरी सूची न दौड़े
    if (P && P.i + 1 < P.l.length) { plNext(); toast(no + " — अगला चला रहे हैं"); return; }
    if (P || !n) return yt();
    DP().then(function (DD) {
      var L = DD[n - 1].yv || [], i = -1; L.forEach(function (r, j) { if (r[0] === v) i = j; });
      if (i >= 0 && L[i + 1]) { playRow(L[i + 1], n); toast(no + " — अब " + L[i + 1][2] + " की आवाज़ में"); } else yt();
    }).catch(yt);
  }
  // वीडियो खत्म → चिरजा-माला: अगली चिरजा का सबसे ऊपर वाला वीडियो, और चिरजा-पेज पर हों तो पाठ भी अगला
  winOn("message", function (e) {
    if (!/youtube(-nocookie)?\.com$/.test((e.origin || "").replace(/^https?:\/\//, ""))) return;
    var d, fr = document.getElementById("miniif"); if (!fr || e.source !== fr.contentWindow) return; // सिर्फ़ अभी चल रहा वीडियो, हटाया हुआ नहीं
    try { d = typeof e.data === "string" ? JSON.parse(e.data) : e.data; } catch (x) { return; }
    if (d && d.event === "onError") { miniBad(); return; }
    if (d && (d.info === 1 && d.event === "onStateChange" || d.info && d.info.playerState === 1)) window.__kcBad = 0;
    var ended = d && ((d.event === "onStateChange" && d.info === 0) || (d.event === "infoDelivery" && d.info && d.info.playerState === 0));
    if (!ended) return;
    var m0 = document.getElementById("mini");
    if (m0 && window.__kcPL && !m0._ending) { m0._ending = 1; plNext(); return; }
    var m = document.getElementById("mini"); if (!m || store.get("mala", "0") !== "1" || m._ending) return;
    var n = +(m.getAttribute("data-n") || 0); if (!n) return;
    m._ending = 1;
    DP().then(function (DD) {
      for (var j = n; j < DD.length; j++) {
        var c = DD[j], yv = (c.yv || []).filter(function (r) { return r[6] !== "अन्य"; });
        if (!yv.length) yv = c.yv || [];
        if (yv.length) {
          playRow(yv[0], c.n); toast("अगली: चिरजा " + c.n);
          if (/^\/c\/\d+\/?$/.test(location.pathname)) softGo("/c/" + c.n + "/", true);
          return;
        }
      }
      toast("🙏 चिरजा-माला पूरी");
    }).catch(function () { m._ending = 0; });
  });
  // साथ चलता प्लेयर: प्लेयर खुला हो तो साइट के अंदर के लिंक पर पूरा पेज रीलोड नहीं, सिर्फ़ #app बदलता है
  function softGo(url, push) {
    pothiKhul(); return fetch(url, { credentials: "same-origin" }).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (h) {
      pothiBand(); var d = new DOMParser().parseFromString(h, "text/html"), na = d.getElementById("app"), oa = document.getElementById("app");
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
    if (a.closest(".usx,.shs")) return; // खिड़की अपना लिंक खुद सँभालती है (ovLinks)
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
    var ux = document.querySelector(".usx"); if (ux && ux.contains(b)) { var uq = ux.querySelector("#uq"); if (uq && uq.value.trim().length > 1) recent(uq.value.trim()); ux._c(); }
    openMini(b);
  }, true);
  function related(c) { // v41: build.py के related() जैसा ही
    var t = c.tags[0], L = D.filter(function (x) { return x.tags[0] === t; }), i = L.indexOf(c), seen = {}, sg = [], sm = [], j;
    (c.yv || []).slice().sort(function (a, b) { return (a[6] === "अन्य") - (b[6] === "अन्य"); }).forEach(function (v) { if (!seen[v[1]]) { seen[v[1]] = 1; sg.push(v); } });
    for (j = 1; j <= Math.min(3, L.length - 1); j++) sm.push(L[(i + j) % L.length]);
    return '<section class="jud noprint"><h3>इससे जुड़ा</h3>' +
      (sg.length ? '<div class="chips judk">' + sg.slice(0, 10).map(function (v) { return '<a class="chip" href="/kalakar/' + v[1] + '/">🎤 ' + esc(v[2]) + '</a>'; }).join("") + '</div>' : "") +
      (sm.length ? '<ul class="list card">' + sm.map(function (x) { return crow(x, nvid(x)); }).join("") + '</ul>' : "") +
      '<div class="duo"><a class="dcard" href="' + turl(t) + '"><b>' + dn(t) + '</b><small>सभी चिरजाएँ, कलाकार, वीडियो</small></a><a class="dcard" href="/sahitya/isardas-ji/deviyaan/"><b>देवियांण</b><small>महात्मा ईसरदास जी</small></a></div></section>';
  }
  function lsnRow(c, n) { // v40.1: पाठ के ऊपर खुली वीडियो-पट्टी — ज़्यादा सुने पहले (क्रम बिल्ड में)
    var l = c.yv || []; if (!l.length) return "";
    return '<div class="bhj vtop noprint" id="bhj' + n + '"><div class="bhh">सुनें <small>' + l.length + ' वीडियो</small></div><div class="bjr">' +
      l.map(function (v) { return bjCard(v, n, c.sy && c.sy.v.some(function (y) { return y[0] === v[0]; })); }).join("") + '</div></div>';
  }
  function spx(c) { // build.py के spx() से अक्षरशः एक जैसा
    if (!c.sy) return ""; var V = c.sy.v, o = [], d = {}; d[V[0][2]] = 1;
    V.slice(1).forEach(function (y) { if (!d[y[2]] && o.length < 4) { d[y[2]] = 1; o.push('<button class="spv" type="button" data-v="' + y[0] + '">' + kav(y[2], y[0], "kav") + esc(y[1]) + '</button>'); } });
    return '<div class="spx noprint"><button class="spb" type="button" data-v="' + V[0][0] + '">' + kav(V[0][2], V[0][0], "kav") + '<span><b>★ साथ गाएँ</b><small>' + esc(V[0][1]) + '</small></span><i class="pb">' + ic("play") + '</i></button>' + (o.length ? '<div class="spvs">' + o.join("") + '</div>' : "") + '<p>किसी भी पंक्ति को दबाइए, वहीं से बजेगी</p></div>';
  }
  function bhul(n) { return '<a class="bhul noprint" href="https://wa.me/919509553600?text=' + encodeURIComponent("जय माता जी री सा, चिरजा " + n + " में यह सुधार चाहिए: ") + '" target="_blank" rel="noopener">पाठ में कोई भूल दिखे तो बताइए ›</a>'; } // build.py जैसा
  function xtraHTML(c, n) { return related(c) + koshMore(c); }
  function xsum(c) { return "कलाकार और जुड़ी चिरजाएँ"; }
  function nb(h) { return h.replace(/^([^<\n]*?)([^\s<]{0,16}\s?[॥।|]+\s*(?:[०-९\d]+|टेर|टरे)\s*[॥।|]+)(\s*)$/, '$1<span class="nb">$2</span>$3'); } // build.py का _NB
  function chirjaArticle(n, first) { // build.py के article() से अक्षरशः एक जैसा; बाद में जुड़ी चिरजाओं की जुड़ी चीज़ें बंद खाने में
    var c = D[n - 1], k = 0, ind = c["in"] || [], a = document.createElement("article");
    a.setAttribute("data-n", n);
    a.innerHTML = '<div class="ahead"><span class="n">' + n + '</span><div class="at"><h2 class="ctitle">' + esc(c.t) + '</h2></div><span class="abar"><span class="dtags">' + c.tags.map(function (t) { return '<a href="' + turl(t) + '">' + dn(t) + ' ›</a>'; }).join("") + '</span>' +
      '<button class="ib" type="button" data-a="pm" aria-label="पाठ-मोड: बड़े अक्षर, एक-एक अंतरा">' + ic("full") + '</button><button class="ib wa" type="button" data-a="wa" aria-label="WhatsApp पर भेजें">' + WASVG + '</button>' +
      '<button class="ib" type="button" data-sh="sheet" aria-label="शेयर — लिंक, QR, दूसरे ऐप">' + ic("share") + '</button><a class="ib pdfi" href="/pdf/c/' + n + '.pdf" download aria-label="PDF डाउनलोड">' + ic("pdf") + '</a>' +
      '<button class="ib fvb" type="button" data-fu="/c/' + n + '/" data-t="चिरजा ' + n + ': ' + esc(c.t) + '" data-s="चिरजा · ' + esc(c.tags.join(", ")) + '" aria-label="पसंद">' + ic("heart") + '</button></span></div>' +
      spx(c) + lsnRow(c, n) + '<div class="lyr"' + (c.sy ? ' data-sy="' + c.sy.h + '"' : "") + '><div class="paper">' + c.s.map(function (s, si) {
        return '<div class="st' + (s.k === "टेर" ? " tek" : "") + '">' + (s.h || (s.k === "दोहा" ? ["दोहा"] : [])).map(function (x) { return '<div class="h">' + esc(x) + '</div>'; }).join("") +
          s.l.map(function (l, li) { return '<div class="ln' + (ind[k++] ? " in" : "") + '" data-l="' + si + "-" + li + '"><span>' + nb(esc(l)) + '</span></div>'; }).join("") + '</div>';
      }).join("") + '</div></div>' + (c.rh || "") + bhul(n) + '<details class="xtra noprint"' + (first ? ' open=""' : "") + '><summary>' + xsum(c) + '</summary><div class="xb">' + (first ? xtraHTML(c, n) : "") + '</div></details>';
    paintFav(a); csTaiyar(a).catch(function () {});
    return a;
  }
  var RDOFF = null;
  function reader(n, hl) {
    stopReader();
    var flow = document.getElementById("flow"), first = flow && flow.children.length === 1 ? flow.querySelector('article[data-n="' + n + '"]') : null, T0 = first ? document.title : "", tot = D ? D.length : +((flow && flow.getAttribute("data-total")) || 65), keys = [];
    for (var i0 = 1; i0 <= tot; i0++) keys.push("/c/" + i0 + "/");
    if (!first) {
      app.innerHTML = hdr('href="/chirja/" data-go aria-label="सूची"', "चिरजा " + n) +
        '<div class="terbar noprint" id="tb"><b>टेर</b><div class="tm" id="tm"></div></div>' +
        '<div class="wrap"><div id="flow" data-total="' + tot + '"></div><div class="fend">जय माँ करणी · सभी ' + tot + ' चिरजाएँ पूरी 🙏</div>' + FOOT + '</div>';
      flow = document.getElementById("flow");
    }
    var tm = document.getElementById("tm"), h1 = document.querySelector(".top h1"), tb = document.getElementById("tb"), hd = document.querySelector(".top");
    FL = Flow({
      box: flow, keys: keys, start: n - 1, name: "lastc", initialEl: first,
      render: function (i) { return DP().then(function () { return chirjaArticle(i + 1, i + 1 === n); }); },
      label: function (i) { return '<b>चिरजा ' + (i + 1) + '</b><small>' + (i + 1) + '/' + tot + '</small>'; },
      text: function (i) { return "चिरजा " + (i + 1); },
      onCur: function (i, el) { // नाम और टेर पेज से ही — data आने का इंतज़ार नहीं
        var t = el.querySelector(".ctitle").textContent, ls = el.querySelectorAll(".st.tek .ln");
        h1.textContent = "चिरजा " + (i + 1); document.title = T0 && i === n - 1 ? T0 : "चिरजा " + (i + 1) + " — " + t + " | करणी माता चिरजा लिरिक्स";
        tm.innerHTML = ls.length ? [].map.call(ls, function (x) { return esc(x.textContent); }).join("<br>") : esc(t);
      },
      ready: function () {
        if (hl) { var el = flow.querySelector('[data-n="' + n + '"] [data-l="' + hl + '"]'); if (el) { el.classList.add("hl"); setTimeout(function () { el.scrollIntoView({ block: "center" }); }, 60); } }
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
    if (RDOFF) RDOFF(); RDOFF = winOn("scroll", function () { if (!tRaf) tRaf = requestAnimationFrame(terShow); }, { passive: true });
    flow.onclick = function (e) {
      var la = e.target.closest("a.lall"); if (la) { e.preventDefault(); var bt = document.getElementById(la.getAttribute("href").slice(1)), xt = la.closest("article").querySelector(".xtra"); if (xt && !xt.open) { xt.open = true; setTimeout(function () { la.click(); }, 120); return; } if (bt) window.scrollTo(0, bt.getBoundingClientRect().top + window.scrollY - 100); return; }
      var b = e.target.closest("[data-a]"); if (!b) return;
      var m = +b.closest("article").getAttribute("data-n"), act = b.getAttribute("data-a");
      DP().then(function () {
        if (act === "pm") return pathMode(m);
        SH(function (S) { var it = S.chirja(m); if (act === "wa") { ga("share", { method: "whatsapp", item_id: it.u }); S.whatsapp(S.naya(it)); } else copyText(S.patra(it, 1)).then(function () { toast("पाठ और लिंक कॉपी हो गया, कहीं भी पेस्ट करें"); }); });
      }, function () { toast("नेट जाँचकर फिर दबाएँ"); });
    };
    applyPrefs(); wake();
    if (new URLSearchParams(location.search).get("path") === "1") DP().then(function () { pathMode(n); }, function () {});
  }

  /* ---------- 📺 पाठ-मोड: एक बार में एक अंतरा, अगली पंक्ति की झलक ---------- */
  function pathMode(n) {
    var c = D[n - 1], ask = false, rep = store.get("pmter", "1") === "1", pfs = +store.get("pfs", "34"), i = 0, seq = [];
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
        '<button data-a="g" class="' + (ask ? "on" : "") + '" aria-label="दूसरी चिरजा का नंबर">नंबर</button><button data-a="m" aria-label="अक्षर छोटे">A−</button><button data-a="p" aria-label="अक्षर बड़े">A+</button><button data-a="t" class="' + (rep ? "on" : "") + '" aria-label="हर अंतरे के बाद टेर">टेर</button><button data-a="x" aria-label="बंद करें">✕</button></div>' +
        (ask ? '<form class="pmg"><input type="number" inputmode="numeric" min="1" max="' + D.length + '" placeholder="1–' + D.length + '" aria-label="चिरजा नंबर"><button data-a="go">खोलें</button></form>' : "") +
        '<div class="pb' + (cur.s.k === "टेर" ? " tk" : "") + '"><div class="lab">' + (cur.lab ? esc(cur.lab) + ' · ' : "") + (i + 1) + '/' + seq.length + '</div>' +
        cur.s.l.map(function (l) { return '<p class="pl">' + esc(l) + '</p>'; }).join("") + '</div>' +
        '<div class="nx">' + (nx ? '<i>अगला' + (nx.lab ? ' (' + esc(nx.lab) + ')' : "") + ':</i> ' + esc(nx.s.l[0]) : '<i>— पूर्ण —</i> जय माँ करणी 🙏') + '</div>' +
        '<div class="tz l" data-a="prev"></div><div class="tz r" data-a="next"></div><div class="pg"><span style="width:' + ((i + 1) / seq.length * 100) + '%"></span></div>';
    }
    function close() { if (!el.parentNode) return; el.remove(); document.body.style.overflow = ""; offKey(); offFs(); ovShut(close); try { if (document.fullscreenElement) document.exitFullscreen(); } catch (e) {} }
    function go_(d) { i = Math.max(0, Math.min(seq.length - 1, i + d)); draw(); }
    function jump() { // नंबर डिब्बे से दूसरी चिरजा
      var v = parseInt((el.querySelector(".pmg input") || {}).value, 10); if (!(v >= 1 && v <= D.length)) { toast("1 से " + D.length + " तक नंबर डालें"); return; }
      n = v; c = D[n - 1]; i = 0; ask = false; build(); draw();
    }
    function key(e) {
      if (e.target && e.target.tagName === "INPUT") { if (e.key === "Enter") { e.preventDefault(); jump(); } return; }
      if (["ArrowRight", "ArrowDown", "PageDown", " ", "Enter"].indexOf(e.key) >= 0) { e.preventDefault(); go_(1); }
      else if (["ArrowLeft", "ArrowUp", "PageUp"].indexOf(e.key) >= 0) { e.preventDefault(); go_(-1); }
      else if (e.key === "Escape") close();
    }
    var offKey = docOn("keydown", key), offFs = docOn("fullscreenchange", function () { if (!document.fullscreenElement && el._fs) close(); else if (document.fullscreenElement) el._fs = 1; });
    ovOpen(close);
    el.addEventListener("click", function (e) {
      if (e.target.closest(".pmg") && e.target.getAttribute("data-a") !== "go") return;
      e.preventDefault();
      var a = e.target.getAttribute("data-a") || (e.target.closest(".pb,.nx") ? "next" : "");
      if (a === "next") go_(1); else if (a === "prev") go_(-1);
      else if (a === "x") close();
      else if (a === "g") { ask = !ask; draw(); var pi = el.querySelector(".pmg input"); if (pi) pi.focus(); }
      else if (a === "go") jump();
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

  /* v140: पूरी साइट एक साथ फ़ोन में उतारना बंद (विक्रम जी: "जो देखना चाहिए वही आए, बाकी मेरी वेबसाइट पर"). जिनके फ़ोन में पुराना बंडल है, वह sw.js मिटाता है */
  if (store.get("pack", "")) { store.set("pack", ""); store.set("packt", ""); }
  /* v140: लंबी आड़ी पट्टी के बाकी कार्ड तभी, जब कोई उसे खिसकाए (tools/patti.py) */
  document.addEventListener("scroll", function (e) {
    var p = e.target, k = p && p.getAttribute && p.getAttribute("data-pt"); if (!k || p.scrollLeft < 16) return;
    p.removeAttribute("data-pt"); fetch("/patti/" + k + ".json").then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (L) { p.insertAdjacentHTML("beforeend", L.join("")); duurKi(); try { decorateSah(p); } catch (x) {} }).catch(function () { p.setAttribute("data-pt", k); });
  }, true);
  /* v140: पाठ की नक़ल हो तो रचना और साइट का नाम साथ जाए */
  document.addEventListener("copy", function (e) {
    var t = String(getSelection()), n = e.target; if (t.length < 60 || !e.clipboardData || (n && n.closest && n.closest("input,textarea,[contenteditable]"))) return;
    e.clipboardData.setData("text/plain", t + "\n\nमूल पाठ: " + document.title.split(" | ")[0] + "\n" + location.origin + location.pathname); e.preventDefault();
  });
  function offlinePage() { // service worker ने /offline/ दिया: नंबर, पहले देखे पेज, नेट लौटते ही असली पेज
    var f = document.getElementById("nf"), box = document.getElementById("offp");
    if (f) f.onsubmit = function (e) { e.preventDefault(); var n = parseInt(document.getElementById("ni").value, 10); if (n >= 1 && n <= __N__) nav("/c/" + n + "/"); else toast("1 से __N__ तक नंबर डालें"); };
    winOn("online", function () { location.reload(); });
    if (!box || !("caches" in window)) return;
    Promise.all(["kc-pages", "kc-keep"].map(function (k) { return caches.open(k).then(function (c) { return c.keys().then(function (ks) { return Promise.all(ks.slice(-40).filter(function (r) { return !/\.pdf|\/c\/|\/offline\//.test(r.url); }).map(function (r) { return c.match(r).then(function (x) { return x.text(); }).then(function (t) { var m = t.match(/<title>([^<|]*)/), u = new URL(r.url).pathname; return m && [u, m[1].split(" — ")[0].trim()]; }); })); }); }); })).then(function (A) {
      var seenU = {}, L = A[0].concat(A[1]).filter(function (x) { return x && x[0] !== "/" && !seenU[x[0]] && (seenU[x[0]] = 1); }).reverse().slice(0, 24);
      if (L.length) box.innerHTML = '<h2 class="sec">' + ic("book") + ' ये पेज भी फ़ोन में हैं</h2><ul class="list card">' + L.map(function (x) { return '<li><a href="' + esc(x[0]) + '"><span class="n">' + ic(/^\/sahitya/.test(x[0]) ? "book" : /^\/mata/.test(x[0]) ? "temple" : /^\/kalakar/.test(x[0]) ? "mic" : "list") + '</span><span><span class="t">' + x[1] + '</span></span><i class="cv">›</i></a></li>'; }).join("") + '</ul>';
    }).catch(function () {});
  }

  function route() {
    markTab(); setTimeout(showInstall, 0);
    if (document.querySelector("[data-sahitya]")) return;
    if (!D) { DP().then(route, function () { if (!document.querySelector("[data-home],[data-offline]")) location.reload(); }); return; }
    var p = location.pathname, m = p.match(/^\/c\/(\d+)\/?$/);
    if (m && +m[1] >= 1 && +m[1] <= D.length) {
      var l = new URLSearchParams(location.search).get("l");
      reader(+m[1], l);
    } else if (/^\/about\/?$/.test(p)) about();
    else if (/^\/chirja\/?$/.test(p)) chirjaList();
    else if (p === "/" && !document.querySelector("[data-home]")) location.reload();
    else if (p === "/") landing();
    else if (document.querySelector("[data-offline]")) offlinePage();
    else chirjaList();
  }

  /* ---------- साहित्य: पेज पहले से बने हैं, सिर्फ़ बटन चलाने हैं ---------- */
  /* ---------- साहित्य: अर्थ छुपे/दिखें (पाठक साहित्य की तरह पढ़े, चाहे तो अर्थ खोले) ---------- */
  /* v140: अर्थ कितना दिखे — "सिर्फ़ मूल" (0), "भावार्थ" (b), "पूरा अर्थ" (1). ui.arpt() की पट्टी; एक बार चुना तो हर रचना पर वही. हरिरस, देवियांण (data-nitya) की याद अलग और वे छिपे खुलते हैं */
  function arVal(p) { var n = !p || p.hasAttribute("data-nitya"); return store.get(n ? "arth" : "arq", n ? "0" : "b"); } // v202: शुरू में सिर्फ़ अर्थ; शब्द, कथा और टीका बंद
function arRang() { [].forEach.call(document.querySelectorAll(".arp"), function (p) { var v = arVal(p), B = p.querySelectorAll("[data-arth]"); [].forEach.call(B, function (x) { x.setAttribute("aria-checked", v === "1" || v === "b" && (B.length < 2 || x.getAttribute("data-arth") === "b") ? "true" : "false"); }); }); }
  function arthOn() { return arVal(document.getElementById("arb")) !== "0"; }
  function applyArth(root) {
    var on = arthOn(); arRang();
    [].forEach.call((root || document).querySelectorAll("details.arth"), function (d) { d.open = on; });
  }
  function applyArt2() { // कोश और पुरानी रचनाएँ: अर्थ छंद के नीचे; "सिर्फ़ मूल" में भी हर छंद के पास "अर्थ" का छोटा बटन
    var v = store.get("arq", "b"), H = document.documentElement.classList; H.toggle("noar", v === "0"); H.toggle("arbh", v === "b"); H.toggle("arsb", v === "1"); arRang();
    [].forEach.call(document.querySelectorAll(".gr .mtl.khul"), function (x) { x.classList.remove("khul"); });
    [].forEach.call(document.querySelectorAll(".gr .gc"), function (g) {
      var n = g.nextElementSibling, x = g.querySelector(".arx"); if (!n || !n.classList.contains("mtl")) return;
      var aur = n.nextElementSibling, chahiye = v === "0"; // v202: "शब्द और प्रसंग" हर छंद पर नहीं, ऊपर के एक बटन से
      if (!chahiye) { if (x) x.remove(); return; }
      if (!x) { x = document.createElement("button"); x.type = "button"; x.className = "arx noprint"; g.appendChild(x); }
      x.setAttribute("aria-expanded", "false"); x.textContent = v === "0" ? "अर्थ" : "शब्द और प्रसंग";
    });
    kwSab();
  }
  /* v142: शब्द दबाओ, अर्थ पाओ. छंद के नीचे लिखे "कठिन शब्द" से वही शब्द मूल पंक्ति में ढूँढकर बिंदु-रेखा; दबाने पर वहीं अर्थ. पाठ का अक्षर नहीं बदलता, सिर्फ़ घेरा लगता है; अर्थ बंद हो तब भी चलता है */
  var DV = /[\u0900-\u0963\u0970-\u097F\u0A80-\u0AFF]/, KWN = 0;
  function kwJodo(gc, T) { // T: [[शब्द, अर्थ]]
    if (gc._kw) return; gc._kw = 1; var W = document.createTreeWalker(gc, 4), N = [], t;
    while ((t = W.nextNode())) if (!t.parentNode.closest("a,button,.kw,sup")) N.push(t);
    T.sort(function (a, b) { return b[0].length - a[0].length; }).forEach(function (w) {
      for (var i = 0; i < N.length; i++) {
        var s = N[i].nodeValue, p = -1; while ((p = s.indexOf(w[0], p + 1)) >= 0) {
          var z = p + w[0].length; if (p && DV.test(s[p - 1])) continue; if (z < s.length && DV.test(s[z])) { if (w[0].length < 3) continue; while (z < s.length && DV.test(s[z])) z++; if (z - p > w[0].length + 4) continue; }
          var a = N[i].splitText(p), b = a.splitText(z - p), k = document.createElement("span"); k.className = "kw"; k.setAttribute("role", "button"); k.tabIndex = 0; k._a = w; a.parentNode.insertBefore(k, a); k.appendChild(a); N.splice(i + 1, 0, b); KWN++; return;
        }
      }
    });
  }
  function kwSab() {
    [].forEach.call(document.querySelectorAll(".gr .gc"), function (g) {
      for (var n = g.nextElementSibling; n && n.classList.contains("mtl"); n = n.nextElementSibling) if (n.classList.contains("sr-s")) {
        var T = n.textContent.replace(/^[^:]*:\s*/, "").split(" · ").map(function (x) { var i = x.indexOf(" = "); return i > 0 ? [x.slice(0, i).trim(), x.slice(i + 3).trim()] : 0; }).filter(function (x) { return x && x[0]; }); if (T.length) kwJodo(g, T);
      }
    });
    var A = document.querySelector(".arp"); A = A && (A.closest(".artg") || A); if (KWN && A && !store.get("kwd", "") && !document.querySelector(".kwh")) A.insertAdjacentHTML("afterend", '<p class="kwh">बिंदु वाली रेखा का <u>शब्द</u> दबाइए, अर्थ वहीं खुलेगा</p>');
  }
  function kwBand() { var b = document.getElementById("kwb"); if (b) b.remove(); var o = document.querySelector(".kw.on"); if (o) o.classList.remove("on"); }
  function kwKholo(k) {
    var on = k.classList.contains("on"); kwBand(); if (on) return; k.classList.add("on"); store.set("kwd", "1"); var h = document.querySelector(".kwh"); if (h) h.remove();
    var b = document.createElement("div"); b.id = "kwb"; b.setAttribute("role", "status"); b.innerHTML = "<b></b><span></span>"; b.firstChild.textContent = k._a[0]; b.lastChild.textContent = k._a[1]; document.body.appendChild(b);
    var r = k.getClientRects()[0], w = b.offsetWidth, x = Math.max(10, Math.min(innerWidth - w - 10, r.left + r.width / 2 - w / 2)), neeche = r.top < 170; b.style.left = x + scrollX + "px"; b.style.top = (neeche ? r.bottom + 9 : r.top - b.offsetHeight - 9) + scrollY + "px"; b.classList.toggle("nc", neeche); b.style.setProperty("--tr", r.left + r.width / 2 - x + "px");
  }
  docOn("click", function (e) { var k = e.target.closest && e.target.closest(".kw"); if (k) { e.preventDefault(); e.stopPropagation(); kwKholo(k); } else if (!(e.target.closest && e.target.closest("#kwb"))) kwBand(); });
  docOn("keydown", function (e) { if (e.key === "Escape") kwBand(); else if ((e.key === "Enter" || e.key === " ") && e.target.classList && e.target.classList.contains("kw")) { e.preventDefault(); kwKholo(e.target); } });
  docOn("click", function (e) {
    var x = e.target.closest && e.target.closest(".arx"); if (x) { e.preventDefault(); e.stopPropagation(); var o = x.getAttribute("aria-expanded") !== "true", n = x.closest(".gc").nextElementSibling; x.setAttribute("aria-expanded", o ? "true" : "false"); while (n && n.classList.contains("mtl")) { n.classList.toggle("khul", o); n = n.nextElementSibling; } return; }
    var b = e.target.closest && e.target.closest("[data-arth]"), p = b && b.closest(".arp"); if (!p) return;
    var G = document.querySelectorAll(".gr .gc,.rc,.mool"), i = 0, el = p, U = p.getBoundingClientRect().bottom + 4; while (i < G.length && G[i].getBoundingClientRect().bottom < U) i++; if (i && G[i]) el = G[i]; // जो छंद सामने है, वह अपनी जगह रहे
    var y = el.getBoundingClientRect().top, th = function () { scrollBy(0, el.getBoundingClientRect().top - y); };
    var K = b.getAttribute("data-arth"), V = arVal(p), do_ = p.querySelectorAll("[data-arth]").length > 1;
    store.set(p.hasAttribute("data-nitya") ? "arth" : "arq", K === "b" ? (V === "0" ? "b" : "0") : do_ ? (V === "1" ? "b" : "1") : V !== "0" ? "0" : "b"); applyArth(); applyArt2(); var P = applyArtJ(); if (P) P.then(th); th();
  });
  docOn("click", function (e) {
    if (!e.target.closest || !document.querySelector("[data-sahitya]")) return;
    var m = e.target.closest(".mool");
    if (m && !e.target.closest("a")) { var d = m.parentNode.querySelector("details.arth"); if (d) { d.open = !d.open; if (d.open) setTimeout(function () { d.scrollIntoView({ behavior: "smooth", block: "nearest" }); }, 30); } }
  });
  function sahityaFlow() {
    var box = document.querySelector("[data-flow]"); if (!box || !window.fetch || !window.DOMParser) return;
    fetch(box.getAttribute("data-flow")).then(function (r) { return r.json(); }).then(function (F) {
      var keys = F.items.map(function (x) { return x.u; }), start = keys.indexOf(box.getAttribute("data-cur"));
      if (start < 0) return;
      document.body.classList.add("flowing");
      var h1 = document.querySelector(".top h1"), hs = document.querySelector(".top .hsub"), T0 = document.title;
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
        label: function (i) { return '<b>' + esc(F.items[i].t) + '</b><small>' + (i + 1) + '/' + keys.length + '</small>'; },
        text: function (i) { return F.items[i].t; },
        onCur: function (i) {
          if (h1) h1.textContent = F.items[i].t;
          if (hs) hs.textContent = F.book;
          document.title = i === start ? T0 : F.items[i].t + " — " + F.book + " | साहित्य";
          [].forEach.call(document.querySelectorAll(".grid a"), function (a) { a.classList.toggle("on", a.getAttribute("href") === keys[i]); });
        }
      });
    }).catch(function () {});
  }
  function sahitya() {
    var b = function (id) { return document.getElementById(id); }; applyPrefs(); lipiLagao(); applyArth(); applyArt2(); applyArtJ(); decorateSah(); sahityaFlow();
    var sheet = null;
    function closeSheet() { if (sheet) { sheet.remove(); sheet = null; ovShut(closeSheet); } }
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
        document.body.appendChild(sheet); ovOpen(closeSheet); return;
      }
      var sl = sheet && e.target.closest(".sl"); if (sl) { e.preventDefault(); var tt = document.getElementById(sl.getAttribute("href").slice(1)), dd = tt && tt.closest("details"); closeSheet(); if (dd) dd.open = true; if (tt) setTimeout(function () { tt.scrollIntoView({ block: "center" }); }, 60); return; }
      if (sheet && (!sheet.contains(e.target) || e.target.closest(".sx"))) closeSheet();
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
    if (P.i + 1 >= P.l.length) { window.__kcPL = null; toast("🙏 सूची पूरी हुई"); return; }
    plPlay(P.l, P.i + 1);
  }
  function pasand() {
    var box = document.getElementById("pasand");
    var tab = store.get("ptab", vfavs().length ? "v" : "p");
    function vrow(f, i) { // v43: पूरी पंक्ति दबाने पर वहीं से चले; ↑ ✕ अलग और बड़े
      var sub = [f.k || f.n ? f.a : "", f.n ? "चिरजा " + f.n : ""].filter(Boolean).join(" · "), nm = f.t || "चिरजा";
      return '<li class="pv"><button class="pvp" type="button" data-pv="play" data-i="' + i + '" aria-label="चलाएँ: ' + esc(nm) + '"><span class="pvi"><img src="https://i.ytimg.com/vi/' + esc(f.v) + '/mqdefault.jpg" alt="" loading="lazy">' + ic("play") + '</span><span class="pvx"><b>' + esc(nm) + '</b>' + (sub ? '<small>' + esc(sub) + '</small>' : "") + '</span></button>' +
        '<span class="pvb">' + (i ? '<button type="button" data-pv="up" data-i="' + i + '" aria-label="ऊपर करें">↑</button>' : "") + '<button type="button" data-pv="del" data-i="' + i + '" aria-label="हटाएँ">✕</button></span></li>';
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
        h += V.length ? '<div class="pplay"><button type="button" data-pv="all">▶ सब चलाएँ</button><button type="button" data-pv="mix">' + ic("mix") + ' मिलाकर चलाएँ</button></div><ul class="pvl">' + V.map(vrow).join("") + "</ul><p class=\"intro\" style=\"font-size:13px\">एक वीडियो खत्म होते ही अगला अपने-आप चलेगा। " + (me() ? "यह सूची आपके खाते में सुरक्षित है।" : "यह सूची इसी फ़ोन में है — खाता बनाने पर दूसरे फ़ोन में भी मिलेगी।") + "</p>"
          : '<div class="pempty"><div style="font-size:40px">♡</div><p>अभी कोई वीडियो नहीं जुड़ा।<br>किसी भी चिरजा-वीडियो के कोने में ♡ दबाइए, या चलते वीडियो की पट्टी पर ♡ — वह यहाँ आ जाएगा और आपकी अपनी प्लेलिस्ट बन जाएगी।</p></div>';
      } else {
        h += P.length ? [["c", "diya", "चिरजा-पाठ"], ["s", "book", "साहित्य"], ["k", "books", "ज्ञान-कोश"]].filter(function (x) { return g[x[0]].length; }).map(function (x) { return '<h3 class="sec">' + ic(x[1]) + ' ' + x[2] + ' <small>' + g[x[0]].length + '</small></h3><ul class="list klist">' + g[x[0]].map(prow).join("") + "</ul>"; }).join("")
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
      else if (k === "del") { var gone = V.splice(i, 1)[0]; vsave(V); draw(); paintVfav(); toast("हटाया", "वापस लाएँ", function () { var W = vfavs(); if (!isVfav(gone.v)) { W.splice(i, 0, gone); vsave(W); draw(); paintVfav(); } }); }
    });
    docOn("click", function (e) { if (e.target.closest && e.target.closest("button.fv")) setTimeout(draw, 0); });
  }
  /* ---------- 📚 ज्ञान-कोश: वीडियो टैप पर ही लोड, खोज, कवि-छँटाई ---------- */
  function kosh() {
    docOn("click", function (e) {
      var y = e.target.closest && e.target.closest("button.yt:not(.bj)");
      if (!y) return;
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + y.getAttribute("data-v") + "?autoplay=1&rel=0";
      f.className = "ytf"; f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen"; f.allowFullscreen = true; f.title = y.getAttribute("aria-label") || "वीडियो";
      y.replaceWith(f);
    });
    var kf = document.querySelector(".kf");
    if (kf) kf.addEventListener("input", function () {
      var q = kf.value.trim(), L = kf._L || (kf._L = [].map.call(document.querySelectorAll(".kfl li"), function (li) { var e = mk(li.querySelector(".t").textContent); e.li = li; e.o = 0; return e; })), hit = q ? find(L, qk(q)).map(function (r) { return r.e; }) : L;
      L.forEach(function (e) { e.li.hidden = hit.indexOf(e) < 0; });
    });
    gaon(); kaviKosh();
    var kq = document.getElementById("kq"), out = document.getElementById("kres"), K = null, t = null;
    if (!kq) return;
    function run() {
      var q = kq.value.trim(); if (q.length < 2) { out.innerHTML = ""; return; }
      var hits = find(K, qk(q)), n = hits.length;
      out.innerHTML = '<div class="box"><div class="khead">' + (n ? n + " मिले" : "कुछ नहीं मिला — दूसरा शब्द लिखें") + '</div><ul class="list klist">' + hits.slice(0, 80).map(function (r) { return kRow(r.e.x); }).join("") + "</ul></div>"; paintFav(out);
    }
    kq.addEventListener("input", function () {
      clearTimeout(t);
      t = setTimeout(function () {
        if (K) return run();
        getJ("/kosh.json").then(function (d) { K = d.map(function (x, i) { var e = mk(x[0] + " " + x[1] + " " + x[2]); e.x = x; e.o = i; return e; }); run(); }).catch(function () { out.innerHTML = '<p class="intro">खोज के लिए नेट चाहिए।</p>'; });
      }, 180);
    });
  }
  function kaviKosh() { // v79: कवि कोश की खोज; ?q= से सीधे भी (गाँव, शाखा, जिला)
    var q = document.getElementById("kvq"), out = document.getElementById("kvr"), t, pv = ""; if (!q) return;
    function run() {
      var v = q.value.trim(); pv = v; if (v.length < 2) { out.innerHTML = ""; return; }
      KVK = KVK || Pothi("/kvk/"); KVK.khojo(qk(v)).then(function (r) { return KVK.lao(r.L.slice(0, 60)).then(function (L) { if (v === pv) out.innerHTML = '<div class="box kbx"><div class="khead">' + (r.n ? r.n + " कवि मिले" + (r.n > 60 ? ", पहले 60" : "") : "यह नाम कोश में नहीं मिला। दूसरी वर्तनी से देखिए।") + '</div><ul class="list">' + L.map(kvLi).join("") + "</ul></div>"; }); }).catch(function () { if (v === pv) out.innerHTML = '<p class="intro">कवि खोजने के लिए नेट चाहिए।</p>'; });
    }
    q.addEventListener("input", function () { clearTimeout(t); t = setTimeout(run, 250); });
    var a = new URLSearchParams(location.search).get("q"); if (a) { q.value = a; run(); }
  }
  docOn("click", function (e) { // v79: archive.org की रिकॉर्डिंग, दबाने पर ही
    var b = e.target.closest && e.target.closest("[data-ar]"); if (!b) return; var f = document.createElement("iframe"), v = b.hasAttribute("data-vd"), p = b.hasAttribute("data-pl");
    f.src = "https://archive.org/embed/" + b.getAttribute("data-ar") + "?" + (/iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1) ? "" : "autoplay=1&") + (p ? "playlist=1" : ""); // "?" ज़रूरी: बिना उसके archive.org "Page not found" देता है; iPhone पर अपने-आप चले तो आवाज़ बंद रहती है
    f.className = "arf" + (v ? " v" : p ? " p" : ""); f.title = "रिकॉर्डिंग"; f.allow = "autoplay; fullscreen"; f.allowFullscreen = true; b.parentNode.replaceChild(f, b);
  });
  function gaon() { // v70: गाँव-निर्देशिका; v197: ?g=<पंक्ति> से वही गाँव (जिनका अपना पेज नहीं), ?q= से नाम
    var out = document.getElementById("gaonr"), U = new URLSearchParams(location.search), q = U.get("q"), n = U.get("g"); if (!out) return;
    function kholo() { var d = /^#j\w+$/.test(location.hash) && document.getElementById(location.hash.slice(1)), p = d; if (!d) return; for (; p; p = p.parentElement) if (p.tagName === "DETAILS") p.open = true; setTimeout(function () { d.scrollIntoView(); }, 60); } // "जिला बीकानेर": वही जिला खुला मिले
    kholo(); winOn("hashchange", kholo); if (!q && !n) return;
    getJ("/gaon.json").then(function (d) {
      var J = {}, L; d.j.forEach(function (x) { J[x[0]] = x[3]; });
      if (n) L = d.g[+n] ? [+n] : []; else L = find(d.g.map(function (x, i) { var e = mk(x[0] + " " + x[1] + " " + x[2] + " " + x[3]); e.o = i; return e; }), qk(q)).slice(0, 60).map(function (r) { return r.e.o; });
      out.innerHTML = '<div class="box kbx"><div class="khead">' + (L.length ? n ? "यह गाँव" : L.length + (L.length > 1 ? " गाँव मिले" : " गाँव मिला") : "यह नाम सूची में नहीं मिला। दूसरी वर्तनी से देखिए।") + '</div><ul class="list">' + L.map(function (i) {
        var g = d.g[i], p = d.p && d.p[i]; return '<li><a href="' + (p ? "/samaj/gaon/" + p + "/" : "#j" + (J[g[2]] || "")) + '" data-gn="' + esc(g[0]) + '"><span class="n">' + ic("home") + '</span><span><span class="t">' + esc(g[0]) + '</span><span class="tags">' + esc([g[1] && g[1] !== g[2] ? "तहसील " + g[1] : "", zs(g[2]), g[3] ? "शाखा: " + g[3] : "", g[4] && !g[5] ? g[4] : ""].filter(Boolean).join(", ")) + '</span></span><i class="cv">›</i></a></li>';
      }).join("") + '</ul></div>';
      var a = n && out.querySelector('a[href^="#j"]'); if (a) jila(a, 1);
    }, function () { out.innerHTML = '<p class="intro">गाँव खोजने के लिए नेट चाहिए।</p>'; });
    function jila(a, chup) { // v72: गाँव दबाओ तो उसका जिला यहीं खुले, और वही नाम रंग में
      var d = document.getElementById(a.getAttribute("href").slice(1)), nm = a.getAttribute("data-gn"), w, t, i, m; if (!d) return; for (var p = d; p; p = p.parentElement) if (p.tagName === "DETAILS") p.open = true;
      if (!d.querySelector(".mila")) { w = document.createTreeWalker(d, 4); while ((t = w.nextNode())) { i = t.data.normalize("NFC").split(",").some(function (x) { return x.trim() === nm.normalize("NFC"); }) ? t.data.indexOf(nm) : -1; if (i >= 0) { t = t.splitText(i); t.splitText(nm.length); m = document.createElement("mark"); m.className = "mila"; t.parentNode.replaceChild(m, t); m.appendChild(t); break; } } }
      if (!chup) (d.querySelector(".mila") || d).scrollIntoView({ block: "center" });
    }
    out.addEventListener("click", function (e) { var a = e.target.closest('a[href^="#j"]'); if (a) { e.preventDefault(); jila(a); } });
  }
  function grYaad() { // v70: लंबी पोथी में जहाँ छोड़ा, मुख्य पेज के "पढ़ना जारी रखें" में वही छंद; v73: लंबे लेख में वही शीर्षक
    var g = document.querySelector("article.gr"), L = g ? g.querySelectorAll(".gc,.gh[id]") : [], t = 0; if (!g || g.offsetHeight < innerHeight * 3) return;
    winOn("scroll", function () { clearTimeout(t); t = setTimeout(function () {
      var y = innerHeight * 0.35, k = -1, a = 0, b = L.length - 1, m; while (a <= b) { m = (a + b) >> 1; if (L[m].getBoundingClientRect().top <= y) { k = m; a = m + 1; } else b = m - 1; }
      if (g.getBoundingClientRect().top > -innerHeight || g.getBoundingClientRect().bottom < 0) return;
      var x = L[k], c = x && x.className.indexOf("gc") === 0; store.set("lasts", JSON.stringify({ u: location.pathname + (x ? "#" + x.id : ""), t: document.title.split(" | ")[0] + (c ? " · छंद " + x.id.replace(/\D/g, "") : x ? " · " + x.textContent.trim().slice(0, 40) : ""), w: Date.now() }));
    }, 400); }, { passive: true });
  }
  function kalFind() { // v40: कलाकार-सूची में नाम से खोज; v69: चित्र समूह खुलने पर या खोज में ही लगें
    var q = document.getElementById("kfind"); if (!q) return;
    var KV = null;
    function chehra(L) {
      L = [].filter.call(L, function (a) { return a && !a.querySelector("img,.kav"); }); if (!L.length) return;
      (KV || (KV = getJ("/kalakar.json").then(function (z) { var m = {}; z.forEach(function (x) { m[x[0]] = x[4]; }); return m; }))).then(function (m) {
        L.forEach(function (a) { var v = m[a.getAttribute("href").split("/")[2]], i; if (!v || a.querySelector("img")) return; i = document.createElement("img"); i.className = "kav sm"; i.loading = "lazy"; i.decoding = "async"; i.alt = ""; i.width = 320; i.height = 180; i.src = "https://i.ytimg.com/vi/" + v + "/mqdefault.jpg"; a.insertBefore(i, a.firstChild); });
      }, function () { KV = null; });
    }
    [].forEach.call(document.querySelectorAll(".kbx details, details.kbx"), function (d) { d.addEventListener("toggle", function () { if (d.open && !q.value) chehra(d.querySelectorAll("li a")); }); });
    var L = [].map.call(document.querySelectorAll(".kbx li"), function (li) { var n = li.querySelector(".t").textContent; var e = mk(n + " " + (li.querySelector("a").getAttribute("href") || "").split("/")[2]); e.j = rk(n, 0).replace(/ /g, ""); e.li = li; e.o = 0; return e; });
    q.oninput = function () {
      var v = q.value.trim(), c = 0, hit = v ? find(L, qk(v)).map(function (r) { return r.e; }) : L;
      L.forEach(function (x) { var ok = hit.indexOf(x) >= 0; x.li.hidden = !ok; if (ok) c++; });
      if (v) chehra(hit.slice(0, 60).map(function (x) { return x.li.querySelector("a"); }));
      [].forEach.call(document.querySelectorAll(".kbx details, details.kbx"), function (d) { d.open = !!v; d.hidden = !!v && !d.querySelector("li:not([hidden])"); });
      var k = document.getElementById("kfc"); k.hidden = !v; k.textContent = c ? c + " मिले" : "कोई नहीं मिला — नाम का कम हिस्सा लिखकर देखें";
    };
  }
  markTab(); setTimeout(showInstall, 0); kalFind();
  kosh(); grYaad(); dil(); paintFav(); favSudhar(); khDikhao();
  /* v69: "सब लगातार सुनें" — पेज के सारे वीडियो एक सूची में (हर वीडियो एक बार) */
  function plPage(sel) {
    var S = {}, L = [];
    [].forEach.call((sel && document.querySelector(sel) || document.getElementById("app")).querySelectorAll("button.cth[data-v],button.yt.bj[data-v]"), function (b) { var v = b.getAttribute("data-v"); if (S[v] || b.closest(".vtop")) return; S[v] = 1; var it = vitOf(b); if (b.hasAttribute("data-sp")) { it.n = b.getAttribute("data-sp"); it.t = "चिरजा " + it.n; } L.push(it); });
    if (L.length) plPlay(L.slice(0, 200), 0);
  }
  docOn("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-pla],[data-plg]"); if (!b || e.ctrlKey || e.metaKey) return; e.preventDefault(); e.stopImmediatePropagation();
    if (b.hasAttribute("data-pla")) return plPage(b.getAttribute("data-pla")); going(b); window.__kcPLG = 1; softGo(b.getAttribute("href"), true);
  }, true);
  /* v69: 🪔 जागरण की सूची — पूरी सूची लिंक में ही (?l=4.10.22&n=नाम), कोई सर्वर नहीं; चलते समय हर चिरजा पर "अगली" */
  function jagPata(J) { return "/jagran/?l=" + J.l.join(".") + (J.n ? "&n=" + encodeURIComponent(J.n) : ""); }
  function jagChalu() { try { return JSON.parse(sessionStorage.getItem("jag") || "null"); } catch (e) { return null; } }
  function jagShuru(J, i) { try { sessionStorage.setItem("jag", JSON.stringify({ n: J.n, l: J.l })); } catch (e) {} goTo("/c/" + J.l[i || 0] + "/"); }
  function jagran() {
    var box = document.getElementById("jagran"); if (!box || box._d) return; box._d = 1;
    var qs = new URLSearchParams(location.search), ok = function (s) { return String(s || "").split(/[^\d]+/).map(Number).filter(function (x) { return x >= 1 && x <= __N__; }); }, aayi = ok(qs.get("l")), dekho = aayi.length > 0, J;
    if (dekho) J = { n: (qs.get("n") || "").slice(0, 60), l: aayi.slice(0, 80) }; else { try { J = JSON.parse(store.get("jagran", "null")); } catch (e) {} J = J && J.l ? J : { n: "", l: [] }; }
    DP().then(function () {
      function rakho() { store.set("jagran", JSON.stringify(J)); }
      function purani() { try { var z = JSON.parse(store.get("jagran0", "null")); return z && z.l && z.l.length ? z : null; } catch (e) { return null; } }
      function put() {
        var L = J.l.map(function (n, i) { var c = D[n - 1]; return dekho ? '<li class="cr"><a href="/c/' + n + '/" data-jg="' + i + '"><b class="jn">' + (i + 1) + '</b><span class="n">' + n + '</span><span><span class="t">' + esc(c.t) + '</span></span></a>' + cth(c) + '</li>'
          : '<li class="cr jr"><b class="jn">' + (i + 1) + '</b><span class="n">' + n + '</span><span class="t">' + esc(c.t) + '</span><button type="button" data-jo="u" data-i="' + i + '" aria-label="ऊपर करें"' + (i ? "" : " disabled") + '>↑</button><button type="button" data-jo="d" data-i="' + i + '" aria-label="नीचे करें"' + (i < J.l.length - 1 ? "" : " disabled") + '>↓</button><button type="button" data-jo="x" data-i="' + i + '" aria-label="हटाएँ">✕</button></li>'; }).join("");
        var it = { u: jagPata(J), t: (J.n ? J.n + " — " : "") + "जागरण की सूची", x: J.l.map(function (n, i) { return (i + 1) + ". चिरजा " + n + " — " + D[n - 1].t; }).join("\n") };
        var act = J.l.length ? '<section class="mshare mkm jact" data-su="' + esc(it.u) + '" data-st="' + esc(it.t) + '" data-sx="' + esc(it.x) + '"><button class="go" type="button" data-jo="go">' + ic("play") + ' शुरू करें</button><button class="ib wa" type="button" data-sh="wa" aria-label="सूची WhatsApp पर भेजें">' + WASVG + '</button><button class="ib" type="button" data-sh="sheet" aria-label="QR और लिंक">' + ic("share") + '</button></section>' : "";
        if (dekho) { box.innerHTML = '<section class="wal jhd"><h2>' + esc(J.n || "जागरण की सूची") + '</h2><p>' + J.l.length + ' चिरजाएँ, इसी क्रम में। “शुरू करें” दबाइए, हर चिरजा के नीचे “अगली” मिलेगी।</p></section>' + act + '<ul class="list card">' + L + '</ul><button class="more" type="button" data-jo="copy">इसे अपनी सूची बनाकर बदलें</button>'; return; }
        var fv = favs().map(function (f) { return ok((f.u.match(/^\/c\/(\d+)\//) || [])[1])[0]; }).filter(Boolean);
        box.innerHTML = '<section class="wal jhd"><h2>सबके फ़ोन में एक ही क्रम</h2><p>चिरजाएँ क्रम से जोड़िए और सूची भेज दीजिए। जिसे भी मिलेगी, उसके फ़ोन में यही क्रम खुलेगा।</p><input id="jnm" type="text" maxlength="60" placeholder="जागरण का नाम (जैसे: चौदस, देशनोक)" aria-label="जागरण का नाम"></section>' + act +
          '<div class="jad"><input id="jq" type="search" autocomplete="off" enterkeyhint="done" placeholder="नंबर या बोल लिखकर जोड़ें" aria-label="चिरजा जोड़ें"><div id="jqr"></div></div>' +
          (J.l.length ? '<ul class="list card">' + L + '</ul>' : '<div class="chips wrapc jsj"><button class="chip" type="button" data-jo="sp">★ स्पेशल में से 10</button><button class="chip" type="button" data-jo="mg">सबसे ज़्यादा गाई 15</button>' + (fv.length ? '<button class="chip" type="button" data-jo="fv">मेरी पसंद की ' + fv.length + '</button>' : "") + '</div>') + (J.l.length ? '<button class="more" type="button" data-jo="nv">नई खाली सूची</button>' : "") + (purani() ? '<button class="more" type="button" data-jo="pr">पिछली सूची वापस लाएँ (' + esc(purani().n || purani().l.length + " चिरजाएँ") + ')</button>' : "");
        var nm = document.getElementById("jnm"), q = document.getElementById("jq"), R = document.getElementById("jqr"); nm.value = J.n;
        nm.oninput = function () { J.n = nm.value.trim(); rakho(); var s = box.querySelector(".jact"); if (s) { s.setAttribute("data-su", jagPata(J)); s.setAttribute("data-st", (J.n ? J.n + " — " : "") + "जागरण की सूची"); } };
        q.oninput = function () { var v = q.value.trim(), n = +v, H = !v ? [] : /^\d+$/.test(v) ? (n >= 1 && n <= D.length ? [D[n - 1]] : []) : (function () { var o = st.tag; st.tag = ""; var r = search(v).slice(0, 6).map(function (x) { return x.c; }); st.tag = o; return r; })();
          R.innerHTML = v ? H.map(function (c) { return '<button type="button" data-jo="add" data-n="' + c.n + '"><span class="n">' + c.n + '</span><span>' + esc(c.t) + '</span><i>+</i></button>'; }).join("") || '<p class="empty">नहीं मिली</p>' : ""; };
        q.onkeydown = function (e) { if (e.key === "Enter") { var b = R.querySelector("[data-jo=add]"); if (b) { e.preventDefault(); b.click(); } } };
        box._fv = fv;
      }
      function jodo(L) { L.forEach(function (n) { if (J.l.length < 80 && J.l.indexOf(n) < 0) J.l.push(n); }); rakho(); put(); }
      put();
      box.onclick = function (e) {
        var g = e.target.closest("[data-jg]"); if (g && !e.target.closest("button")) { e.preventDefault(); e.stopPropagation(); jagShuru(J, +g.getAttribute("data-jg")); return; }
        var b = e.target.closest("[data-jo]"); if (!b) return; var k = b.getAttribute("data-jo"), i = +b.getAttribute("data-i"), y = scrollY, z;
        if (k === "go") return jagShuru(J, 0);
        if (k === "copy") { z = store.get("jagran", "null"); if (z !== "null" && z !== JSON.stringify(J)) store.set("jagran0", z); store.set("jagran", JSON.stringify(J)); goTo("/jagran/"); return; }
        if (k === "add") { var had = J.l.indexOf(+b.getAttribute("data-n")) >= 0; jodo([+b.getAttribute("data-n")]); toast(had ? "पहले से सूची में है" : "✓ सूची में जुड़ी"); document.getElementById("jq").focus(); return; }
        if (k === "sp") return jodo(KSP.slice(0, 10));
        if (k === "mg") return jodo(D.slice().sort(function (a, c) { return (c.yv || []).length - (a.yv || []).length; }).slice(0, 15).map(function (c) { return c.n; }));
        if (k === "fv") return jodo(box._fv);
        if (k === "nv") { store.set("jagran0", JSON.stringify(J)); J = { n: "", l: [] }; rakho(); put(); scrollTo(0, 0); return; }
        if (k === "pr") { z = purani(); if (J.l.length) store.set("jagran0", JSON.stringify(J)); else store.set("jagran0", "null"); J = z; rakho(); put(); scrollTo(0, 0); return; }
        if (k === "x") J.l.splice(i, 1); else { z = J.l[i]; var h = i + (k === "u" ? -1 : 1); J.l[i] = J.l[h]; J.l[h] = z; } rakho(); put(); scrollTo(0, y);
      };
    }, function () { box.innerHTML = '<p class="intro">सूची के लिए एक बार नेट चाहिए।</p>'; });
  }
  function dpBaad() { if (navigator.serviceWorker && navigator.serviceWorker.controller) setTimeout(function () { if (live()) DP().catch(function () {}); }, 1200); } // पाठ फ़ोन में पहले से हो तो तैयार रखो; नया आदमी हो तो माँगने पर ही उतरे
  jagran();
  /* जागरण चल रहा हो: चिरजा-पेज पर "3/12 · अगली 22" */
  function jagPatti() {
    var J = jagChalu(), m = location.pathname.match(/^\/c\/(\d+)\/?$/), o = document.getElementById("jagb"); if (o) o.remove(); document.documentElement.classList.toggle("jagon", !!(J && m)); if (!J || !m) return;
    var n = +m[1], i = J.l.indexOf(n); if (i < 0) i = Math.max(0, Math.min(J.l.length - 1, J.i || 0)); J.i = i; try { sessionStorage.setItem("jag", JSON.stringify(J)); } catch (e) {}
    o = document.createElement("div"); o.id = "jagb"; o.className = "noprint"; var pv = J.l[i - 1], nx = J.l[i + 1];
    o.innerHTML = '<a class="jp' + (pv ? "" : " off") + '"' + (pv ? ' href="/c/' + pv + '/"' : "") + ' aria-label="पिछली">‹</a><a class="jm" href="' + esc(jagPata(J)) + '"><small>' + esc(J.n || "जागरण") + '</small><b>' + (i + 1) + " / " + J.l.length + '</b></a>' + (nx ? '<a class="jx" href="/c/' + nx + '/">अगली ' + nx + ' ›</a>' : '<span class="jx">🙏 सूची पूरी</span>') + '<button type="button" aria-label="जागरण बंद करें">✕</button>';
    document.body.appendChild(o); o.querySelector("button").onclick = function () { try { sessionStorage.removeItem("jag"); } catch (e) {} o.remove(); document.documentElement.classList.remove("jagon"); };
  }
  jagPatti();
  if (window.__kcPLG) { window.__kcPLG = 0; if (document.querySelector("[data-pla]")) setTimeout(plPage, 0); }
  if (document.getElementById("pasand")) pasand();
  var P0 = location.pathname, m0 = P0.match(/^\/c\/(\d+)\/?$/);
  /* v42.1: आरती-दर्शन की माँ-पट्टी में चुनी हुई माँ दिखे */
  try { var adOn = document.querySelector(".adchips .on"); if (adOn) adOn.parentNode.scrollLeft = adOn.offsetLeft - 16; } catch (e) {}
  if (document.querySelector("[data-sahitya]")) { sahitya(); }
  else if (document.querySelector("[data-home]")) { landing(); winOn("popstate", function () { if (keepP()) return; if (location.pathname !== "/") location.reload(); }); }
  else if (m0 && document.querySelector('#flow > article[data-n="' + m0[1] + '"]')) { reader(+m0[1], new URLSearchParams(location.search).get("l")); dpBaad(); } // build वाला पेज वैसा ही रहे; बाकी चिरजाओं का पाठ माँगने पर (Flow) या swChalu() के साथ
  else if (/^\/chirja\/?$/.test(P0) && document.getElementById("res")) { chirjaList(); dpBaad(); }
  else if (document.querySelector("[data-offline]") && !m0) { offlinePage(); DP().catch(function () {}); }
  else DP().then(route).catch(function () { /* पहले से बना पेज ही रहे */ });

  /* v74: रख-रखाव की जाँच. किसी भी पेज के पते के अंत में ?jaanch=1 लगाएँ: सबसे नीचे दिखेगा कि यह फ़ोन चीज़ें कहाँ से और कितनी ले रहा है. आम पाठक को नहीं दिखता */
  (function () {
    if (!/[?&]jaanch=1/.test(location.search)) return; var J = {}, b = document.createElement("pre"); b.id = "jaanch"; b.style.cssText = "white-space:pre-wrap;font:13px/1.6 monospace;margin:14px;padding:12px;border:2px dashed #8C2F1B;border-radius:10px;background:#fff;color:#111"; app.appendChild(b);
    function likho(k, v) { J[k] = v; b.textContent = "जाँच\n" + Object.keys(J).map(function (k) { return k + ": " + J[k]; }).join("\n"); }
    likho("app", VER + " / " + CSSV); likho("बिना नेट वाला काम", navigator.serviceWorker && navigator.serviceWorker.controller ? "चालू" : "अभी नहीं");
    likho("टुकड़ों में आवाज़", window.MediaSource && MediaSource.isTypeSupported('audio/webm; codecs="opus"') ? "यह फ़ोन चला सकता है" : "यह फ़ोन नहीं चला सकता, सीधे चलेगी"); likho("GitHub वाली प्रति", "देख रहे हैं…"); store.set("ght", "0");
    ghOk().then(function (x) { likho("GitHub वाली प्रति", GHS + (x ? "" : " (सब Firebase से चल रहा है)")); });
    fetch("/audio/deviyaan-narayandan.webm", { headers: { Range: "bytes=0-499" } }).then(function (r) { likho("आवाज़ का छोटा टुकड़ा", r.status === 206 ? "मिलता है (" + r.headers.get("content-range") + ")" : "नहीं, जवाब " + r.status); });
    if (navigator.storage && navigator.storage.estimate) navigator.storage.estimate().then(function (e) { likho("फ़ोन में रखा", (e.usage / 1e6).toFixed(1) + " MB"); });
    setInterval(function () {
      var F = 0, G = 0, S = window.__kcSA, A = S && S.A; performance.getEntriesByType("resource").forEach(function (r) { var n = r.transferSize || 0; if (PGH && r.name.indexOf(PGH) === 0) G++; else if (r.name.indexOf(location.origin) === 0) F += n; });
      likho("इस पेज पर उतरा", "Firebase से " + Math.round(F / 1024) + " KB, GitHub से " + G + " चीज़ें"); if (bachat()) likho("बचत", "चालू");
      if (A) likho("आवाज़", (/^blob/.test(A.currentSrc) ? "टुकड़ों में" : "सीधे") + ", " + Math.round(A.currentTime) + " सेकंड पर" + (A.buffered.length ? ", " + Math.round(A.buffered.end(A.buffered.length - 1)) + " तक उतरी" : ""));
    }, 1000);
  })();
  /* v202: "राह": यह फ़ोन कहाँ ज़्यादा जाता है, सिर्फ़ इसी फ़ोन में रहे (कहीं नहीं भेजा जाता). उसी से मुख्य पेज अपने-आप ढलता है:
     ज़्यादा खुली चीज़ें टॉप ट्रेंडिंग में "आपकी राह" बनकर ऊपर; जो हिस्सा कभी न खुला वह छोटा (एक दबाव पर पूरा); क्रम कभी नहीं बदलता */
  (function () {
    function kism(p) { return /^\/(c|special|jagran|bhav|chirja)\//.test(p) ? "chirja" : /^\/mata\//.test(p) ? "maa" : /^\/kalakar\//.test(p) ? "gayak" : /^\/samaj\//.test(p) || /^\/kosh\/kavi\//.test(p) ? "kavi" : /^\/(sahitya|kosh|vishay)\//.test(p) ? "pothi" : ""; }
    var R; try { R = JSON.parse(store.get("raah", "")); } catch (e) {} if (!R || !R.p || !R.k) R = { p: {}, k: {}, g: 0 };
    var u = location.pathname, k = kism(u), H = document.querySelector("[data-home]"), aaj = Math.floor(Date.now() / 864e5);
    if (H) R.g++; else if (k) {
      R.k[k] = (R.k[k] || 0) + 1; var h = document.querySelector("#app h1"), n = h && h.textContent.trim();
      if (n && u.split("/").length > 3) { var o = R.p[u] || [0, "", 0]; R.p[u] = [Math.min(99, o[0] + (o[2] === aaj ? .34 : 1)), n.slice(0, 60), aaj]; } // एक दिन में बार-बार खोलना एक आदत नहीं
      var L0 = Object.keys(R.p); if (L0.length > 60) L0.sort(function (a, b) { return vazan(a) - vazan(b); }).slice(0, 20).forEach(function (x) { delete R.p[x]; });
    }
    function vazan(x) { return R.p[x][0] * Math.pow(.97, aaj - R.p[x][2]); } // पुरानी आदत धीरे-धीरे हल्की
    if (H || k) store.set("raah", JSON.stringify(R)); if (!H) return;
    var T = document.getElementById("trend"), A = Object.keys(R.p).filter(function (x) { return vazan(x) >= 1.6; }).sort(function (a, b) { return vazan(b) - vazan(a); }).slice(0, 12);
    if (T && A.length >= 3 && !T.querySelector('[data-chn="raah"]')) {
      var c = T.querySelector(".chn"), P = document.createElement("div"); P.setAttribute("data-chp", "raah"); P.hidden = true;
      P.innerHTML = '<div class="hs psd">' + A.map(function (x, i) { return '<a href="' + esc(x) + '"><i class="tkn">' + (i + 1) + '</i><b>' + esc(R.p[x][1]) + '</b><small>आप यहाँ ज़्यादा आते हैं</small></a>'; }).join("") + '</div>';
      c.insertAdjacentHTML("beforeend", '<button type="button" role="tab" data-chn="raah" aria-selected="false">आपकी राह</button>'); T.appendChild(P);
    }
    var kul = Object.keys(R.k).reduce(function (a, x) { return a + R.k[x]; }, 0); if (R.g < 8 || kul < 15) return;
    function chhota(sir, B) { if (!sir || B.length < 2) return; var b = document.createElement("button"); b.type = "button"; b.className = "kamb"; b.textContent = "और दिखाएँ"; B.slice(1).forEach(function (x) { x.classList.add("kam"); }); B[0].insertAdjacentElement("afterend", b); b.onclick = function () { B.forEach(function (x) { x.classList.remove("kam"); }); b.remove(); }; }
    function aage(q) { var s = H.querySelector(q), B = []; if (s) for (var x = s.nextElementSibling; x && !/\b(bsh|ptt|foot|kdo)\b/.test(x.className) && x.tagName !== "FOOTER"; x = x.nextElementSibling) B.push(x); return [s, B]; }
    if (!R.k.gayak) { var g = aage(".gyk .bsh"); chhota(g[0], g[1].filter(function (x) { return !/gyn/.test(x.className); })); }
    if (!R.k.pothi) { var q = aage(".bsh.b-oont"); chhota(q[0], q[1]); }
  })();
  /* v202: रुकना पड़े तो पोथी खुलती दिखे. सिर्फ़ तब, जब पन्ना आधे सेकंड में न आए; नेट न हो तो साफ़ बात */
  function pothiKhul() {
    if (window.__kcPK) return; window.__kcPK = setTimeout(function () {
      var d = document.createElement("div"); d.className = "pkh noprint"; d.setAttribute("role", "status"); d.innerHTML = '<div class="pkb"><i></i><i></i><i></i><i></i><i></i></div><b>पोथी खुल रही है…</b>'; document.body.appendChild(d);
      window.__kcPK = setTimeout(function () { var b = d.querySelector("b"); if (b) b.textContent = navigator.onLine === false ? "इंटरनेट नहीं है, जुड़ते ही खुलेगी" : "नेट धीमा है, बस आ ही गई…"; window.__kcPK = setTimeout(pothiBand, 12000); }, 6000);
    }, 550);
  }
  function pothiBand() { clearTimeout(window.__kcPK); window.__kcPK = 0; [].forEach.call(document.querySelectorAll(".pkh"), function (x) { x.remove(); }); }
  pothiBand();
  if (!window.__kcRaah) { window.__kcRaah = 1; // एक ही बार, चाहे app.js की पीढ़ी बदले
    window.addEventListener("pageshow", pothiBand); window.addEventListener("pagehide", pothiBand);
    var andar = function (e) { var a = e.target.closest && e.target.closest("a[href]"), h = a && a.getAttribute("href"); if (!a || a.target || a.hasAttribute("download") || !/^\/(?!\/)/.test(h) || /\.\w+($|[?#])/.test(h)) return ""; h = h.split("#")[0]; return h && h !== location.pathname + location.search ? h : ""; };
    document.addEventListener("click", function (e) { if (!e.button && !e.ctrlKey && !e.metaKey && andar(e)) setTimeout(function () { if (!e.defaultPrevented) pothiKhul(); }, 0); }); // जिसने लिंक ख़ुद सँभाला, वहाँ नहीं
    var chhua = 0; document.addEventListener("touchstart", function (e) { var h = andar(e), c = navigator.connection; clearTimeout(chhua); if (!h || c && c.saveData) return; chhua = setTimeout(function () { if (document.querySelector('link[rel=prefetch][href="' + h + '"]')) return; var l = document.createElement("link"); l.rel = "prefetch"; l.href = h; document.head.appendChild(l); }, 70); }, { passive: true }); // उँगली रखते ही पन्ना चल पड़े; सरकाने पर नहीं
    document.addEventListener("touchmove", function () { clearTimeout(chhua); }, { passive: true });
  }
  document.documentElement.classList.toggle("halka", (navigator.deviceMemory || 4) <= 2 || (navigator.hardwareConcurrency || 8) <= 4 && (navigator.deviceMemory || 4) <= 3 || !!(navigator.connection && navigator.connection.saveData)); // साधारण फ़ोन: परछाईं, धुंध और हलचल कम
  /* v74: बिना नेट वाला सामान (sw.js, क़रीब 200 KB) उसी फ़ोन में जो रुके: 15 सेकंड देखे, दूसरा पेज खोले या पहले आ चुका हो. एक झलक देखकर जाने वाले पर ख़र्च नहीं */
  function swChalu() {
    if (swChalu.h || !("serviceWorker" in navigator)) return; swChalu.h = 1;
    navigator.serviceWorker.register("/sw.js", { updateViaCache: "none" }).then(function () { return navigator.serviceWorker.ready; }).then(function (r) {
      var gh = store.get("gh", ""); if (gh !== "" && r.active) r.active.postMessage({ gh: ghHai() ? 1 : 0 });
      setTimeout(function () { if (live() && !document.hidden) { ghOk(); } }, 7000);
    }).catch(function () { swChalu.h = 0; });
  }
  if (document.readyState === "complete") setTimeout(ghOk, 600); else winOn("load", function () { setTimeout(ghOk, 600); }); // v159: कहाँ से लेना है, यह शुरू में ही पता हो
  (function () {
    var bar = +store.get("aaya", "0"), s = 0, iv; store.set("aaya", String(Math.min(99, bar + 1)));
    if (!("serviceWorker" in navigator)) return;
    if (navigator.serviceWorker.controller || bar > 0) { if (document.readyState === "complete") setTimeout(swChalu, 800); else winOn("load", function () { setTimeout(swChalu, 800); }); return; }
    iv = setInterval(function () { if (!live() || swChalu.h) return clearInterval(iv); if (!document.hidden && (s += 3) >= 15) { clearInterval(iv); swChalu(); } }, 3000);
  })();
})();
