#!/usr/bin/env python3
"""डिज़ाइन सामग्री का पक्का भंडार (30-12-2026): saamagri/ में 542 चीज़ें, पारदर्शी पृष्ठभूमि, हर एक का नाम, नाप, रंग और कहाँ लगे.
python3 tools/saamagri.py                          क्या-क्या है, और क्या कहाँ लग चुका
python3 tools/saamagri.py dhundho <शब्द…>           नाम, श्रेणी या काम से ढूँढो (जैसे: पट्टी लाल, मेहराब ख़ाली, कलाकार)
python3 tools/saamagri.py dikhao <id या श्रेणी…>     एक चित्र में देखो → /tmp/saamagri.jpg
python3 tools/saamagri.py lagao <id> <नाम> [चौड़ाई]   साइट के लिए हल्की प्रति assets/img/roop/<नाम>.webp, साथ में तैयार CSS (चौड़ाई = फ़ोन पर px)
python3 tools/saamagri.py jodo <चित्र> <श्रेणी> "<नाम>"  नई चीज़ जोड़ो (पारदर्शी PNG/WebP, या सफ़ेद पृष्ठभूमि वाला)
python3 tools/saamagri.py pustika <फ़ोल्डर>           देखने वाले पेज (artifact) की फ़ाइलें बनाओ
नियम: माँ की असली फ़ोटो की जगह यहाँ का चित्र कभी नहीं; ये प्रेरित डिज़ाइन हैं, असली पुरावशेष बताकर मत लगाओ; "napasand" वाली चीज़ (घंटी, लकड़ी) मत लगाओ; अक्षर हमेशा HTML में."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent; S = ROOT / "saamagri"; F = S / "saamagri.json"
lo = lambda: json.loads(F.read_text(encoding="utf-8"))
def rakho(D): F.write_text(json.dumps(D, ensure_ascii=False, indent=0, separators=(",", ":")), encoding="utf-8")
def pankti(o, D): return f'{o["id"]:14} {o["darja"]} {o["w"]}×{o["h"]} (फ़ोन पर {o["chaudai_px"]} px तक साफ़)  {o["naam"]}' + (f'  ✗ नापसंद: {o["napasand"]}' if o.get("napasand") else "") + (f'  ✓ लगा: {", ".join(o["laga"])}' if o.get("laga") else "")
def dhundho(W, D):
    def ank(o):
        k = D["shreni"][o["shreni"]]; t = " ".join((o["id"], o["naam"], k["naam"], k["kahan"])).replace("ख़", "ख"); return all(w.replace("ख़", "ख") in t for w in W)
    return sorted((o for o in D["cheez"] if ank(o)), key=lambda o: (bool(o.get("napasand")), "कखग".index(o["darja"])))
def dikhao(L):
    n = 5; S_ = Image.new("RGB", (n * 230, -(-len(L) // n) * 210), "#F3E3C3"); d = ImageDraw.Draw(S_); f = ImageFont.load_default(16)
    for j, o in enumerate(L): i = Image.open(S / f'chitr/{o["id"]}.webp').convert("RGBA"); i.thumbnail((216, 180)); x, y = j % n * 230, j // n * 210; S_.paste(i, (x + 6, y + 24), i); d.text((x + 6, y + 3), o["id"], fill="#5b1216", font=f)
    S_.save("/tmp/saamagri.jpg", quality=88); print("/tmp/saamagri.jpg", len(L))
def lagao(o, naam, W, D):
    i = Image.open(S / f'chitr/{o["id"]}.webp'); w = min(i.width, round(2 * W)); h = round(i.height * w / i.width); i = i.resize((w, h), Image.LANCZOS) if w < i.width else i
    p = ROOT / f"assets/img/roop/{naam}.webp"; p.parent.mkdir(parents=True, exist_ok=True); i.save(p, "WEBP", quality=80, method=6); o.setdefault("laga", []); o["laga"] = sorted({*o["laga"], naam}); rakho(D)
    print(f"{p.relative_to(ROOT)}: {w}×{h}, {p.stat().st_size / 1024:.1f} KB" + (f"\n⚠ {W} px के लिए छोटा है; {i.width // 2} px से ऊपर धुँधला होगा" if o["w"] < 1.5 * W and o["shreni"] not in ("patti", "frame") else "")); u = f"/img/roop/{naam}.webp"; k = o.get("khali")
    if o["shreni"] in ("patti", "tamra", "frame") and k:
        t, r, b, l = (round(x * s / 100) for x, s in ((k[1], h), (100 - k[0] - k[2], w), (100 - k[1] - k[3], h), (k[0], w))); print(f'.{naam}{{border-style:solid;border-width:{t // 2}px {r // 2}px {b // 2}px {l // 2}px;border-image:url({u}) {t} {r} {b} {l} fill / 1 / 0 stretch}}  /* नाम जितना लंबा, पट्टी उतनी */')
    elif k: print(f'.{naam}{{position:relative;aspect-ratio:{w}/{h};background:url({u}) center/100% 100% no-repeat}}\n.{naam}>*{{position:absolute;left:{k[0]}%;top:{k[1]}%;width:{k[2]}%;height:{k[3]}%}}  /* पाठ या फ़ोटो की जगह; "ख़ाली" मेहराब में फ़ोटो पीछे (z-index:-1) */')
    else: print(f'<img src="{u}" width="{w}" height="{h}" alt="" loading="lazy" decoding="async">')
def khali(i):
    """बीच की पारदर्शी जगह: [बाएँ, ऊपर, चौड़ाई, ऊँचाई] प्रतिशत में; बीच भरा हो तो None"""
    import numpy as np; from scipy import ndimage as nd
    a = np.array(i)[..., 3]; h, w = a.shape; L, _ = nd.label(a < 128); k = L[h // 2, w // 2]
    if not k: return None
    y, x = np.where(L == k); return [round(100 * float(v), 1) for v in (x.min() / w, y.min() / h, (x.max() + 1 - x.min()) / w, (y.max() + 1 - y.min()) / h)]
def jodo(f, kat, naam, D):
    import numpy as np; i = Image.open(f).convert("RGBA"); a = np.array(i)
    if a[..., 3].min() > 250:  # सफ़ेद पृष्ठभूमि: किनारे से जुड़ा सफ़ेद हटाओ
        from scipy import ndimage as nd; L, _ = nd.label(a[..., :3].min(2) > 242); b = np.unique(np.r_[L[0], L[-1], L[:, 0], L[:, -1]]); a[..., 3] = np.where(np.isin(L, b[b > 0]), 0, 255); i = Image.fromarray(a)
    from scipy import ndimage as nd  # ChatGPT की PNG: उड़ते बिंदु हटाओ, 253 वाली पारदर्शिता को पूरा भरो
    a = np.array(i); L, n = nd.label(a[..., 3] > 8); g = nd.sum(a[..., 3] > 8, L, range(1, n + 1)); a[..., 3] = np.where(np.isin(L, 1 + np.flatnonzero(g > max(g) * .002)), a[..., 3], 0); m = np.median(a[..., 3][a[..., 3] > 200]); a[..., 3] = np.clip((a[..., 3].astype(float) - 10) * 255 / (m - 12), 0, 255).astype("uint8"); a[a[..., 3] == 0] = 0; i = Image.fromarray(a)
    i = i.crop(i.getbbox()); assert kat in D["shreni"], f"श्रेणी इनमें से: {', '.join(D['shreni'])}"
    n = max([int(o["id"].split("-")[1]) for o in D["cheez"] if o["shreni"] == kat] + [0]) + 1; q = f"{kat}-{n:02d}"; p = S / f"chitr/{q}.webp"; i.save(p, "WEBP", quality=92, method=6); m = max(i.size)
    D["cheez"].append({"id": q, "naam": naam, "shreni": kat, "w": i.width, "h": i.height, "kb": round(p.stat().st_size / 1024, 1), "rang": [], "khali": khali(i), "chadar": Path(f).name, "jagah": None, "darja": "क" if m >= 260 else "ख" if m >= 150 else "ग", "chaudai_px": i.width // 2}); D["shreni"][kat]["ginti"] += 1; rakho(D); print(q, i.size)
def pustika(o, D):
    """हर श्रेणी का एक इकट्ठा चित्र + सूची: कम फ़ाइलें, जल्दी खुले"""
    import shutil; o = Path(o); (o / "c").mkdir(parents=True, exist_ok=True); (o / "mool").mkdir(exist_ok=True); L = []
    for k in D["shreni"]:
        X = [x for x in D["cheez"] if x["shreni"] == k]; W = max([1100] + [x["w"] + 4 for x in X]); x_ = y_ = r = 0; P = []
        for x in sorted(X, key=lambda x: -x["h"]):
            if x_ + x["w"] + 4 > W: x_, y_, r = 0, y_ + r, 0
            P.append((x, x_, y_)); x_ += x["w"] + 4; r = max(r, x["h"] + 4)
        A = Image.new("RGBA", (W, y_ + r), (0, 0, 0, 0))
        for x, a, b in P: A.paste(Image.open(S / f'chitr/{x["id"]}.webp').convert("RGBA"), (a, b))
        A.save(o / f"c/{k}.webp", "WEBP", quality=90, method=5); pos = {x["id"]: (a, b) for x, a, b in P}
        L += [{"i": x["id"], "n": x["naam"], "s": k, "w": x["w"], "h": x["h"], "d": x["darja"], "p": x["chaudai_px"], "r": x["rang"], "k": x["khali"], "x": pos[x["id"]][0], "y": pos[x["id"]][1], "W": W, "H": y_ + r, "z": x.get("napasand", ""), "l": x.get("laga", [])} for x in X]
    (o / "cheez.json").write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in L) + "\n]", encoding="utf-8")
    (o / "shreni.json").write_text("[\n" + ",\n".join(json.dumps({"s": k, **v}, ensure_ascii=False) for k, v in D["shreni"].items()) + "\n]", encoding="utf-8")
    for f in (S / "mool").glob("*.webp"): shutil.copy(f, o / "mool")
    shutil.copy(S / "pustika.html", o / "index.html"); print(sum(f.is_file() for f in o.rglob("*")), "फ़ाइलें", sum(f.stat().st_size for f in o.rglob("*") if f.is_file()) // 1024, "KB")
if __name__ == "__main__":
    a = sys.argv[1:]; D = lo(); I = {o["id"]: o for o in D["cheez"]}
    if not a:
        print(len(I), "चीज़ें (क = बड़ी और साफ़, ख = बीच की, ग = छोटी)")
        for k, v in D["shreni"].items(): X = [o for o in I.values() if o["shreni"] == k]; print(f'{k:10} {len(X):3}  क {sum(o["darja"] == "क" for o in X):2}  {v["naam"]}: {v["kahan"]}. ध्यान: {v["dhyan"]}')
        print("लग चुकीं:", ", ".join(f'{o["id"]} → {"/".join(o["laga"])}' for o in I.values() if o.get("laga")) or "अभी कोई नहीं")
    elif a[0] == "dhundho": R = dhundho(a[1:], D); print("\n".join(pankti(o, D) for o in R[:40]), f"\n{len(R)} मिलीं")
    elif a[0] == "dikhao": dikhao([o for q in a[1:] for o in ([I[q]] if q in I else [o for o in I.values() if o["shreni"] == q])])
    elif a[0] == "lagao": lagao(I[a[1]], a[2], int(a[3]) if len(a) > 3 else I[a[1]]["chaudai_px"], D)
    elif a[0] == "jodo": jodo(a[1], a[2], a[3], D)
    elif a[0] == "pustika": pustika(a[1], D)
    else: sys.exit(__doc__)
