/* करणी माँ की चिरजाएँ — app.js (no libraries, works offline) */
(function () {
  var VER = ((document.currentScript && document.currentScript.src) || "").split("v=")[1] || "";
  "use strict";
  var D = null, IDX = [], app = document.getElementById("app");
  var TAGS = ["करणी", "आवड़", "हिंगलाज", "राजल", "देवल", "बायण", "माताजी"];
  var st = { tag: "", q: "" };
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };

  /* ---------- settings ---------- */
  var fs = +store.get("fs", 21);
  var MODE_LAB = { "0": ["🌙", "रात"], "1": ["◐", "काला-सफ़ेद"], "2": ["☀", "सामान्य"] };
  function nextMode() { var m = store.get("dark", "0"); store.set("dark", m === "0" ? "1" : m === "1" ? "2" : "0"); applyPrefs(); }
  document.addEventListener("click", function (e) { if (e.target.closest && e.target.closest(".tabbar .md")) { e.preventDefault(); nextMode(); } });
  function hdr(a, t) {
    return '<header class="top"><a class="back" ' + a + '>‹</a><div class="tt">' + JAI + '<h1>' + esc(t) + '</h1></div>' +
      '<div class="hz"><button class="fsm" aria-label="अक्षर छोटे">A−</button><button class="fsp" aria-label="अक्षर बड़े">A+</button></div></header>';
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".fsm,.fsp"); if (!b) return;
    fs = b.classList.contains("fsp") ? Math.min(34, fs + 2) : Math.max(15, fs - 2); store.set("fs", fs); applyPrefs();
  });
  function applyPrefs() {
    document.documentElement.style.setProperty("--fs", fs + "px");
    var md = store.get("dark", "0");
    document.documentElement.classList.toggle("dark", md === "1");
    document.documentElement.classList.toggle("bw", md === "2");
    [].forEach.call(document.querySelectorAll("#dk,.tabbar .md"), function (b) { var t = MODE_LAB[md] || MODE_LAB["0"]; if (b.id === "dk") b.textContent = t[0]; else b.innerHTML = t[0] + "<span>" + t[1] + "</span>"; });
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

  /* ---------- helpers ---------- */
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function toast(m) { var t = document.createElement("div"); t.className = "toast"; t.textContent = m; document.body.appendChild(t); setTimeout(function () { t.remove(); }, 2200); }
  function go(path) { history.pushState({}, "", path); route(); window.scrollTo(0, 0); }
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest && ev.target.closest("a[data-go]");
    if (a && D && !document.querySelector("[data-sahitya],[data-home]")) { ev.preventDefault(); go(a.getAttribute("href")); }
  });
  window.addEventListener("popstate", route);

  var JAI = '<div class="jai">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</div>';
  var FOOT = '<div class="foot">संकलन एवं सेवा: <b>विक्रम चारण</b>, बाड़मेर (राजस्थान)<br><a href="/about/" data-go>इस साइट के बारे में</a></div>';

  /* ---------- मुख पेज: पहले से बना है, सिर्फ़ नंबर-डिब्बा और आज की चिरजा ---------- */
  function landing() {
    var f = document.getElementById("nf"), max = 65;
    try {
      var all = JSON.parse(document.getElementById("aajd").textContent); max = all.length;
      var now = new Date(), day = Math.floor((now - new Date(now.getFullYear(), 0, 0)) / 864e5);
      var c = all[(day * 7) % all.length], box = document.getElementById("aaj");
      if (box) box.innerHTML = '<a class="aajl" href="/c/' + c[0] + '/"><span class="n">' + c[0] + '</span><span class="ax"><small>🌼 आज की चिरजा</small><span class="t">' + esc(c[1]) + '</span></span><i class="cv">›</i></a>';
    } catch (e) {}
    if (f) f.onsubmit = function (e) {
      e.preventDefault(); var n = parseInt(document.getElementById("ni").value, 10);
      if (n >= 1 && n <= max) location.href = "/c/" + n + "/"; else toast("1 से " + max + " तक नंबर डालें");
    };
  }
  function markTab() {
    var p = location.pathname, k = p === "/" ? "/" : /^\/(chirja|c)\//.test(p) ? "/chirja/" : /^\/sahitya\//.test(p) ? "/sahitya/" : /^\/about\//.test(p) ? "/about/" : "";
    [].forEach.call(document.querySelectorAll(".tabbar a"), function (a) { a.classList.toggle("on", a.getAttribute("data-tab") === k); });
  }

  /* ---------- चिरजा सूची /chirja/ ---------- */
  function chirjaList() {
    stopReader();
    var qs = new URLSearchParams(location.search);
    if (qs.get("d") !== null) st.tag = qs.get("d");
    if (qs.get("n") && +qs.get("n") >= 1 && +qs.get("n") <= D.length) { location.replace("/c/" + (+qs.get("n")) + "/"); return; }
    document.title = (st.tag ? st.tag + " माँ की चिरजाएँ" : "सभी " + D.length + " चिरजाएँ") + " | करणी माँ की चिरजाएँ";
    var cnt = {}; TAGS.forEach(function (t) { cnt[t] = D.filter(function (c) { return c.tags.indexOf(t) >= 0; }).length; });
    var keys = "क ख ग घ च छ ज झ ट ठ ड ढ त थ द ध न प फ ब भ म य र ल स ह अ इ उ ए ओ".split(" ");
    app.innerHTML =
      hdr('href="/" aria-label="मुख्य"', "चिरजाएँ") +
      '<div class="sbar"><div class="srch"><span class="si">⌕</span><input id="q" type="search" enterkeyhint="go" autocomplete="off" placeholder="नंबर, शब्द, पहले अक्षर या karni" aria-label="खोजें" value="' + esc(st.q) + '">' +
      '<button id="kpb" type="button" aria-label="अक्षर पैड">क ख</button></div>' +
      '<div class="kp" id="kp">' + keys.map(function (k) { return '<button type="button" data-k="' + k + '">' + k + '</button>'; }).join("") +
      '<button type="button" class="w" data-k=" ">खाली</button><button type="button" class="w" data-k="⌫">⌫ मिटाएँ</button></div>' +
      '<div class="chips" id="chips">' + ['<button class="chip' + (st.tag ? "" : " on") + '" data-t="">सभी <small>' + D.length + '</small></button>'].concat(TAGS.map(function (t) { return '<button class="chip' + (st.tag === t ? " on" : "") + '" data-t="' + t + '">' + t + ' <small>' + cnt[t] + '</small></button>'; })).join("") + '</div></div>' +
      '<div class="wrap">' +
      '<ul class="list card" id="res"></ul>' +
      '<div class="acts noprint"><a class="act" href="/karni-chirja.pdf" download>📄 पूरी पुस्तक PDF</a><button class="act" id="off" type="button">📥 ऑफलाइन सेव</button></div>' +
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
      st.tag = t; history.replaceState({}, "", "/chirja/" + (t ? "?d=" + encodeURIComponent(t) : "")); [].forEach.call(this.children, function (b) { b.classList.toggle("on", b.getAttribute("data-t") === t); }); list();
    };
    document.getElementById("off").onclick = saveOffline;
    list();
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
      (hit ? '<span class="hit">' + esc(hit) + '</span>' : '<span class="tags">' + c.tags.join(" · ") + '</span>') + '</span><i class="cv">›</i></a></li>';
  }

  /* ---------- reader ---------- */
  var wl = null, scrollT = null;
  function wake() { try { if (navigator.wakeLock) navigator.wakeLock.request("screen").then(function (w) { wl = w; }).catch(function () {}); } catch (e) {} }
  document.addEventListener("visibilitychange", function () { if (document.visibilityState === "visible" && /^\/c\//.test(location.pathname)) wake(); });
  function stopReader() { if (terObs) { terObs.disconnect(); terObs = null; } if (wl) { try { wl.release(); } catch (e) {} wl = null; } if (scrollT) { clearInterval(scrollT); scrollT = null; } }

  function reader(n, hl) {
    stopReader();
    var c = D[n - 1];
    document.title = "चिरजा " + n + " — " + c.t + " | करणी माँ की चिरजाएँ";
    var k = 0, ind = c["in"] || [], ter = null, body = '<div class="paper">' + c.s.map(function (s, si) {
      if (s.k === "टेर" && !ter) ter = s;
      return '<div class="st' + (s.k === "टेर" ? " tek" : "") + '"' + (s.k === "टेर" ? ' id="ter"' : "") + '>' + (s.k === "दोहा" ? '<div class="h">दोहा</div>' : "") +
        s.l.map(function (l, li) { return '<div class="ln' + (ind[k++] ? " in" : "") + '" id="l' + si + "-" + li + '"><span>' + esc(l) + '</span></div>'; }).join("") + '</div>';
    }).join("") + '</div>';
    app.innerHTML =
      hdr('href="/chirja/" data-go aria-label="सूची"', "चिरजा " + n) +
      (ter ? '<div class="terbar noprint" id="tb" aria-hidden="true"><b>टेर</b><div class="tw"><div class="tm" id="tm">' + esc(ter.l.join("  ·  ")) + '</div></div></div>' : "") +
      '<div class="wrap"><div class="ctl noprint">' +
      '<button id="pmb" class="pri" aria-label="पाठ-मोड">📺 पाठ-मोड</button><button id="sc" aria-label="अपने आप चलाएँ">▶ चलाएँ</button>' +
      '<button id="sh" aria-label="शेयर">📤 भेजें</button><button id="pr" aria-label="PDF">📄 PDF</button></div>' +
      '<div class="chead"><h2 class="ctitle">' + esc(c.t) + '</h2><div class="dtags">' + c.tags.map(function (t) { return '<a href="/chirja/?d=' + encodeURIComponent(t) + '" data-go>' + t + '</a>'; }).join("") + '</div></div>' +
      '<div class="lyr">' + body + '</div>' +
      '<div class="nav">' + (n > 1 ? '<a href="/c/' + (n - 1) + '/" data-go>← ' + (n - 1) + '</a>' : '') + '<a href="/chirja/" data-go>सूची</a>' + (n < D.length ? '<a href="/c/' + (n + 1) + '/" data-go>' + (n + 1) + ' →</a>' : '') + '</div>' +
      FOOT + '</div>';
    document.getElementById("sc").onclick = function () {
      var b = this;
      if (scrollT) { clearInterval(scrollT); scrollT = null; b.textContent = "▶ चलाएँ"; b.classList.remove("on"); return; }
      b.textContent = "⏸ रोकें"; b.classList.add("on");
      scrollT = setInterval(function () { window.scrollBy(0, 1); if (window.innerHeight + window.scrollY >= document.body.scrollHeight - 2) { clearInterval(scrollT); scrollT = null; b.textContent = "▶ चलाएँ"; b.classList.remove("on"); } }, 60);
    };
    document.getElementById("sh").onclick = function () {
      var url = location.origin + "/c/" + n + "/", txt = "🙏 चिरजा " + n + ": " + c.t + "\n" + url;
      if (navigator.share) navigator.share({ title: "चिरजा " + n, text: txt }).catch(function () {});
      else location.href = "https://wa.me/?text=" + encodeURIComponent(txt);
    };
    document.getElementById("pr").onclick = function () { window.print(); };
    document.getElementById("pmb").onclick = function () { pathMode(c, n); }; applyPrefs();
    terBar();
    if (new URLSearchParams(location.search).get("path") === "1") pathMode(c, n);
    wake();
    if (hl) { var el = document.getElementById("l" + hl); if (el) { el.classList.add("hl"); setTimeout(function () { el.scrollIntoView({ block: "center" }); }, 50); } }
  }

  /* ---------- टेर पट्टी: टेर ऊपर से निकल जाए तो छोटी पट्टी में ऊपर चिपकी, चलती रहे ---------- */
  var terObs = null;
  function terBar() {
    if (terObs) { terObs.disconnect(); terObs = null; }
    var tb = document.getElementById("tb"), t = document.getElementById("ter"), tm = document.getElementById("tm");
    if (!tb || !t) return;
    var top = document.querySelector(".top"); tb.style.top = (top ? top.offsetHeight : 0) + "px";
    function fit() {
      var d = tm.scrollWidth - tm.parentNode.clientWidth;
      tm.classList.toggle("run", d > 4); tm.style.setProperty("--d", -Math.max(0, d + 12) + "px");
      tm.style.setProperty("--s", Math.max(6, d / 22) + "s");
    }
    if ("IntersectionObserver" in window) {
      terObs = new IntersectionObserver(function (en) { tb.classList.toggle("show", !en[0].isIntersecting && en[0].boundingClientRect.top < 0); fit(); }, { rootMargin: "-" + ((top ? top.offsetHeight : 0) + 4) + "px 0px 0px 0px" });
      terObs.observe(t);
    }
    tb.onclick = function () { t.scrollIntoView({ behavior: "smooth", block: "center" }); };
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
    document.addEventListener("keydown", key);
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
    markTab();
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
  function sahitya() {
    var b = function (id) { return document.getElementById(id); }; applyPrefs();
    var sheet = null;
    function closeSheet() { if (sheet) { sheet.remove(); sheet = null; } }
    document.addEventListener("click", function (e) {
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
  markTab();
  if (document.querySelector("[data-sahitya]")) { sahitya(); }
  else if (document.querySelector("[data-home]")) { landing(); window.addEventListener("popstate", function () { if (location.pathname !== "/") location.reload(); }); }
  else fetch("/data.json?v=" + VER).then(function (r) { return r.json(); }).then(function (d) { D = d; buildIndex(); route(); })
    .catch(function () { /* keep the pre-rendered page */ });

  if ("serviceWorker" in navigator) window.addEventListener("load", function () { navigator.serviceWorker.register("/sw.js").catch(function () {}); });
})();
