"""खिसकने वाली पट्टियाँ (v140): पूरी सूची लिखो, पेज का वज़न यह संभालता है.
विक्रम जी (28-12-2026): "जो भी स्क्रॉल करने वाली लेफ़्ट से राइट वाली चीज़ें हैं… कम से कम 30 संख्या होनी चाहिए", और साथ में "फायरबेस की सीमा का ध्यान रखना".
काम: page() हर पेज यहाँ से गुज़ारता है. जिस पट्टी (class में "hs" या "bjr") में DIKHE से ज़्यादा कार्ड हों, उसके पहले DIKHE पेज में रहते हैं, बाकी /patti/<छाप>.json में.
app.js (pattiLao) उन्हें तभी लाता है जब कोई पट्टी को हाथ से खिसकाए. एक जैसी सूची दो पेजों पर हो तो फ़ाइल एक ही.
पूरी सूची बनाने वाले: sangrah.pattiyan (पोथियाँ), build.py (कलाकार, ★), suno.patti.  ginti() → हर पट्टी में कितने, check_site.py के लिए."""
import hashlib, json, re
DIKHE = 8; NAHI = ("smr", "fpt", "hscut", "kvsbig")  # smr: भजन-सम्राट के कार्ड बड़े हैं, सब पेज में
KHALI = {"img", "br", "input", "path", "circle", "rect", "line", "use", "hr", "source", "polyline", "ellipse", "polygon"}
TAG = re.compile(r"<(/?)([a-zA-Z][\w-]*)((?:\"[^\"]*\"|'[^']*'|[^>\"'])*?)(/?)>")
G = {}  # {छाप: कुल कार्ड}
def tukde(h):
    """अंदर के HTML के सबसे ऊपर वाले हिस्से"""
    o, d, z = [], 0, 0
    for m in TAG.finditer(h):
        if m[4] or m[2].lower() in KHALI:
            continue
        d += -1 if m[1] else 1
        if d == 0: o.append(h[z:m.end()]); z = m.end()
    return o if not h[z:].strip() and d == 0 else None
def band_kahan(h, i):
    """h[i:] एक खुले div के अंदर से शुरू: बंद होने की जगह"""
    d = 1
    for m in re.compile(r"<(/?)div\b").finditer(h, i):
        d += -1 if m[1] else 1
        if d == 0: return m.start()
def kaato(h, OUT, dikhe=DIKHE):
    o, z = [], 0
    for m in re.finditer(r'<div class="([^"]*)"([^>]*)>', h):
        C = m[1].split()
        if not ("hs" in C or {"bjr", "hot"} <= set(C)) or any(c in NAHI for c in C) or m.start() < z or "id=" in m[2]: continue
        j = band_kahan(h, m.end()); T = tukde(h[m.end():j]) if j else None
        dk = 4 if "jks" in C else dikhe  # झलक के कार्ड में पाठ ज़्यादा है
        if not T or len(T) <= dk + 3 or any("<fig" in t for t in T): continue  # लेख की तस्वीरें लेख का हिस्सा हैं, वे पेज में ही
        baki = json.dumps(T[dk:], ensure_ascii=False, separators=(",", ":")); k = hashlib.sha1(baki.encode()).hexdigest()[:10]
        f = OUT / "patti" / f"{k}.json"
        if k not in G: f.parent.mkdir(exist_ok=True); f.write_text(baki, encoding="utf-8")
        G[k] = len(T); o += [h[z:m.start()], f'<div class="{m[1]}" data-pt="{k}" data-kul="{len(T)}"{m[2]}>', "".join(T[:dk])]; z = j
    return "".join(o) + h[z:] if o else h
