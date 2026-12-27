#!/usr/bin/env python3
"""पोथीघर (v106): सारी सामग्री को ZIP में बाँधना, ताकि विक्रम जी के गूगल ड्राइव में रहे.
python3 tools/pothighar.py <निकास-फ़ोल्डर> [पन्नों-की-पढ़ाई का फ़ोल्डर] [विक्रम जी की भेजी फ़ाइलों का फ़ोल्डर]
ZIP इस खुले repo में नहीं रखने. ड्राइव का फ़ोल्डर और क्रम: docs/pothighar.md"""
import sys, json, glob, os, re, io, zlib, zipfile, subprocess, collections, datetime
from pathlib import Path
R = Path(__file__).resolve().parent.parent; os.chdir(R); sys.path.insert(0, "tools")
import saral
O = Path(sys.argv[1]); O.mkdir(parents=True, exist_ok=True); K = Path(sys.argv[2]) if len(sys.argv) > 2 else None; U = Path(sys.argv[3]) if len(sys.argv) > 3 else None
T = datetime.date.today().isoformat(); HADD = 6_700_000  # ड्राइव का connector एक बार में क़रीब 7 MB तक ही लेता है
def halka(p):
    """पन्ने का चित्र उसी नाप में, सिर्फ़ काला-सफ़ेद WebP: अक्षर वही रहते हैं, वज़न एक-तिहाई"""
    from PIL import Image
    x = io.BytesIO(); Image.open(p).convert("L").save(x, "WEBP", quality=45, method=4); return x.getvalue()
def bandho(nam, L):
    """L = [(ज़िप के अंदर का नाम, फ़ाइल या पाठ)]; बड़ा हो तो हिस्सों में"""
    out = []; z = None
    for a, f in L:
        b = f if isinstance(f, bytes) else f.read_bytes() if isinstance(f, Path) else f.encode()
        if z is None or (z.fp.tell() + len(zlib.compress(b, 6)) + 400 > HADD and z.namelist()):
            if z: z.close()
            p = O / f"{nam}{'-' + str(len(out) + 1) if out else ''}.zip"; out.append(p); z = zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED, compresslevel=9)
        z.writestr(a, b)
    if z: z.close()
    for p in out: print(p.name, p.stat().st_size, "फ़ाइलें", len(zipfile.ZipFile(p).namelist()))
    return out
S = Path("data/sangrah"); KAVI = json.loads((S / "kavi.json").read_text(encoding="utf-8")); AK = json.loads((S / "arth/_arthkar.json").read_text(encoding="utf-8")).get("किसका", {})
kv = {x["id"]: x for x in (KAVI if isinstance(KAVI, list) else KAVI.get("कवि", KAVI.get("list", [])))} if not (isinstance(KAVI, dict) and "bankidas-asiya" in KAVI) else KAVI
naam = lambda k: (kv.get(k) or {}).get("नाम") or k
lekh = lambda s: re.sub(r'[^\w .\-ऀ-ॿ]', " ", s).strip()
def bahar(v):  # arth/ की कोई भी कुंजी चुपचाप न छूटे
    return "\n".join(bahar(x) for x in v) if isinstance(v, list) else (" ".join(map(str, v.values())) if isinstance(v, dict) else str(v))
rachna, shak, panne_nahi, pura = [], [], [], []
panne = collections.defaultdict(list)
if K:
    for f in sorted((K / "tika").glob("*.txt")):
        for m in re.finditer(r"^@@ (?:छंद (\d+)-(\d+) · )?(\S+)$", f.read_text(encoding="utf-8"), re.M): panne[f.stem].append((m[1], m[2], m[3]))
for f in sorted(S.glob("rachna/*/*.json")):
    d = json.loads(f.read_text(encoding="utf-8")); k, i = f.parent.name, f.stem; r = f"{k}/{i}"; A = collections.defaultdict(list); b = d.get("पुस्तक") or {}
    a = S / f"arth/{r}.json"
    if a.exists():
        for q in json.loads(a.read_text(encoding="utf-8"))["p"]:
            for kk, vv in q[2].items():
                if kk not in ("c", "h", "sr", "q", "r"): A[q[0], q[1]].append(("[चित्र] " if kk == "i" else "[अर्थ/टिप्पणी] ") + bahar(vv))
    for z, j, x in saral.padho(k, i):
        A[z, j].append("[इस साइट के लिए तैयार] " + x["x"])
        if "पक्का नहीं" in x["x"]: shak.append((r, d["शीर्षक"], z, j, x["x"]))
    o = [d["शीर्षक"], "=" * 40, f"कवि: {naam(k)}", *([f"उपशीर्षक: {d['उपशीर्षक']}"] if d.get("उपशीर्षक") else []), f"पहचान: {r}", f"साइट पर: https://karni-chirja.web.app/sahitya/{r}/"]
    o += [f"पुस्तक - {a}: {c}" for a, c in b.items()] + ([f"अर्थ का आधार: {d['अर्थ_आधार']}"] if d.get("अर्थ_आधार") else []) + ([f"अर्थ/टिप्पणी किसकी: {AK[r]}"] if r in AK else []) + ([f"स्रोत: {json.dumps(d['स्रोत'], ensure_ascii=False)}"] if d.get("स्रोत") else []) + ([f"आभार: {d['आभार']}"] if d.get("आभार") else [])
    o += [f"छपे पन्नों के चित्र: {'हाँ, फ़ोल्डर 2 में ' + str(len(panne[k + '__' + i])) if panne.get(k + '__' + i) else 'नहीं'}", "", *map(bahar, d.get("परिचय", [])), ""]; M = []
    for z, x in enumerate(d["खंड"]):
        if x.get("t"): o += ["", f"## {x['t']}"]
        o += A.pop((z, -1), [])
        for j, y in enumerate(x["p"]):
            for kk, vv in y.items():
                if kk != "n": o.append(("" if kk == "l" else "(शीर्षक) " if kk == "s" else "") + bahar(vv))
            M += y.get("l", []); o += ["  " + t.replace("\n", "\n  ") for t in A.pop((z, j), [])] + [""]
    for (z, j), t in A.items(): o += [f"[और टिप्पणी, भाग {z + 1}, जगह {j}]"] + t
    s = "\n".join(o) + "\n"; L = set(s.split("\n")); assert all(set(l.split("\n")) <= L for l in M), r
    if not d.get("गद्य") and not panne.get(k + "__" + i): panne_nahi.append((r, d["शीर्षक"], b.get("नाम", "")))
    rachna.append((f"{lekh(naam(k))}/{lekh(d['शीर्षक'])} - {i}.txt", s)); pura.append((r, d["शीर्षक"], naam(k), b.get("नाम", ""), b.get("संपादक", ""), str(b.get("साल", "")), len(M), len(panne.get(k + "__" + i, []))))
D = lambda *P: [(str(p), p) for q in P for p in sorted(Path().glob(q)) if p.is_file()]
bandho(f"1-mool-rachnayen-{T}", rachna)
def kosh(f):
    d = json.loads(f.read_text(encoding="utf-8")); return f"kosh-{f.stem}.txt", f"https://karni-chirja.web.app/kosh/r/{f.stem}/\n" + "\n".join(f"{a}: {b}" for a, b in d.items() if a != "p") + "\n\n" + "\n".join(bahar(list({a: b for a, b in x.items() if a not in ('sr',)}.values())) for x in d["p"])
bandho(f"1-gyan-kosh-1408-rachna-lekh-{T}", [kosh(f) for f in sorted(Path("data/kosh/paath").glob("*.json"))])
if K:
    st = {}; site = set()
    for f in sorted((K / "ocr").glob("*.txt")):
        a, _, t = f.read_text(encoding="utf-8").partition("\n"); st[os.path.basename(a)] = Path(a)
        if re.search("स्पेशल|हिंगलाज.{0,6}जय माँ|कलाकार.{0,30}साहित्य", t): site.add(os.path.basename(a))
    L = []; hua = set()
    for r, P in sorted(panne.items()):
        for n, (a, b, x) in enumerate(P, 1):
            if x in site or x in hua: continue
            hua.add(x); L.append((f"{r}/{n:03d}-" + (f"chhand-{int(a):03d}-{int(b):03d}" if a else "pahchan-baki") + ".webp", halka(st[x])))
    bandho(f"2-chhape-panne-{T}", L); bandho(f"3-chhapi-tika-{T}", [(p.name, p) for p in sorted((K / "tika").glob("*.txt"))] + [("sirf-tika/" + p.name, p) for p in sorted(K.glob("note-*__*.txt"))])
    print("पन्ने गए", len(hua), "| अपनी साइट के चित्र", len(site), "| पढ़े गए", len(st))
if U: bandho(f"4-perplexity-aur-khaton-ki-files-{T}", [(p.name, p) for p in sorted(U.iterdir()) if p.is_file() and p.suffix in (".zip", ".csv", ".txt", ".xlsx", ".pdf", ".docx", ".md")])
bandho(f"4-research-aur-prompt-{T}", D("docs/**/*", "data/bhajan-csv/*", "data/kosh/*", "PLAN.md", "HANDOFF.md", "CLAUDE.md"))
bandho(f"4-khoj-video-api-{T}", D("data/gherav/**/*"))
bandho(f"5-site-ka-data-aur-code-{T}", D("data/*.json", "data/sangrah/**/*", "data/kosh/paath/*", "data/kavi-kosh/*", "data/kag/*", "data/pustak/*", "data/sahitya/**/*", "data/chirja-samay/**/*", "src/**/*", "tools/**/*", "data/audio-orig/*.json", "*.md", "firebase.json", ".github/**/*"))
# साइट के चित्र, PDF और आवाज़ (150 MB) GitHub में पूरे रहते हैं; connector की सीमा से यहाँ नहीं
q = lambda *a: ",".join('"' + str(x).replace('"', '""').replace("\n", " ") + '"' for x in a)
(O / "suchi-sab-rachnayen.csv").write_text("﻿" + "\n".join([q("पहचान", "रचना", "कवि", "पुस्तक", "संपादक", "साल", "पंक्तियाँ", "पन्नों के चित्र")] + [q(*x) for x in pura]) + "\n", encoding="utf-8")
(O / "suchi-pakka-nahi.csv").write_text("﻿" + "\n".join([q("पहचान", "रचना", "भाग", "जगह", "जो लिखा है")] + [q(r, t, z + 1, j + 1, x) for r, t, z, j, x in shak]) + "\n", encoding="utf-8")
print("रचनाएँ", len(pura), "| पक्का नहीं", len(shak), "| जिनके पन्नों के चित्र नहीं", len(panne_nahi), "| उनमें पुस्तक वाली", sum(bool(x[2]) for x in panne_nahi))
