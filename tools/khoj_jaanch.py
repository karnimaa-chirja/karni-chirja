#!/usr/bin/env python3
"""साइट की खोज की कसौटी (v197): असली खोजें और हर एक का सही पहला नतीजा, और 6 गुना धीमे फ़ोन पर समय.
python3 tools/khoj_jaanch.py [public] [--samay] [--sab]: अंक; --samay = धीमे फ़ोन का नाप भी; --sab = हर खोज का पहला नतीजा दिखाओ. 95% से कम हो तो exit 1
नई खोज जोड़नी हो तो S में एक पंक्ति: (क्या लिखा, सही पते का रूप). गाँव का सही पता G(निर्देशिका की पंक्ति-संख्या …) से"""
import functools, http.server, json, re, sys, threading, unicodedata
from pathlib import Path
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent; A = [a for a in sys.argv[1:] if a[:2] != "--"]; OUT = Path(A[0]).resolve() if A else R / "public"
N = lambda s: unicodedata.normalize("NFC", s)
_g = json.load(open(R / "public/gaon.json", encoding="utf-8")); _p = R / "data/gaon-pata.json"; _p = json.load(open(_p, encoding="utf-8"))["पते"] if _p.exists() else {}; _p = {str(i): _p[k] for i, x in enumerate(_g["g"]) if (k := "|".join(N(y) for y in x[:3])) in _p}


def G(*I):
    o = []
    for i in I: o += ([f"/samaj/gaon/{_p[str(i)]}/"] if str(i) in _p else []) + [f"/samaj/gaon/?g={i}", "/samaj/gaon/?q=" + N(_g["g"][i][0])]
    return "^(" + "|".join(re.escape(x) for x in o) + ")$"


C = lambda n: rf"^/c/{n}/"; K = lambda *s: f"^/kalakar/({'|'.join(s)})/$"; SA = lambda s: f"^/sahitya/{s}/$"; MA = lambda s: f"^/mata/{s}/$"
S = [
    # गाँव
    ("भादरेश", G(823)), ("भादरेस", G(823)), ("bhadresh", G(823)), ("ભાદરેશ", G(823)), ("धारोई", G(846)), ("dharoi", G(846)), ("देशनोक", G(905)), ("deshnok", G(905)),
    ("दासोड़ी", G(922)), ("झणकली", G(843)), ("झनकली", G(843)), ("बालेवा", G(851)), ("balewa", G(851)), ("जालीपा", G(820)), ("सींथल", G(906)), ("sinthal", G(906)), ("सेवापुरा", G(247)), ("मूंजासर", G(883)),
    ("पांचेटिया", G(687)), ("आरंग", G(836)), ("मोरझर", G(1210)), ("लूणावास", G(160, 422)), ("धारवी", G(1535)), ("गाँव धारोई", G(846)), ("भादरेश गाँव", G(823)), ("धारोई बाड़मेर", G(846)), ("बिराई", G(430)),
    # माँ
    ("करणी", MA("karni")), ("करणी माता", MA("karni")), ("karni mata", MA("karni")), ("आवड़ माँ", MA("aavad")), ("हिंगलाज", MA("hinglaj")), ("hinglaj", MA("hinglaj")), ("देवल", MA("deval")), ("राजल माँ", MA("rajal")), ("इन्द्र बाईसा", MA("indra-baisa")), ("सोनल माँ", MA("sonal")), ("मेहाई", MA("karni") + "|" + SA("hinglajdan-kaviya/mehai-mahima")),
    # कवि: पहले कवि का पेज
    ("ईसरदास", SA("isardas-ji")), ("ईसरदास जी", SA("isardas-ji")), ("isardas", SA("isardas-ji")), ("ઈસરદાસ", SA("isardas-ji")), ("दुरसा आढ़ा", SA("dursa-adha")), ("dursa adha", SA("dursa-adha")), ("बांकीदास", SA("bankidas-asiya")), ("सूर्यमल्ल मिश्रण", SA("suryamal-mishran")), ("सूर्यमल", SA("suryamal-mishran")),
    ("ऊमरदान लाळस", SA("umardan-lalas")), ("चंद बरदाई", SA("chand-bardai")), ("काग बापू", SA("dula-kag")), ("पृथ्वीराज राठौड़", SA("prithviraj-rathore")), ("अलूनाथ", SA("alunath-kaviya")), ("आसाजी", SA("aasaji-rohadiya")),
    # ग्रंथ
    ("हरिरस", SA("isardas-ji/hariras")), ("hariras", SA("isardas-ji/hariras")), ("हरीरस", SA("isardas-ji/hariras")), ("देवियांण", SA("isardas-ji/deviyaan")), ("देवियाण", SA("isardas-ji/deviyaan")), ("deviyan", SA("isardas-ji/deviyaan")), ("नागदमण", SA("sanyaji-jhula/nagdaman")), ("वीर सतसई", SA("suryamal-mishran/veer-satsai")),
    ("राजिया रा दूहा", SA("kriparam-khidiya/rajiya-ra-duha")), ("वेलि क्रिसन रुकमणी", SA("prithviraj-rathore/veli")), ("शक्ति लीला सागर", SA("sohandan-ji/shakti-leela-sagar")), ("रघुनाथ रूपक", SA("manchharam-sevag/raghunath-rupak")), ("कागवाणी", SA("dula-kag/kagvani-[34]")),
    # चिरजा: नंबर और आधी पंक्ति
    ("12", C(12)), ("६१", C(61)), ("चिरजा 109", C(109)), ("chirja 37", C(37)), ("थे तो जोधाणे पधारो", C(1)), ("देषाणां री ओलु", C(37)), ("थारो अद्भुत रूप अनूप", C(49)), ("बीसहथी मोरी मात", C(13)), ("और किणने जाय कहूं", C(121)), ("आज म्हारे करनादे घर", C(109)), ("कहो क्या कीमत है", C(61)), ("tho adbhut roop anoop", C(49)), ("मुलतान सूं", C(73)),
    # गायक
    ("नारायणदान", K("narayandan")), ("नारायणदान रतनू", K("narayandan")), ("narayan dan", K("narayandan")), ("रतनदान बारहठ", K("ratandan")), ("गोविंददान देपावत", K("govinddan")), ("कल्याण सिंह पलावत", K("kalyansinghpalawat")), ("विशाल सिंह कविया", K("vishalsinghkaviya")), ("कंचनवर्षा बीठू", K("kanchanvarshabithu")), ("प्रकाश माली", K("prakashmali")), ("छोटू सिंह रावणा", K("chotusinghrawna")), ("kirtidan gadhvi", K("kirtidangadhvi")),
    # विषय और पेज
    ("पाबूजी", "^/vishay/pabuji/$|" + SA("bankidas-asiya/pabuji-geet")), ("महाराणा प्रताप", "^/vishay/maharana-pratap/$"), ("कवि कोश", "^/samaj/kavi/$"),
]
PEHLA = """()=>{const o=document.querySelector('#usr');if(!o)return null;const w=/खोज रहे हैं/.test(o.textContent)||o.hasAttribute('data-wait'),a=[...o.querySelectorAll('a[href],button.bj,[data-gkh],.chip')].filter(x=>!x.closest('.hub'))[0];
return [w,a?(a.getAttribute('href')||(a.matches('.bj')?'वीडियो: '+a.textContent:a.matches('.chip')?'सुझाव: '+a.textContent:'पूरे पाठ का बटन')):'']}"""


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
def sarvar(d):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(d))); threading.Thread(target=s.serve_forever, daemon=True).start(); return f"http://127.0.0.1:{s.server_port}"


def ank(b, B, dikhao=False):
    c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, service_workers="block"); c.route("**/*", lambda r: r.continue_() if r.request.url.startswith(B) else r.abort())
    g = c.new_page(); er = []; g.on("pageerror", lambda x: er.append(str(x)[:200])); g.goto(B + "/kosh/"); g.evaluate("document.querySelector('.usb').click()"); g.wait_for_selector("#uq"); g.wait_for_timeout(3000); sahi = 0; galat = []
    for q, w in S:
        g.fill("#uq", ""); g.wait_for_timeout(30); g.fill("#uq", q); pr = None; ek = 0
        for _ in range(60):  # नतीजा ठहर जाए: 700 मिलीसेकंड तक वही रहे
            g.wait_for_timeout(100); z = g.evaluate(PEHLA)
            ek = ek + 1 if z == pr and z and not z[0] else 0; pr = z
            if ek >= 7: break
        u = N(unquote((pr or [0, ""])[1])); ok = bool(re.search(w, u)); sahi += ok
        if not ok: galat.append((q, u))
        if dikhao: print("✓" if ok else "✗", q, "→", u)
    c.close(); return sahi, galat, er


def samay(b, B, mandi=6):
    """धीमा फ़ोन: खुलते समय और लिखते समय की सबसे लंबी रुकावट (long task), और लिखने से पहले नतीजे तक का समय"""
    c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, service_workers="block"); c.route("**/*", lambda r: r.continue_() if r.request.url.startswith(B) else r.abort())
    g = c.new_page(); g.add_init_script("window.__lt=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>__lt.push([e.startTime,e.duration]))).observe({type:'longtask',buffered:true})")
    g.goto(B + "/kosh/"); g.wait_for_timeout(2500); s = c.new_cdp_session(g); s.send("Emulation.setCPUThrottlingRate", {"rate": mandi}); g.wait_for_timeout(500)
    LT = "t=>Math.round(Math.max(0,...__lt.filter(x=>x[0]>=t).map(x=>x[1])))"
    t = g.evaluate("()=>{const t=performance.now();document.querySelector('.usb').click();return [t,performance.now()-t]}"); dibba = round(t[1]); g.wait_for_timeout(9000); khulna = g.evaluate(LT, t[0]); L = []
    LIKHO = """q=>new Promise(ok=>{const i=document.querySelector('#uq'),o=document.querySelector('#usr'),t=performance.now(),p=o.innerHTML;i.value=q;
      const m=new MutationObserver(()=>{if(o.querySelector('a[href]')&&o.innerHTML!==p){m.disconnect();ok(performance.now()-t)}});m.observe(o,{childList:true,subtree:true});i.dispatchEvent(new Event('input',{bubbles:true}));setTimeout(()=>{m.disconnect();ok(9999)},9000)})"""
    t1 = g.evaluate("performance.now()")
    for q in ("भादरेश", "ईसरदास", "नारायणदान", "थारो अद्भुत रूप", "हरिरस", "dharoi"): L.append(round(g.evaluate(LIKHO, q))); g.wait_for_timeout(1800)
    r = dict(डिब्बा=dibba, खुलने_की_रुकावट=khulna, लिखने_की_रुकावट=g.evaluate(LT, t1), पहला_नतीजा=L); c.close(); return r


if __name__ == "__main__":
    with sync_playwright() as p:
        b = p.chromium.launch(); B = sarvar(OUT); n, x, er = ank(b, B, "--sab" in sys.argv)
        print(f"खोज की कसौटी: {len(S)} में से {n} सही ({n * 100 // len(S)}%)"); [print("  ✗", q, "→", u) for q, u in x]
        if er: print("  JS की गलती:", er[:3])
        if "--samay" in sys.argv: print("धीमा फ़ोन (6 गुना), मिलीसेकंड:", samay(b, B))
        b.close()
    sys.exit(n < .95 * len(S) or bool(er))
