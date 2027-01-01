#!/usr/bin/env python3
"""छपा पाठ (v212): साइट पर पहले से लगी रचना को छपी पुस्तक के पन्ने से मिलाकर पुस्तक का पाठ मुख्य बनाना.
विक्रम जी (01-01-2027, 18:45): "जितना हो सके उतना जो लिखा गया है किताब में वही लोगों को दिखना चाहिए।"
  python3 tools/chhapa.py farq  <फ़ाइल>   → साइट के पाठ और छपे पाठ का फ़र्क़, शब्द-शब्द (कुछ नहीं बदलता)
  python3 tools/chhapa.py lagao <फ़ाइल>   → छपा पाठ मुख्य; पहले वाले पाठ का हर अलग शब्द उसी छंद के नीचे "पहले का पाठ" में; पुस्तक, पन्ना, मुहर साथ
  python3 tools/chhapa.py suchi           → नक्शाघर से: साइट की कौन-सी रचना की छपी पुस्तक मिल चुकी है और मिलान बाकी है
फ़ाइल docs/dingal-granth/chhapa/<नाम>.txt: @रचना कवि/id · @नाम, @संपादक, @प्रकाशक, @साल, @पन्ना, @नोट · @पहले 1,3,5 (पुराना छंद 1 अब नए छंद 1 पर, 2 अब 3 पर; न लिखो तो वही क्रम) · @शीर्षक, @परिचय (चाहें तो)
  फिर 1|पंक्ति|पंक्ति · &भावार्थ|शब्द=अर्थ|विचार|प्रसंग (लिखो तो बदलता है, न लिखो तो पुराना रहता है) · ~नोट
एक खंड वाली छोटी रचना के लिए; बड़े ग्रंथ पर अपना औज़ार. पढ़ने के नियम docs/PARI-PROMPT.md; {?} हो तो नहीं लगता."""
import difflib, json, re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "tools")); import pari
S = R / "data/sangrah"; J = lambda p: json.loads(p.read_text(encoding="utf-8"))
def kholo(f):
    M, C = {}, []
    for no, l in enumerate(Path(f).read_text(encoding="utf-8").splitlines(), 1):
        l = l.strip()
        if not l or l[0] == "#": continue
        if l[0] == "@": k, v = l[1:].split(" ", 1); M.setdefault(k, []).append(v.strip())
        elif re.match(r"\d+\|", l): a = l.split("|"); C.append({"l": a[1:], "~": []})
        elif l[0] == "&": C[-1]["&"] = l[1:]
        elif l[0] == "~": C[-1]["~"].append(l[1:].strip())
        else: sys.exit(f"पंक्ति {no} समझ नहीं आई: {l[:50]}")
    return M, C
shabd = lambda L: [w for x in L for w in re.sub(r"[|,;।॥.\"“”0-9०-९()!]+", " ", x).split()]
def alag(pu, na):
    """पुराने और छपे छंद के अलग शब्द: [(पुराना, छपा)]"""
    a, b = shabd(pu), shabd(na); return [(" ".join(a[i:j]), " ".join(b[k:l])) for t, i, j, k, l in difflib.SequenceMatcher(None, a, b, False).get_opcodes() if t != "equal"]
def taiyar(f):
    M, C = kholo(f); p = M["रचना"][0]; d = J(S / f"rachna/{p}.json"); assert len(d["खंड"]) == 1, "एक खंड वाली रचना पर ही"; P = [(i, x) for i, x in enumerate(d["खंड"][0]["p"]) if x.get("l")]
    G = [int(x) for x in M["पहले"][0].split(",")] if "पहले" in M else list(range(1, len(P) + 1)); assert len(G) == len(P) and max(G) <= len(C), (G, len(P), len(C)); return M, C, p, d, P, G
def farq(f):
    M, C, p, d, P, G = taiyar(f); print(f"{p}: साइट पर {len(P)} छंद, पुस्तक में {len(C)}")
    for (_, x), g in zip(P, G): print(f"  छंद {g}: " + ("; ".join(f"{a or '—'} → {b or '—'}" for a, b in alag(x["l"], C[g - 1]["l"])) or "एक जैसा"))
    if n := [i for i in range(1, len(C) + 1) if i not in G]: print("  साइट पर नहीं थे:", n)
def lagao(f):
    M, C, p, d, P, G = taiyar(f); t = Path(f).read_text(encoding="utf-8")
    if "{?}" in t or re.search("ल़|अै", "".join(x for c in C for x in c["l"])): sys.exit("{?}, ल़ या अै बाकी है")
    sh = d["खंड"][0]["p"][0] if "s" in d["खंड"][0]["p"][0] else None; b = bool(sh); naksha = {i: g - 1 + b for (i, _), g in zip(P, G)}; bh = S / f"bhav/{p}.txt"; ar = S / f"arth/{p}.json"; A = J(ar) if ar.exists() else {"पोस्ट": [], "p": []}
    if any("पहले साइट पर" in str(y[2]) for y in A["p"]): sys.exit("यह रचना पहले मिल चुकी है")
    A["p"] = [[z, naksha.get(c, c), x] for z, c, x in A["p"]]; B = {}
    if bh.exists():
        for l in bh.read_text(encoding="utf-8").splitlines():
            if m := re.match(r"#(\d+)\|(.*)", l): B[G[int(m[1]) - 1]] = m[2]
    for (i, x), g in zip(P, G):
        if o := alag(x["l"], C[g - 1]["l"]): A["p"].append([0, g - 1 + b, {"x": "पहले साइट पर (ज्ञान-कोश से) यह पाठ था: " + "; ".join(f"“{a}”" + (f" की जगह पुस्तक में “{c}”" if c else " पुस्तक में नहीं") if a else f"पुस्तक में “{c}” ज़्यादा" for a, c in o) + "।"}])
    for i, c in enumerate(C, 1):
        A["p"] += [[0, i - 1 + b, {"x": x}] for x in c["~"]]
        if "&" in c: B[i] = c["&"]
    hai = {y[1] for y in A["p"] if y[2].get("c")}  # टीका पहले से arth/ में
    if k := [i for i in range(1, len(C) + 1) if i not in B and i - 1 + b not in hai]: sys.exit(f"इन छंदों का भावार्थ नहीं: {k}")
    d["खंड"][0]["p"] = ([sh] if b else []) + [{"l": c["l"]} for c in C]; d["छंद"] = len(C); d["पंक्तियाँ"] = sum(len(c["l"]) for c in C); e = lambda k: " ".join(M.get(k, ["पता नहीं"]))
    d["पुस्तक"] = {"नाम": e("नाम"), "संपादक": e("संपादक"), "प्रकाशक": e("प्रकाशक"), "साल": e("साल"), "पन्ना": e("पन्ना"), "नोट": f"छपा पन्ना {e('पन्ना')}। मूल पाठ पुस्तक जैसा है; ज्ञान-कोश वाले पहले के पाठ में जहाँ शब्द अलग थे, वे उसी छंद के नीचे लिखे हैं।" + (" " + e("नोट") if "नोट" in M else "")}
    for k in ("शीर्षक", "उपशीर्षक"):
        if k in M: d[k] = e(k)
    if "परिचय" in M: d["परिचय"] = M["परिचय"]
    (S / f"rachna/{p}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); ar.parent.mkdir(exist_ok=True); ar.write_text(json.dumps(A, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    if B: bh.parent.mkdir(exist_ok=True); bh.write_text(f"# {d['शीर्षक']}\n!विचार\n" + "\n".join(f"#{i}|{B[i]}" for i in sorted(B)) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, str(R / "tools/mohar.py"), "badla", "s/" + p, f"छपी पुस्तक से मिलाया: {e('नाम')}, पन्ना {e('पन्ना')}"], check=True); print(f"✓ {p}: {len(C)} छंद, पुस्तक का पाठ मुख्य")
RUKE = {  # पन्ना देखा, पर छपा पाठ मुख्य नहीं बन सकता: कारण (v213)
    "kesari-singh-ji/chetavani-ra-chungatya": "दोहा संग्रह (325505 n61-65) में 13 हैं पर बिंदियाँ टूटी; जिज्ञासु (401026 n292) में 8 ही. पाठ-भेद लग गए. साफ़ प्रति चाहिए: “चारण” वर्ष 2 अंक 4 में कवि का अपना लेख",
    "mahadan-mehdu/chalkanechi-jogan": "परम्परा 20 (442351 n93-94) में अलग रूप: 9 छंद, रचयिता अज्ञात. ब्योरा पेज पर लगा; हमारे 25 छंद वाला पाठ रहे",
    "isardas-ji/hala-jhala": "प्राचीन राजस्थानी गीत 6 में इसका सिर्फ़ एक छंद (छपा 118) है; 50 छंद वाली पूरी छपी पुस्तक का स्कैन चाहिए",
    "suryamal-mishran/duv-sen-udaggan": "यह मिलान झूठा है: नक्शाघर में सिर्फ़ भाषा-सूचना “प्रायो व्रजदेशीया…” मिली, जो वंशभास्कर में हर जगह है. छंद का असली पन्ना ढूँढना है"}
def suchi():
    import nakshaghar as ng
    O = ng.lo_(); L = {}
    for s, g in O["ग्रंथ"].items():
        for x in g["टुकड़े"] + [y for y in O["गीत"] if y["स्कैन"] == s]:
            if isinstance(x, dict):
                for u, q in x.get("साइट", {}).items():
                    if u.startswith("sangrah/rachna/") and q >= .9: L.setdefault(u[15:], []).append((g["ग्रंथ"], x))
    n = 0
    for p, X in sorted(L.items()):
        d = J(S / f"rachna/{p}.json")
        if d.get("पुस्तक") or "anek-kavi" in p: continue
        if p in RUKE: print(f"[देखी हुई] {p}: {RUKE[p]}"); continue
        n += 1; print(f"{p} ({d['छंद']} छंद): " + " · ".join(f"{a[:34]} n{x['n'][0]} (छपा {x['छपा'][0]}) [{x['id']}]" for a, x in X if x.get("n")))
    print(f"{n} रचनाओं का मिलान बाकी")
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("farq", "lagao", "suchi"): sys.exit(__doc__)
    globals()[a[0]](*a[1:])
