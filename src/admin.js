/* v156: एडमिन की रिपोर्ट (/sankalankarta/). लॉगिन के बाद ही उतरता है, आम पाठक के फ़ोन में कभी नहीं. K = app.js से मिले औज़ार */
window.__kcAdmin = function (K) {
  var esc = K.esc, toast = K.toast, getJ = K.getJ, fbReady = K.fbReady, errMsg = K.errMsg, store = K.store, saafGaon = K.saafGaon, gTodo = K.gTodo, gLikho = K.gLikho, ownerReport = K.dikhao;
  function ownerDikhao(box, L) {
    var now = Date.now(), D = 864e5;
    // v43: खाते वाला अपने दस्तावेज़ में कुछ भी लिख सकता है — इसलिए संख्या को संख्या, सूची को सूची बनाकर ही लो
    L.forEach(function (u) { u.visits = Math.max(0, Math.floor(Number(u.visits) || 0)); u.created = Number(u.created) || 0; u.seen = Number(u.seen) || 0; u.id = String(u.id).replace(/\D/g, ""); ["fav", "vfav"].forEach(function (k) { u[k] = Array.isArray(u[k]) ? u[k].filter(function (x) { return x && typeof x === "object"; }) : []; }); u.name = String(u.name || ""); u.village = String(u.village || ""); });
    function cs(x) { x = String(x).replace(/"/g, "'"); return '"' + (/^[=+\-@\t\r]/.test(x) ? "'" + x : x) + '"'; }
    function cnt(f) { return L.filter(f).length; }
    var vil = {}, zil = {}, nahi = {}, fv = {}, vv = {}, vt = {}, ar = {}, day = [0, 0, 0, 0, 0, 0, 0], visits = 0;
    var t0 = new Date(); t0.setHours(0, 0, 0, 0); t0 = t0.getTime();
    L.forEach(function (u) {
      visits += u.visits || 0;
      var m = saafGaon(u.village), t = m ? [m.g, m.d] : gTodo(u.village), g = m ? m.g + (m.d ? " (" + m.d + ")" : "") : u.village.trim() || "—"; u.gd = t; u.gs = m ? gLikho(m.g, m.d) : u.village; vil[g] = (vil[g] || 0) + 1;
      var z = t[1] || "जिला नहीं लिखा"; zil[z] = (zil[z] || 0) + 1; if (!m && u.village.trim()) nahi[u.village.trim()] = 1;
      var di = Math.floor((t0 + D - u.created) / D); if (u.created && di >= 0 && di < 7) day[6 - di]++;
      (u.fav || []).forEach(function (f) { var k = f.t || f.u; fv[k] = (fv[k] || 0) + 1; });
      (u.vfav || []).forEach(function (f) { vv[f.v] = (vv[f.v] || 0) + 1; vt[f.v] = (f.a || "") + (f.n ? " · चिरजा " + f.n : "") + " — " + (f.t || "").slice(0, 50); if (f.a) ar[f.a] = (ar[f.a] || 0) + 1; });
    });
    function top(o, n) { return Object.keys(o).sort(function (a, b) { return o[b] - o[a]; }).slice(0, n); }
    function li(o, n, lab) { var k = top(o, n); return k.length ? '<ol class="mtop">' + k.map(function (x) { return '<li>' + esc(lab ? lab[x] : x) + ' <small>(' + o[x] + ')</small></li>'; }).join("") + '</ol>' : '<p class="intro">अभी कुछ नहीं।</p>'; }
    L.sort(function (a, b) { return b.created - a.created; });
    var csv = "नाम,गाँव,जिला,जो लिखा था,मोबाइल,जुड़े,आख़िरी बार,बार आए,पसंद-पाठ,पसंद-वीडियो\n" + L.map(function (u) { return [cs(u.name), cs(u.gd[0]), cs(u.gd[1]), cs(u.village), u.id, new Date(u.created).toLocaleDateString("hi-IN"), new Date(u.seen).toLocaleDateString("hi-IN"), u.visits || 0, (u.fav || []).length, (u.vfav || []).length].join(","); }).join("\n");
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
      '<h3 class="sec">❤️ सबसे पसंद के वीडियो</h3>' + li(vv, 15, vt) +
      '<h3 class="sec">📜 सबसे पसंद के पाठ</h3>' + li(fv, 15) +
      '<h3 class="sec">👥 सभी खाते (नए पहले)</h3><ul class="mus">' + L.map(function (u) { return '<li><b>' + esc(u.name || "—") + '</b> <small>' + esc(u.gs || "") + (u.gs !== u.village ? ' <i>(लिखा था: ' + esc(u.village) + ')</i>' : "") + '</small><br><small>📱 <a href="https://wa.me/91' + u.id + '">' + u.id + '</a> · जुड़े ' + new Date(u.created).toLocaleDateString("hi-IN") + ' · आख़िरी बार ' + new Date(u.seen).toLocaleDateString("hi-IN") + ' · ' + (u.visits || 0) + ' बार · ❤️ ' + ((u.fav || []).length + (u.vfav || []).length) + '</small></li>'; }).join("") + '</ul>' +
      '<p class="intro"><small>ताज़ा: ' + new Date().toLocaleString("hi-IN") + '</small></p>';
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
