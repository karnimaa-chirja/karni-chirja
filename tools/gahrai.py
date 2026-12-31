#!/usr/bin/env python3
"""गहराई (v130): हल्के अर्थ गहरे करने का पूरा काम एक जगह. भीतर kist (halke, lagao, samaan), jod (नाम) और vishay-jodo जुड़े हैं.
  python3 tools/gahrai.py lao [छंद=90]   → अगली रचनाएँ: पूरा पाठ, सूखे छंदों का अभी का अर्थ, जोड़
  python3 tools/gahrai.py parakho <फ़ाइल> → नए भावार्थ के वे शब्द जो न पाठ में हैं, न पुराने अर्थ में (जोड़ी हुई बात पकड़ने को; लगाने से पहले)
  python3 tools/gahrai.py lagao <फ़ाइल>  → परख, पुराने में मिलाना, लगाना, बही में दर्ज
  python3 tools/gahrai.py milao          → एक जैसे छंद में गहरा अर्थ ख़ुद पहुँचाना (lagao के अंत में अपने-आप)
  python3 tools/gahrai.py ginti          → कितने छंद देखे, कितने बाकी
फ़ाइल: "=== पोस्ट", फिर सिर्फ़ बदले छंद: छंद|भावार्थ|नए शब्द=अर्थ|विचार|प्रसंग (ख़ाली खाना = पहले वाला रहे; "-मर्म" = पुराना शब्द हटाओ), "विषय: niti kavita" (पढ़कर तय विषय, पुराना ग़लत हो तभी), और "ठीक: 2 5 7" (देखे, सीधे हैं, जैसे हैं वैसे ठीक).
हर सूखे छंद पर एक फ़ैसला ज़रूरी: बदला या ठीक. मापदंड docs/arth-gahrai.md."""
import difflib, json, re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import kist as T, kosh, paath, jod
BAHI = T.R / "data/kosh/gahrai.json"
KHALI = r"सिखात[ाी] है|सीख (?:देत|मिलत)|अद्भुत चित्रण|सुंदर (?:चित्रण|उपमा|वर्णन)|गहरी (?:बात|सीख)|मार्मिक|अनूठ[ाी]|बख़ूबी|दर्शात[ाी] है"
sookha = lambda q: not (q[2] or q[3])


def bahi():
    if BAHI.exists(): return json.loads(BAHI.read_text(encoding="utf-8"))
    return {}


def baki(B):
    """[(हल्कापन, पोस्ट, अर्थ, सूखे और अनदेखे छंद)]"""
    O = []
    for f in (T.R / "data/kosh/bhav").glob("*.txt"):
        i = int(f.stem)
        if i not in paath.ROW: continue
        Q = T.likha(i); S = [k for k, q in Q.items() if sookha(q) and k not in B.get(str(i), {}).get("ठीक", [])]
        if S: O.append(((T.halka(Q, T.chhand_of(i)) + len(S)) / len(Q), i, Q, S))
    return sorted(O, key=lambda x: (-x[0], x[1]))


def lao(n=90):
    """पूरा पाठ kaam/kist/gahrai-1.txt, -2… में (28 KB के पन्ने, ताकि छपाई बीच से न कटे); पहला पन्ना दिखता है"""
    import contextlib, io; b = io.StringIO()
    with contextlib.redirect_stdout(b): _lao(int(n))
    P, c = [], ""
    for x in re.split(r"(?m)^(?==== )", b.getvalue()):
        if c and len((c + x).encode()) > 28000: P.append(c); c = ""
        c += x
    P.append(c); [f.unlink() for f in T.GHAR.glob("gahrai-*.txt")]
    for j, x in enumerate(P, 1): (T.GHAR / f"gahrai-{j}.txt").write_text(x, encoding="utf-8")
    print(f"{len(P)} पन्ने: python3 tools/gahrai.py panna 2 …"); print(P[0])


def panna(j): print((T.GHAR / f"gahrai-{j}.txt").read_text(encoding="utf-8"))


def _lao(n):
    s = 0
    for h, i, Q, S in baki(bahi()):
        if s and s + len(S) > n: continue
        C = T.chhand_of(i); sab = " ".join(" ".join(C[k][0]) for k in Q if k in C); s += len(S); ter = set()
        N = [x[1] if isinstance(x, tuple) else str(x) for x in jod.naam(sab)]; v = T.vishay(i)
        print(f"\n=== {i} {re.sub('<[^>]+>', '', paath.ROW[i]['t'])[:90]} | सूखे {len(S)}/{len(Q)}" + (f" | विषय {v}" if v else "") + (f" | नाम {', '.join(N)}" if N else "") + ("" if any(q[3] for q in Q.values()) else " | भूमिका नहीं"))
        if g := T.gadya(i): print(g)
        for k, q in Q.items():
            L = []
            for l in (C[k][0] if k in C else ["(इकट्ठा अर्थ: हर दोहे का अलग लिखो, जैसे %s.1)" % k]):
                z = T.nf(l); L.append("~" if z in ter and len(z) > 12 else l.strip()); ter.add(z)
            print(f"{k}| " + " / ".join(L) + (f"\n  = {q[0]}" if k in S else "") + (f"\n  वि: {q[2]}" if q[2] else "") + (f"\n  प्र: {q[3]}" if q[3] else ""))
        if s >= n: break
    print(f"\n({s} सूखे छंद; ~ = दोहराई पंक्ति)")


def lagao(f):
    parakho(f)  # पहले बाहर के शब्द दिखें, फिर लगे
    N, TH, bhul, i, B, dekhe, waise = {}, {}, [], None, bahi(), {}, []
    for no, l in enumerate(Path(f).read_text(encoding="utf-8").splitlines(), 1):
        if l.startswith("==="): i = int(l.split()[1]); N[i], TH[i] = {}, []
        elif l.startswith("विषय:"): continue
        elif l.startswith("ठीक:"): TH[i] += l[4:].split()
        elif l.strip():
            k, *x = l.split("|")
            if k in N[i] or not 1 <= len(x) <= 4: bhul.append(f"{no}: दो बार या '|' की गिनती: {l[:40]}"); continue
            N[i][k] = [y.strip() for y in x] + [""] * (4 - len(x))
    o = []
    for i, Q in N.items():
        P, C = T.likha(i), T.chhand_of(i); S = [k for k, q in P.items() if sookha(q) and k not in B.get(str(i), {}).get("ठीक", [])]
        chhute = [k for k in S if k not in Q and k not in TH[i] and not any(x.startswith(k + ".") for x in Q)]
        if chhute: bhul.append(f"{i}: इन पर फ़ैसला नहीं: {' '.join(chhute)}")
        bhul += [f"{i} #{k}: ठीक भी लिखा और बदला भी, या ऐसा छंद नहीं" for k in TH[i] if k in Q or k not in P]
        for k in [k for k in Q if "." in k and k not in P and k.split(".")[0] in P]:  # इकट्ठा अर्थ था, अब हर दोहे का अलग
            m = k.split(".")[0]; w = P[m][1]; t = " ".join(C[k][0]) if k in C else ""
            P[k] = ["", "; ".join(x for x in w.split("; ") if x.split("=")[0].strip() in t), "", ""]
        for k in {k.split(".")[0] for k in Q if "." in k} & set(P): P.pop(k)
        for k, (b, s, v, p) in Q.items():
            if k not in P: bhul.append(f"{i} #{k}: ऐसा छंद नहीं"); continue
            a = P[k]; mool = " ".join(C[k][0]) if k in C else ""
            if b and a[0] and not v and not p and not s and k in S and difflib.SequenceMatcher(None, a[0], b).ratio() > .9: waise.append(f"{i} #{k}"); continue  # लगभग वही अर्थ: पुराना रहे, 'गहरा' न गिना जाए. देखे हुए छंद का छोटा सुधार हमेशा लगे (v131)
            for j, z in ((2, v), (3, p), (0, b)):
                if z and "पक्का नहीं" in a[j] and "पक्का नहीं" not in b + v + p: bhul.append(f"{i} #{k}: पुरानी '(पक्का नहीं)' वाली टिप्पणी मिट रही है: {a[j][:60]}")
            if (x := re.search(KHALI, " ".join((b, v, p)))) and T.nf(x[0])[:4] not in T.nf(mool): bhul.append(f"{i} #{k}: बना-बनाया वाक्य: '{x[0]}'. क्यों सुंदर है वह लिखो, या कुछ नहीं")
            if x := set(re.findall(r"\d{3,}", b + v + p)) - set(re.findall(r"\d{3,}", (mool + " ".join(" ".join(q) for q in P.values()) + paath.ROW[i]["t"]).translate(str.maketrans("०१२३४५६७८९", "0123456789")))): bhul.append(f"{i} #{k}: यह अंक न पाठ में है न पुराने अर्थ में: {x}")
            if v:
                z = T.nf(v)
                if y := next((d for t, d in dekhe.items() if difflib.SequenceMatcher(None, t, z).ratio() > .8), None): bhul.append(f"{i} #{k}: यही विचार {y} पर भी है")
                dekhe[z] = f"{i} #{k}"
            if len(v) > 330: bhul.append(f"{i} #{k}: विचार लंबा ({len(v)}): छोटा पर अच्छा")
            hat = {x.strip()[1:] for x in s.split(";") if x.strip().startswith("-")}; W = [x.strip() for x in a[1].split(";") if x.strip() and x.split("=")[0].strip() not in hat] + [x.strip() for x in s.split(";") if x.strip() and not x.strip().startswith("-")]
            P[k] = [b or a[0], "; ".join(W), v or a[2], p or a[3]]
        kram = {k: j for j, k in enumerate(C)}; o += [f"=== {i}", *("|".join([k, *q]) for k, q in sorted(P.items(), key=lambda x: kram.get(x[0], 9999)))]
    if bhul: sys.exit(f"✗ {len(bhul)} भूलें, कुछ नहीं लगाया:\n  " + "\n  ".join(bhul[:60]))
    for i, v in T.vishay_padho([f]).items(): T.vishay(i, v)
    out = T.GHAR / "gahra-sab.txt"; out.write_text("\n".join(o) + "\n", encoding="utf-8"); T.lagao(out)
    for i, Q in N.items():
        P = T.likha(i); b = B.setdefault(str(i), {}); b["तारीख"] = time.strftime("%d-%m-%Y", time.gmtime(time.time() + 19800)); b["ठीक"] = sorted({k for k, q in P.items() if sookha(q)} & {*b.get("ठीक", []), *TH[i], *Q}, key=lambda x: [int(y) for y in x.split(".")])
    BAHI.write_text(json.dumps(B, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    print(f"बही: {len(N)} रचनाएँ, {sum(map(len, N.values())) - len(waise)} छंद गहरे, {sum(map(len, TH.values())) + len(waise)} देखे और ठीक." + (f" लगभग वही लिखा था, इसलिए पुराना रहा: {', '.join(waise)}" if waise else "")); milao(); ginti()


def milao():
    """एक ही छंद दो रचनाओं में छपा हो तो गहरा अर्थ दोनों में: जहाँ विचार है या जो देखा जा चुका, वहाँ से सूखे जोड़ीदार में. जोड़ीदार का अपना पूरा भावार्थ नहीं दबता (v192), उसमें सिर्फ़ विचार और छूटे शब्द जुड़ते हैं"""
    B = bahi(); G, naya = {}, {}
    for x in (T.R / "data/kosh/bhav").glob("*.txt"):
        i = int(x.stem)
        if i not in paath.ROW: continue
        C = T.chhand_of(i)
        for k, q in T.likha(i).items():
            if k in C and len(z := T.sada_v(C[k][0])) > 20: G.setdefault(z, []).append((i, k, q))
    for L in G.values():
        if len({i for i, *_ in L}) < 2: continue
        S = sorted((x for x in L if x[2][2] or str(x[0]) in B), key=lambda x: (not x[2][2], -len(x[2][0])))
        for i, k, q in L:
            if S and sookha(q) and k not in B.get(str(i), {}).get("ठीक", []) and S[0][0] != i: naya.setdefault(i, {})[k] = S[0]
    if not naya: return print("जोड़ीदार छंद: सब मिले हुए")
    o = []
    for i, Q in naya.items():
        P = T.likha(i)
        for k, (_, _, q) in Q.items(): P[k] = [P[k][0] if len(P[k][0]) > .85 * len(q[0]) else q[0], "; ".join(dict.fromkeys(w.strip() for w in (q[1] + ";" + P[k][1]).split(";") if w.strip())), q[2], P[k][3]]
        o += [f"=== {i}", *("|".join([k, *q]) for k, q in P.items())]
    out = T.GHAR / "gahra-sab.txt"; out.write_text("\n".join(o) + "\n", encoding="utf-8"); T.lagao(out)
    for i, Q in naya.items(): b = B.setdefault(str(i), {}); b["ठीक"] = sorted({*b.get("ठीक", []), *(k for k, x in Q.items() if not x[2][2])}, key=lambda x: [int(y) for y in x.split(".")])
    BAHI.write_text(json.dumps(B, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8"); print("जोड़ीदार छंदों में पहुँचा: " + ", ".join(f"{i} ({len(Q)})" for i, Q in naya.items()))


def parakho(f, had=8):
    """पाठ से बाहर का शब्द अर्थ में न जुड़े: अनजाने शब्द छंद के साथ दिखाओ, फ़ैसला आँख का"""
    import collections; W = lambda t: re.findall(r"[\u0900-\u0963\u0970-\u097f]+", t); G = collections.Counter()
    for x in (T.R / "data/kosh/bhav").glob("*.txt"): G.update(T.nf(w)[:5] for q in T.likha(int(x.stem)).values() for w in W(q[0]))
    n = 0
    for x in re.split(r"(?m)^=== ", Path(f).read_text(encoding="utf-8"))[1:]:
        i = int(x.split()[0]); P, C = T.likha(i), T.chhand_of(i)
        for l in x.splitlines()[1:]:
            k, *q = l.split("|")
            if not q or not q[0]: continue
            a = P.get(k) or P.get(k.split(".")[0]) or [""] * 4; H = T.nf(" ".join(C[k][0]) if k in C else "") + " " + T.nf(" ".join(a + q[1:2]))
            if z := [w for w in dict.fromkeys(W(q[0])) if len(T.nf(w)) > 2 and G[T.nf(w)[:5]] < int(had) and T.nf(w)[:4] not in H and T.nf(w)[:3] not in H]: n += 1; print(f"{i} #{k}: {', '.join(z)}")
    print(f"{n} छंदों में बाहर के शब्द. हर एक देखो: दूसरे शब्द में वही बात है तो ठीक; नई बात है तो सुधारकर वही छंद दोबारा लगाओ.")


def ginti():
    X = baki(bahi()); print(f"गहराई: {len(bahi())} रचनाएँ देखी जा चुकीं; अनदेखे सूखे छंद **{sum(len(x[3]) for x in X):,}** ({len(X)} रचनाएँ).")


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    paath.load(T.R, kosh.LOC); {"lao": lao, "panna": panna, "lagao": lagao, "parakho": parakho, "milao": milao, "ginti": ginti}[sys.argv[1]](*sys.argv[2:])
