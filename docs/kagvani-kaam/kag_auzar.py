"""कागवाणी का औज़ार. चाहिए: poppler (pdftoppm, pdfimages, pdfinfo) और Pillow.
python3 kag_auzar.py panne <pdf> <भाग>          PDF के हर पन्ने का चित्र: kaam/bhag-<भाग>/p001.png …
python3 kag_auzar.py patti <भाग> <पन्ना> [पन्ना]  पढ़ने के लिए हर पन्ने के 3 बड़े टुकड़े: kaam/patti/
python3 kag_auzar.py foto <pdf> <भाग>           PDF के अंदर के असली चित्र, बिना बदले: kaam/asli-chitra/<भाग>/
python3 kag_auzar.py milao <पढ़ाई-1> <पढ़ाई-2>     दो पढ़ाइयों की मूल पंक्तियों का फ़र्क़
python3 kag_auzar.py jaanch <फ़ाइल> <भाग>        ढाँचा, छूटे पन्ने, छूटे अर्थ, सोरठे की मात्रा
python3 kag_auzar.py banao                      path/*.txt → json/ और padho.html
python3 kag_auzar.py zip                        KAGVANI-NATIJA.zip"""
import difflib, glob, html, json, os, re, subprocess, sys, zipfile
from pathlib import Path
K = Path("kaam")
def nagari(t): return "".join(chr(ord(c) - 0x180) if 0x0A81 <= ord(c) <= 0x0AEF else c for c in t)  # वही शब्द, देवनागरी अक्षर
def panne(pdf, b):
    d = K / f"bhag-{b}"; d.mkdir(parents=True, exist_ok=True)
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True, check=True).stdout)[1])
    for i in range(1, n + 1):
        o = d / f"p{i:03d}"
        if not o.with_suffix(".png").exists(): subprocess.run(["pdftoppm", "-f", str(i), "-l", str(i), "-scale-to", "2400", "-png", "-singlefile", pdf, str(o)], check=True)
    (d / "kitne.txt").write_text(str(n)); print("पन्ने:", n, "→", d)
def patti(b, a, z=None):
    from PIL import Image
    (K / "patti").mkdir(parents=True, exist_ok=True)
    for i in range(int(a), int(z or a) + 1):
        im = Image.open(K / f"bhag-{b}/p{i:03d}.png").convert("L"); W, H = im.size
        for k in range(3):
            y = int(H * (k * .31)); t = im.crop((0, y, W, min(H, y + int(H * .38)))); r = 1500 / W
            f = K / f"patti/{b}-p{i:03d}-{k + 1}.png"; t.resize((1500, int(t.height * r)), Image.LANCZOS).save(f); print(f)
def foto(pdf, b):
    d = K / f"asli-chitra/{b}"; d.mkdir(parents=True, exist_ok=True); subprocess.run(["pdfimages", "-all", "-p", pdf, str(d / "c")], check=True); print(len(list(d.iterdir())), "चित्र →", d)
def padh(f):
    """→ [रचना]; ढाँचा SANDESH.txt में"""
    R, chhode, bhool, c, P = [], {}, [], None, None
    for n, l in enumerate(Path(f).read_text(encoding="utf-8-sig").splitlines(), 1):
        l = l.strip()
        if not l or l[0] == "#": continue
        if l.startswith("=="):
            x = (l[2:].split("|") + [""] * 7)[:7]; P = dict(zip(("शीर्षक", "हिंदी_शीर्षक", "विधा", "राग", "छपा_पन्ना", "pdf_पन्ना", "नोट"), map(str.strip, x))); P["खंड"] = []; R.append(P); c = None
            if not P["pdf_पन्ना"]: bhool.append(f"पंक्ति {n}: PDF का पन्ना नहीं")
        elif l.startswith("--"):
            m = re.match(r"--\s*(\d+)(?:-(\d+))?\s*\|\s*(.+)", l)
            if m: chhode.update({i: m[3] for i in range(int(m[1]), int(m[2] or m[1]) + 1)})
            else: bhool.append(f"पंक्ति {n}: छोड़े पन्ने का ढंग '-- 2-5|कारण'")
        elif "|" not in l or P is None: bhool.append(f"पंक्ति {n}: समझ नहीं आई: {l[:40]}")
        else:
            a, x = l.split("|", 1); a = a.strip()
            if a in ("टीका", "हिंदी", "शब्द", "प्रसंग", "नोट"):
                if c is None: bhool.append(f"पंक्ति {n}: '{a}' से पहले मूल नहीं")
                else: c[a] = x.strip()
            else: c = {"अंक": a, "मूल": [y.strip() for y in x.split("|")]}; P["खंड"].append(c)
    return R, chhode, bhool
def matra(t):
    t = re.sub(r"\([^)]*\)|\S+[:ઃ](?=\s)", "", t); s = 0; A = re.findall(r"[અ-ઔક-હળ][઼]?(?:્[ક-હળ])*[ા-ૌૃ]?[ંઁઃ]?|.", t)
    for a in A:
        if not re.match("[અ-ઔક-હળ]", a): continue
        s += 2 if re.search("[આઈઊએઐઓઔાીૂેૈોૌં]", a) else 1
    return s
def ank(p): return [i for m in re.finditer(r"(\d+)(?:\s*-\s*(\d+))?", p) for i in range(int(m[1]), int(m[2] or m[1]) + 1)]
def jaanch(f, b):
    R, ch, B = padh(f); W = []; dekhe = set(ch); shak = 0
    for r in R:
        dekhe |= set(ank(r["pdf_पन्ना"])); nm = r["शीर्षक"][:30]
        if not r["खंड"]: B.append(f"{nm}: कोई पंक्ति नहीं")
        for c in r["खंड"]:
            t = " ".join(c["मूल"]); shak += t.count("{?}") + t.count("{...}")
            if not c.get("हिंदी"): B.append(f"{nm} [{c['अंक']}]: हिंदी नहीं")
            if re.search("[A-Za-z\u0900-\u0963]", t): B.append(f"{nm} [{c['अंक']}]: मूल में गुजराती के बाहर के अक्षर")
            if "सोरठ" in r["विधा"] and len(c["मूल"]) == 2:
                m = [matra(y) for l in c["मूल"] for y in re.split(r"[,;]", l + " ", maxsplit=1)]
                if len(m) == 4 and any(abs(x - y) > 1 for x, y in zip(m, (11, 13, 11, 13))): W.append(f"{nm} [{c['अंक']}]: मात्रा {m}, चित्र दोबारा देखो (बोली में घटती-बढ़ती भी है, पाठ मत बदलो)")
    k = K / f"bhag-{b}/kitne.txt"; hue = max(dekhe or {0}); chh = [i for i in range(1, hue + 1) if i not in dekhe]
    if chh: B.append(f"बीच के पन्ने न लिखे, न कारण बताया: {chh}")
    print(f"रचनाएँ {len(R)}, छंद {sum(len(r['खंड']) for r in R)}, शक की जगह {shak}, पन्ना {hue} तक" + (f" / {k.read_text()}" if k.exists() else ""))
    print(*("✗ " + x for x in B), *("⚠ " + x for x in W), sep="\n"); print("✓ ढाँचा ठीक" if not B else "✗ पहले ये सुधारो"); return not B
def milao(a, b):
    X, Y = ([f"{r['शीर्षक']}|{c['अंक']}|{l}" for r in padh(f)[0] for c in r["खंड"] for l in c["मूल"]] for f in (a, b)); n = 0
    for l in difflib.unified_diff(X, Y, "पढ़ाई-1", "पढ़ाई-2", lineterm="", n=0): n += l[0] in "+-" and l[:3] not in ("+++", "---"); print(l)
    print("फ़र्क़ वाली पंक्तियाँ:", n, "| हर एक चित्र में देखकर तय करो")
def banao():
    Path("json").mkdir(exist_ok=True); H = []; e = html.escape
    for f in sorted(glob.glob("path/*.txt")):
        R, ch, B = padh(f)
        if B: sys.exit(f"{f}: पहले jaanch चलाओ")
        for r in R:
            r["शीर्षक_देवनागरी"] = nagari(r["शीर्षक"])
            for c in r["खंड"]: c["देवनागरी"] = [nagari(l) for l in c["मूल"]]
        Path("json", Path(f).stem + ".json").write_text(json.dumps({"रचनाएँ": R, "छोड़े_पन्ने": ch}, ensure_ascii=False, indent=1), encoding="utf-8")
        for r in R:
            H.append(f"<article><h2 lang=gu>{e(r['शीर्षक'])}</h2><h3>{e(r['हिंदी_शीर्षक'])}</h3><small>{e(Path(f).stem)}, PDF पन्ना {e(r['pdf_पन्ना'])}</small>")
            for c in r["खंड"]:
                H.append("<section><p class=g lang=gu>" + "<br>".join(map(e, c["मूल"])) + "</p><p class=d>" + "<br>".join(map(e, c["देवनागरी"])) + "</p>")
                H += [f"<p class={k}><b>{t}</b> {e(c[a])}</p>" for a, k, t in (("टीका", "g", "ટીકા:"), ("हिंदी", "h", "अर्थ:"), ("शब्द", "h", "शब्द:"), ("प्रसंग", "h", "प्रसंग:")) if c.get(a)]; H.append("</section>")
            H.append("</article>")
    css = "body{font:18px/1.7 sans-serif;max-width:680px;margin:auto;padding:12px;background:#fbf6ec;color:#2b1d12}nav{position:sticky;top:0;background:#fbf6ec;padding:8px 0}button{font:inherit;padding:8px 14px;margin-right:6px;border:1px solid #8a4b22;border-radius:8px;background:#fff}button[aria-pressed=true]{background:#8a4b22;color:#fff}section{border-top:1px solid #dcc9a8;padding:6px 0}.off-g .g,.off-d .d,.off-h .h{display:none}"
    js = "document.querySelectorAll('button').forEach(b=>b.onclick=()=>{b.setAttribute('aria-pressed',!document.body.classList.toggle('off-'+b.id))})"
    Path("padho.html").write_text(f"<!DOCTYPE html><html lang=hi><meta charset=utf-8><meta name=viewport content='width=device-width'><title>कागवाणी</title><style>{css}</style><body class=off-d><nav><button id=g aria-pressed=true>ગુજરાતી</button><button id=d aria-pressed=false>देवनागरी</button><button id=h aria-pressed=true>हिंदी अर्थ</button></nav>{''.join(H)}<script>{js}</script></body></html>", encoding="utf-8"); print("json/ और padho.html बने")
def zipo():
    with zipfile.ZipFile("KAGVANI-NATIJA.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for d in ("path", "json", "foto"):
            for f in sorted(Path(d).rglob("*")):
                if f.is_file(): z.write(f)
        for f in ("padho.html", "foto-suchi.csv", "anukramanika.csv", "REPORT.txt", "SANDESH.txt", "kag_auzar.py"):
            if os.path.exists(f): z.write(f)
            else: print("⚠ नहीं मिली:", f)
    print("KAGVANI-NATIJA.zip", round(os.path.getsize("KAGVANI-NATIJA.zip") / 1e6, 1), "MB")
if __name__ == "__main__":
    F = {"panne": panne, "patti": patti, "foto": foto, "milao": milao, "jaanch": jaanch, "banao": banao, "zip": zipo}; a = sys.argv[1:]
    if not a or a[0] not in F: sys.exit(__doc__)
    if F[a[0]](*a[1:]) is False: sys.exit(1)
