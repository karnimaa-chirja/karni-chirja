/* v156: एडमिन की रिपोर्ट (/sankalankarta/). लॉगिन के बाद ही उतरता है, आम पाठक के फ़ोन में कभी नहीं. K = app.js से मिले औज़ार */
window.__kcAdmin = function (K) {
  (function (c) { var s = document.createElement("style"); s.textContent = c; document.head.appendChild(s); })('.mub{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:6px;margin:9px 0 7px}.mub>*{display:flex;align-items:center;justify-content:center;gap:5px;min-height:46px;padding:0 8px;border:1px solid var(--line);border-radius:12px;background:none;color:var(--ink);font:600 14px "Noto Sans Devanagari",system-ui,sans-serif;text-decoration:none;cursor:pointer;white-space:nowrap}.mub b{font-size:15px}.mub .ic{flex:none;width:17px;height:17px;color:var(--mar)}.mub .wa{border-color:#0F7A3D;color:#0F7A3D}.mub .wa .ic{color:#0F7A3D;stroke:none;fill:currentColor}.wse a{display:flex;align-items:center;gap:13px;padding:13px 4px;border-top:1px solid var(--line);color:inherit;text-decoration:none}.wse a i{flex:none;width:40px;height:40px;border-radius:50%;background:#0F7A3D;color:#fff;font:700 19px/40px system-ui,sans-serif;text-align:center}.wse a b{display:block;font-size:17px}.wse a small{color:var(--mute);font-size:14px}.wse button:not(.mb){display:block;width:100%;min-height:48px;border:0;border-top:1px solid var(--line);background:none;color:var(--mar);font:600 15.5px "Noto Sans Devanagari",system-ui,sans-serif;cursor:pointer}'); // इसी काम की शैली, ताकि app.css हल्की रहे
  var esc = K.esc, toast = K.toast, getJ = K.getJ, fbReady = K.fbReady, errMsg = K.errMsg, store = K.store, saafGaon = K.saafGaon, gTodo = K.gTodo, gLikho = K.gLikho, ownerReport = K.dikhao;
  /* v180: मुख्य पेज की "लोगों की पसंद". सिर्फ़ रचना का पता, साइट का अपना नाम और कितने लोगों ने ♡ किया. किसी का नाम, नंबर या लिखा हुआ शब्द नहीं जाता */
  function janPasand(L) {
    var n = {}; L.forEach(function (u) { var s = {}; (u.fav || []).forEach(function (f) { var p = String(f.u || "").split(/[#?]/)[0]; if (/^\/(c|sahitya|kosh)\/[\w\-\/]+\/$/.test(p)) s[p] = 1; }); (u.vfav || []).forEach(function (f) { if (+f.n > 0 && +f.n < 1000) s["/c/" + (+f.n) + "/"] = 1; }); Object.keys(s).forEach(function (k) { n[k] = (n[k] || 0) + 1; }); });
    var P = Object.keys(n).filter(function (k) { return n[k] > 1; }).sort(function (a, b) { return n[b] - n[a] || (a < b ? -1 : 1); }).slice(0, 30);
    Promise.all(P.map(function (u) { return fetch(u).then(function (r) { return r.ok ? r.text() : ""; }).then(function (h) { var m = new DOMParser().parseFromString(h, "text/html").querySelector('meta[property="og:title"]'); return m ? [u, m.content.split(" | ")[0].slice(0, 90), n[u]] : null; }).catch(function () { return null; }); }))
      .then(function (R) { fbReady(function (F) { if (F.janLikho) F.janLikho(JSON.stringify(R.filter(Boolean))).catch(function () {}); }); });
  }
  function ownerDikhao(box, L) {
    var now = Date.now(), D = 864e5;
    // v43: खाते वाला अपने दस्तावेज़ में कुछ भी लिख सकता है — इसलिए संख्या को संख्या, सूची को सूची बनाकर ही लो
    L.forEach(function (u) { u.visits = Math.max(0, Math.floor(Number(u.visits) || 0)); u.created = Number(u.created) || 0; u.seen = Number(u.seen) || 0; u.id = String(u.id).replace(/\D/g, ""); ["fav", "vfav"].forEach(function (k) { u[k] = Array.isArray(u[k]) ? u[k].filter(function (x) { return x && typeof x === "object"; }) : []; }); u.name = String(u.name || ""); u.village = String(u.village || ""); });
    function cs(x) { x = String(x).replace(/"/g, "'"); return '"' + (/^[=+\-@\t\r]/.test(x) ? "'" + x : x) + '"'; }
    function cnt(f) { return L.filter(f).length; }
    var pt = {}, vil = {}, zil = {}, nahi = {}, fv = {}, vv = {}, vt = {}, ar = {}, day = [0, 0, 0, 0, 0, 0, 0], visits = 0;
    var t0 = new Date(); t0.setHours(0, 0, 0, 0); t0 = t0.getTime();
    L.forEach(function (u) {
      visits += u.visits || 0;
      var m = saafGaon(u.village), t = m ? [m.g, m.d] : gTodo(u.village), g = m ? m.g + (m.d ? " (" + m.d + ")" : "") : u.village.trim() || "—"; u.gd = t; u.gs = m ? gLikho(m.g, m.d) : u.village; vil[g] = (vil[g] || 0) + 1;
      var z = t[1] || "जिला नहीं लिखा"; zil[z] = (zil[z] || 0) + 1; if (!m && u.village.trim()) nahi[u.village.trim()] = 1;
      var di = Math.floor((t0 + D - u.created) / D); if (u.created && di >= 0 && di < 7) day[6 - di]++;
      (u.fav || []).forEach(function (f) { var k = f.t || f.u; fv[k] = (fv[k] || 0) + 1; if (/^\/[\w\-\/#%?=]+$/.test(f.u || "")) pt[k] = f.u; });
      (u.vfav || []).forEach(function (f) { vv[f.v] = (vv[f.v] || 0) + 1; if (/^[\w-]{11}$/.test(f.v)) pt[f.v] = +f.n > 0 ? "/c/" + (+f.n) + "/" : "https://youtu.be/" + f.v; vt[f.v] = (f.a || "") + (f.n ? " · चिरजा " + f.n : "") + " — " + (f.t || "").slice(0, 50); if (f.a) ar[f.a] = (ar[f.a] || 0) + 1; });
    });
    function top(o, n) { return Object.keys(o).sort(function (a, b) { return o[b] - o[a]; }).slice(0, n); }
    function li(o, n, lab, L) { // v179: हर नाम दबाने पर वही चीज़ खुले
      function nam(x) { var t = esc(lab ? lab[x] : x), u = L && L[x]; return u ? '<a href="' + esc(u) + '"' + (u.charAt(0) === "/" ? "" : ' target="_blank" rel="noopener"') + '>' + t + ' ›</a>' : t; }
      var k = top(o, n); return k.length ? '<ol class="mtop">' + k.map(function (x) { return '<li>' + nam(x) + ' <small>(' + o[x] + ')</small></li>'; }).join("") + '</ol>' : '<p class="intro">अभी कुछ नहीं।</p>'; }
    L.sort(function (a, b) { return b.created - a.created; });
    var csv = "नाम,गाँव,जिला,जो लिखा था,मोबाइल,जुड़े,आख़िरी बार,बार आए,पसंद-पाठ,पसंद-वीडियो\n" + L.map(function (u) { return [cs(u.name), cs(u.gd[0]), cs(u.gd[1]), cs(u.village), u.id, new Date(u.created).toLocaleDateString("hi-IN"), new Date(u.seen).toLocaleDateString("hi-IN"), u.visits || 0, (u.fav || []).length, (u.vfav || []).length].join(","); }).join("\n");
    janPasand(L);
    var mx = Math.max.apply(null, day.concat([1])), dn = ["र", "सो", "मं", "बु", "गु", "शु", "श"];
    var bars = day.map(function (n, i) { var d = new Date(t0 - (6 - i) * D); return '<div><i style="height:' + Math.round(n / mx * 60 + 2) + 'px"></i><b>' + n + '</b><small>' + (i === 6 ? "आज" : dn[d.getDay()]) + '</small></div>'; }).join("");
    box.innerHTML = '<div class="mst">' +
      [[L.length, "कुल खाते"], [cnt(function (u) { return u.created >= t0; }), "आज जुड़े"], [cnt(function (u) { return now - u.created < 7 * D; }), "7 दिन में जुड़े"], [cnt(function (u) { return now - u.created < 30 * D; }), "30 दिन में जुड़े"], [cnt(function (u) { return now - u.seen < 7 * D; }), "7 दिन में आए"], [cnt(function (u) { return u.seen >= t0; }), "आज आए"], [visits, "कुल विज़िट (खाते वालों की)"], [cnt(function (u) { return (u.vfav || []).length + (u.fav || []).length; }), "पसंद जोड़ने वाले"], [Object.keys(vil).length, "गाँव"]].map(function (x) { return '<div><b>' + x[0] + '</b><small>' + x[1] + '</small></div>'; }).join("") + '</div>' +
      '<h3 class="sec">📈 पिछले 7 दिन — रोज़ नए खाते</h3><div class="mbar">' + bars + '</div>' +
      '<div class="kgrid"><a class="kb" download="khate.csv" href="data:text/csv;charset=utf-8,' + encodeURIComponent("\ufeff" + csv) + '">⬇ पूरी सूची (CSV)</a><a class="kb" target="_blank" rel="noopener" href="https://analytics.google.com/">📊 पेज विज़िट (Analytics)</a><button type="button" class="kb" data-own="r">🔄 ताज़ा करें</button><button type="button" class="kb" data-own="x">🚪 एडमिन लॉगआउट</button></div>' +
      '<h3 class="sec">🗺 जिला-वार</h3><div class="chips wrapc">' + top(zil, 80).map(function (k) { return '<span class="chip">' + esc(k) + ' <small>' + zil[k] + '</small></span>'; }).join("") + '</div>' +
      '<h3 class="sec">🏡 गाँव-वार</h3><div class="chips wrapc">' + top(vil, 60).map(function (k) { return '<span class="chip">' + esc(k) + ' <small>' + vil[k] + '</small></span>'; }).join("") + '</div>' +
      (Object.keys(nahi).length ? '<h3 class="sec">➕ सूची में नहीं मिले गाँव</h3><p class="intro">नाम और जिला पक्का करके भेज दीजिए, सूची में जुड़ते ही सबको दिखेंगे।</p><textarea class="gnahi" readonly rows="4">' + esc(Object.keys(nahi).join("\n")) + '</textarea><button type="button" class="kb" data-own="c">📋 कॉपी करें</button>' : "") +
      '<h3 class="sec">🎤 सबसे पसंद के कलाकार</h3>' + li(ar, 10) +
      '<h3 class="sec">❤️ सबसे पसंद के वीडियो</h3>' + li(vv, 15, vt, pt) +
      '<h3 class="sec">📜 सबसे पसंद के पाठ</h3>' + li(fv, 15, null, pt) +
      '<h3 class="sec">👥 सभी खाते (नए पहले)</h3><ul class="mus">' + L.map(function (u) { return '<li><b>' + esc(u.name || "—") + '</b> <small>' + esc(u.gs || "") + (u.gs !== u.village ? ' <i>(लिखा था: ' + esc(u.village) + ')</i>' : "") + '</small><div class="mub"><a href="tel:+91' + u.id + '">' + K.ic("phone") + ' कॉल</a><button type="button" data-cp="' + u.id + '">' + K.ic("copy") + ' <b>' + u.id + '</b></button><button type="button" class="wa" data-wn="' + u.id + '" data-nm="' + esc(u.name) + '">' + K.ic("wa") + ' WhatsApp</button></div><small>जुड़े ' + new Date(u.created).toLocaleDateString("hi-IN") + ' · आख़िरी बार ' + new Date(u.seen).toLocaleDateString("hi-IN") + ' · ' + (u.visits || 0) + ' बार · ❤️ ' + ((u.fav || []).length + (u.vfav || []).length) + '</small></li>'; }).join("") + '</ul>' +
      '<p class="intro"><small>ताज़ा: ' + new Date().toLocaleString("hi-IN") + '</small></p>';
    /* v158: नंबर दबाओ तो कॉपी; WhatsApp दबाओ तो पहले पूछे कि किस WhatsApp से. Android में package लिखने से वही ऐप खुलता है */
    function cop(n) { K.copyText(n).then(function () { toast("नंबर " + n + " कॉपी हो गया"); }, function () { toast("कॉपी नहीं हो पाया"); }); }
    function waSe(n, nm) {
      var and = /Android/i.test(navigator.userAgent), ul = store.get("waulta", "") === "1", w = document.createElement("div"); w.className = "shs noprint"; w.setAttribute("role", "dialog");
      function pata(p) { return and ? "intent://send/?phone=91" + n + "#Intent;scheme=whatsapp;" + (p ? "package=" + p + ";" : "") + "S.browser_fallback_url=" + encodeURIComponent("https://wa.me/91" + n) + ";end" : "https://wa.me/91" + n; }
      function likho() {
        var A = ["com.whatsapp", "WhatsApp", "हरा, फ़ोन के निशान वाला"], B = ["com.whatsapp.w4b", "WhatsApp Business", "“B” के निशान वाला"], P = ul ? [B, A] : [A, B];
        w.innerHTML = '<div class="shb wse"><button class="mb shx" type="button" aria-label="बंद करें">✕</button><div class="shh">किस WhatsApp से बात करनी है?</div><p class="sht">' + esc(nm || "") + ' · ' + n + '</p>' + (and ? P.map(function (p, i) { return '<a href="' + pata(p[0]) + '"><i>' + (i + 1) + '</i><span><b>' + (i + 1) + ' नंबर वाला WhatsApp</b><small>' + p[1] + ', ' + p[2] + '</small></span></a>'; }).join("") + '<a href="' + pata("") + '"><i>?</i><span><b>फ़ोन से पूछने दें</b><small>दो एक जैसे WhatsApp हों तो यह दबाइए</small></span></a><button type="button" data-ul>1 और 2 उल्टे हैं? यहाँ दबाइए</button>' : '<a href="' + pata("") + '"><i>1</i><span><b>WhatsApp खोलें</b></span></a>') + '<button type="button" data-cp="' + n + '">नंबर कॉपी करें, WhatsApp में ख़ुद खोजूँगा</button></div>';
      }
      likho(); document.body.appendChild(w); function band() { w.remove(); K.ovShut(band); } K.ovOpen(band);
      w.onclick = function (e) { if (e.target.closest("[data-ul]")) { ul = !ul; store.set("waulta", ul ? "1" : ""); return likho(); } var c = e.target.closest("[data-cp]"); if (c) { cop(n); return band(); } if (e.target === w || e.target.closest(".shx")) return band(); if (e.target.closest("a")) setTimeout(band, 400); };
    }
    box.querySelectorAll(".mub button").forEach(function (b) { b.onclick = function () { if (b.hasAttribute("data-cp")) cop(b.getAttribute("data-cp")); else waSe(b.getAttribute("data-wn"), b.getAttribute("data-nm")); }; });
    var cx = document.createElement("section"); cx.id = "chhoota"; box.insertBefore(cx, box.firstChild); // v115: विक्रम जी के लिए "क्या छूटा है"
    getJ("/malik.json").then(function (j) {
      cx.innerHTML = '<h3 class="sec">📋 विक्रम जी, पूरा हिसाब</h3><p class="intro">नाम दबाइए, सूची खुलेगी। जो काम पूरा होता है वह अपने-आप “हो गया” में चला जाता है।</p>' + j.g.map(function (g) { return '<details class="box mhs"><summary>' + esc(g[0]) + ' <small class="cnt">' + g[1].length + '</small></summary><ul class="mus">' + g[1].map(function (q) { return '<li><b>' + esc(q[0]) + '</b><br><small>' + esc(q[1]) + '</small></li>'; }).join("") + '</ul></details>'; }).join("") + '<div class="kgrid"><a class="kb" target="_blank" rel="noopener" href="' + esc(j.s) + '">📞 संपर्क और पूरी सूची (निजी शीट)</a></div>';
    }, function () { cx.remove(); });
    box.querySelectorAll("[data-own]").forEach(function (b) { b.onclick = function () {
      if (b.getAttribute("data-own") === "c") { var ta = box.querySelector(".gnahi"); ta.select(); try { navigator.clipboard.writeText(ta.value).then(function () { toast("📋 कॉपी हो गया"); }, function () { document.execCommand("copy"); }); } catch (x) { document.execCommand("copy"); } }
      else if (b.getAttribute("data-own") === "r") { box.innerHTML = '<p class="intro">ताज़ा हो रहा है…</p>'; fbReady(function (F) { F.allUsers().then(function (L2) { ownerReport(box, L2); }, function (x) { box.innerHTML = '<p class="acerr">' + errMsg(x) + '</p>'; }); }); }
      else fbReady(function (F) { F.ownerLogout().then(function () { store.set("kcowner", ""); var w = document.getElementById("ownrep"); if (w) w.remove(); else location.reload(); }); });
    }; });
  }
  return ownerDikhao;
};
