"""मूल पाठ की मुहर (v140): हर रचना के मूल पाठ की SHA-256 छाप data/mohar.json में. एक अक्षर, मात्रा या विराम भी बदले तो छाप अलग.
विक्रम जी (28-12-2026): "मूल रचना… बड़ी मुश्किल से… अलग-अलग जगह से आई है", उसमें कोई छेड़छाड़ न हो.
  python3 tools/mohar.py                     → मिलाओ: क्या बदला, क्या नया (check_site.py यही चलाता है; बदला हो तो build रुकता है)
  python3 tools/mohar.py naya                → सिर्फ़ नई रचनाओं पर मुहर
  python3 tools/mohar.py badla <चाबी> <कारण>  → सोच-समझकर सुधारे पाठ पर नई मुहर; पुरानी छाप और कारण इतिहास में रहता है
  python3 tools/mohar.py parkho <फ़ाइल>       → बाहर मिली किसी प्रति की पंक्तियाँ हमारे मूल से मिलाओ: कौन-सी पंक्ति बदली हुई है
चाबी: c/<चिरजा नंबर>, k/<ज्ञान-कोश की पोस्ट>, s/<कवि>/<रचना>. छाप सिर्फ़ छंदों की (अर्थ, टिप्पणी, चित्र नहीं), इसलिए अर्थ सुधारने से नहीं बदलती."""
import datetime, difflib, hashlib, json, re, sys, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; F = ROOT / "data/mohar.json"; J = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
def l_nikalo(x):
    if isinstance(x, dict):
        if isinstance(x.get("l"), list): yield from (y for y in x["l"] if isinstance(y, str))
        for k, v in x.items():
            if k != "l": yield from l_nikalo(v)
    elif isinstance(x, list):
        for y in x: yield from l_nikalo(y)
def sab():
    """{चाबी: [मूल पंक्तियाँ]}"""
    O = {f"c/{c['n']}": list(l_nikalo(c)) for c in J(ROOT / "data/chirja.json")}
    O.update({f"k/{f.stem}": L for f in (ROOT / "data/kosh/paath").glob("*.json") if (L := list(l_nikalo(J(f).get("p", []))))})
    O.update({f"s/{f.parent.name}/{f.stem}": list(l_nikalo(J(f).get("खंड", []))) for f in (ROOT / "data/sangrah/rachna").glob("*/*.json")})
    for f in sorted((ROOT / "data/sahitya").rglob("*.json")): O["g/" + f.relative_to(ROOT / "data/sahitya").with_suffix("").as_posix()] = [json.dumps(mool(J(f)), ensure_ascii=False, sort_keys=True)]
    return O
def mool(x):  # ग्रंथ: व्याख्या और शब्दार्थ छोड़कर बाकी पाठ
    if isinstance(x, dict): return {k: mool(v) for k, v in x.items() if k not in ("व्याख्या", "शब्दार्थ", "भावार्थ", "अर्थ")}
    return [mool(y) for y in x] if isinstance(x, list) else x
def chhap(L): return hashlib.sha256("\n".join(L).encode()).hexdigest()[:24]
def milao():
    P = J(F)["मुहर"] if F.exists() else {}; A = {k: chhap(L) for k, L in sab().items()}
    return [k for k in A if k in P and P[k] != A[k]], [k for k in A if k not in P], [k for k in P if k not in A], A
if __name__ == "__main__":
    c = sys.argv[1:] or ["dekho"]; badle, naye, gaye, A = milao(); D = J(F) if F.exists() else {"_": "tools/mohar.py बनाता है. हाथ से न बदलें", "मुहर": {}, "इतिहास": []}
    if c[0] == "naya": D["मुहर"].update({k: A[k] for k in naye}); D["मुहर"] = dict(sorted(D["मुहर"].items())); F.write_text(json.dumps(D, ensure_ascii=False, indent=0), encoding="utf-8"); print("नई मुहर", len(naye), "| बदले हुए (छुए नहीं)", badle)
    elif c[0] == "badla":
        if len(c) < 3: sys.exit("कारण लिखना ज़रूरी है")
        D["इतिहास"].append([str(datetime.date.today()), c[1], D["मुहर"].get(c[1], ""), A[c[1]], " ".join(c[2:])]); D["मुहर"][c[1]] = A[c[1]]; F.write_text(json.dumps(D, ensure_ascii=False, indent=0), encoding="utf-8"); print("मुहर बदली:", c[1])
    elif c[0] == "parkho":
        nz = lambda s: re.sub(r"[^\u0900-\u0963]+", " ", unicodedata.normalize("NFC", s)).strip(); M = {}
        for k, L in sab().items():
            for l in L:
                if len(nz(l)) > 12: M.setdefault(nz(l), (k, l))
        for l in Path(c[1]).read_text(encoding="utf-8").splitlines():
            if len(nz(l)) <= 12: continue
            if nz(l) in M: print("✓", l); continue
            m = difflib.get_close_matches(nz(l), M, 1, .72); print("✗ बदली:" if m else "? हमारे यहाँ नहीं:", l, *( ["\n    मूल:", M[m[0]][1], M[m[0]][0]] if m else []))
    else: print("मुहर वाली", len(A) - len(naye), "| बदली", badle, "| नई", naye[:10], len(naye), "| हटी", gaye[:10])
