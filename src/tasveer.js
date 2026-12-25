/* पुरखों की तस्वीर (v71) और लेखों के चित्र (v73) पूरी स्क्रीन पर. app.js तस्वीर छूने पर ही यह फ़ाइल चलाता है.
   पहले पेज वाला छोटा रूप तुरंत, फिर पूरे नाप का; नेट न हो तो छोटा ही रहता है.
   दो उँगलियाँ या दो बार छूना = बड़ी · उँगली = खिसकाओ · दाएँ-बाएँ = पेज की अगली तस्वीर · नीचे खींचो, ✕ या "वापस" = बंद */
window.__kcBada = function (a, ov) {
  var L = [].slice.call(document.querySelectorAll("[data-bada]")), i = Math.max(0, L.indexOf(a)), F = document.activeElement, H = document.documentElement;
  var w = document.createElement("div"); w.className = "ptz"; w.setAttribute("role", "dialog"); w.setAttribute("aria-modal", "true");
  w.innerHTML = '<img alt="" draggable="false"><button type="button" class="zxb" aria-label="बंद करें">✕</button>' + (L.length > 1 ? '<button type="button" class="zpb" aria-label="पिछली तस्वीर">‹</button><button type="button" class="znb" aria-label="अगली तस्वीर">›</button>' : "") + '<p></p>';
  var m = w.firstChild, cap = w.lastChild, s = 1, x = 0, y = 0, P = {}, n = 0, d0 = 0, s0 = 1, last = 0, moved = 0, sx = 0, sy = 0, tt = null;
  function put(anim) { m.style.transition = anim && !matchMedia("(prefers-reduced-motion:reduce)").matches ? "transform .2s" : "none"; m.style.transform = "translate(" + x + "px," + y + "px) scale(" + s + ")"; w.classList.toggle("zoo", s > 1.02); }
  function had() { var W = w.clientWidth, h = w.clientHeight, r = Math.min(W / m.naturalWidth, h / m.naturalHeight) || 1, a = Math.max(0, (m.naturalWidth * r * s - W) / 2), b = Math.max(0, (m.naturalHeight * r * s - h) / 2); x = Math.max(-a, Math.min(a, x)); y = Math.max(-b, Math.min(b, y)); }
  function zoom(k, cx, cy, anim) { var z = Math.max(1, Math.min(7, s * k)), q = z / s; cx -= w.clientWidth / 2; cy -= w.clientHeight / 2; x = cx - (cx - x) * q; y = cy - (cy - y) * q; s = z; had(); put(anim); }
  function show(j) { i = (j + L.length) % L.length; s = 1; x = y = 0; put(); var t = L[i].getAttribute("data-bada"); lao(); m.alt = t; w.setAttribute("aria-label", t); cap.textContent = t + (L.length > 1 ? "  " + (i + 1) + "/" + L.length : ""); w.classList.remove("zhi"); clearTimeout(tt); tt = setTimeout(function () { w.classList.add("zhi"); }, 3500); }
  function lao() { var g = L[i].querySelector("img"), q = L[i].href, k = i, b, z = L.length > 1 && L[(i + 1) % L.length].querySelector("img"); if (!g || g.src === q) m.src = q; else { m.src = g.src; b = new Image(); b.onload = function () { if (k === i) m.src = q; }; b.src = q; } if (z) new Image().src = z.src; }
  function band() { if (!w.parentNode) return; clearTimeout(tt); w.remove(); H.style.overflow = ""; document.removeEventListener("keydown", key); ov.shut(band); if (F && F.focus) F.focus({ preventScroll: true }); }
  function key(e) { var k = e.key; if (k === "Escape") band(); else if (k === "ArrowRight" && L.length > 1) show(i + 1); else if (k === "ArrowLeft" && L.length > 1) show(i - 1); else if (k === "+" || k === "=") zoom(1.5, w.clientWidth / 2, w.clientHeight / 2, 1); else if (k === "-") zoom(1 / 1.5, w.clientWidth / 2, w.clientHeight / 2, 1); else if (k === "Tab") { var B = w.querySelectorAll("button"), z = [].indexOf.call(B, document.activeElement); B[(z + (e.shiftKey ? -1 : 1) + B.length) % B.length].focus(); } else return; e.preventDefault(); }
  function two() { var k = Object.keys(P); return [P[k[0]], P[k[1]]]; }
  w.addEventListener("pointerdown", function (e) { if (e.target.closest("button")) return; try { w.setPointerCapture(e.pointerId); } catch (z) {} P[e.pointerId] = [e.clientX, e.clientY]; n++; if (n === 1) { moved = 0; sx = e.clientX; sy = e.clientY; } if (n === 2) { var t = two(); d0 = Math.hypot(t[0][0] - t[1][0], t[0][1] - t[1][1]); s0 = s; moved = 99; } });
  w.addEventListener("pointermove", function (e) {
    var p = P[e.pointerId]; if (!p) return; var dx = e.clientX - p[0], dy = e.clientY - p[1]; P[e.pointerId] = [e.clientX, e.clientY]; moved += Math.abs(dx) + Math.abs(dy);
    if (n === 2) { var t = two(), d = Math.hypot(t[0][0] - t[1][0], t[0][1] - t[1][1]); x += dx / 2; y += dy / 2; zoom(s0 * d / (d0 || 1) / s, (t[0][0] + t[1][0]) / 2, (t[0][1] + t[1][1]) / 2); }
    else if (s > 1.02) { x += dx; y += dy; had(); put(); }
    else if (n === 1) { x += L.length > 1 ? dx : dx / 4; y = Math.max(0, y + dy); put(); }
  });
  function up(e) {
    if (!P[e.pointerId]) return; delete P[e.pointerId]; n = Object.keys(P).length; if (n) { d0 = 0; s0 = s; return; }
    if (s <= 1.02) { var ax = x, ay = y; s = 1; x = y = 0; if (ay > 110 && ay > Math.abs(ax)) return band(); if (Math.abs(ax) > 60 && L.length > 1) return show(i + (ax < 0 ? 1 : -1)); put(1); }
    if (moved < 12) { var t = Date.now(); if (t - last < 320) { last = 0; s > 1.02 ? (s = 1, x = y = 0, put(1)) : zoom(2.6, e.clientX, e.clientY, 1); } else { last = t; w.classList.toggle("zhi"); clearTimeout(tt); } }
  }
  w.addEventListener("pointerup", up); w.addEventListener("pointercancel", up);
  w.addEventListener("wheel", function (e) { e.preventDefault(); zoom(e.deltaY < 0 ? 1.2 : 1 / 1.2, e.clientX, e.clientY); }, { passive: false });
  w.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; b.className === "zxb" ? band() : show(i + (b.className === "znb" ? 1 : -1)); });
  document.body.appendChild(w); H.style.overflow = "hidden"; document.addEventListener("keydown", key); ov.open(band); show(i); w.querySelector(".zxb").focus({ preventScroll: true });
};
