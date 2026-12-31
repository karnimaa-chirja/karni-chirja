#!/usr/bin/env python3
"""किस्त (v124): ज्ञान-कोश के अर्थ का पूरा काम एक ही औज़ार से. भीतर वही पुराने औज़ार (karkhana, kosh_kist, kosh_arth, shuru, phone_chitra) चलते हैं.
  python3 tools/kist.py lao [250]                 → कतार से इतने छंद की पूरी रचनाएँ, नाम लिखना, लंबी रचना हिस्सों में, पढ़ने का पाठ पन्नों में
  python3 tools/kist.py panna <अंक>                → पाठ का अगला पन्ना
  python3 tools/kist.py lagao <फ़ाइल> …             → लगाने से पहले पूरी परख (भूल हो तो कुछ नहीं लगता), जाने हुए शब्द और एक जैसे छंद अपने-आप, फिर लगाना और सहेजना
  python3 tools/kist.py pakka "<बात>" "<पता>|<पाठ>" … → अलग प्रति में build, जाँच, चित्र; सब ठीक हो तभी redesign पर. इस बीच अगली किस्त लिखते रहो
  python3 tools/kist.py halke [15]                → पहले लिखे अर्थों में सबसे हल्की रचनाएँ (docs/arth-gahrai.md के हिसाब से)
  python3 tools/kist.py gahra <पोस्ट>              → उस रचना का मूल और अभी का अर्थ, और सुधारने की फ़ाइल; सुधारकर फिर lagao
  python3 tools/kist.py haal [ruko]                → build और जाँच कहाँ है (ruko = पूरा होने तक, ज़्यादा से ज़्यादा 9 मिनट)
लिखने की फ़ाइल: "=== पोस्ट", फिर "छंद|भावार्थ|शब्द=अर्थ; …|विचार|प्रसंग". नियम और नमूना docs/AUZAR.md."""
import collections, contextlib, difflib, fcntl, io, json, os, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import kosh, paath, kosh_arth as K, karkhana as KK, bhandar as B
R = K.ROOT; GHAR = R.parent / "kaam" / "kist"; GHAR.mkdir(parents=True, exist_ok=True); PRATI = R.parent / "kc-bana"; HAL = GHAR / "haal.json"; PANNA = 11500
nf, N = KK.nf, B.N; LOG = GHAR / "bana.log"


def ch(*a, cwd=R, t=600):
    p = subprocess.run(list(map(str, a)), cwd=cwd, capture_output=True, text=True, timeout=t, stdin=subprocess.DEVNULL); return p.returncode, (p.stdout + p.stderr).strip()


def git(*a, cwd=R): return ch("git", "-c", "gc.auto=0", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", *a, cwd=cwd)


@contextlib.contextmanager
def taala():
    with open(GHAR / "taala", "w") as f: fcntl.flock(f, fcntl.LOCK_EX); yield


def sada_v(L): return B.V(re.sub(r"[\d०-९]", "", " ".join(L)))


def bante(L, v):
    """लंबे टुकड़े के हिस्से → (नई शुरुआत की पंक्तियाँ, कैसे)"""
    Z = [nf(x) for x in L]; C = collections.Counter(Z); n = len(L)
    P = [j + 2 for j, z in enumerate(Z) if C[z] > 1 and len(z) > 5 and j + 1 < n and Z[j + 1] != z]
    if len(P) >= 2 and max(b - a for a, b in zip([1, *P], [*P, n + 1])) <= 16: return [p for a, p in zip([1, *P], P) if p - a > 1], "टेर"
    A = [j for j, x in enumerate(L, 1) if re.search(r"[।॥|]{2}\s*[\d०-९]*\s*$|॥\s*[\d०-९]*\s*$", x)]
    if len(A) >= n * .4 and all(b - a <= 4 for a, b in zip(A, A[1:])):
        S = 2 if v == "दोहे" else 4; o, s = [], 1
        for j in A:
            if j + 1 - s >= S and j < n: o.append(j + 1); s = j + 1
        return o, "।।"
    o, s = [], 1
    while n - s > 11:
        e = next((j for j in [*range(s + 7, s + 11), *range(s + 6, s + 3, -1)] if j < n and re.search(r"[।॥!?]\s*$", L[j - 1])), s + 7); o.append(e + 1); s = e + 1
    return o, "देखो"


def kram():
    P = json.loads((R / "data/kosh/bhav-kram.json").read_text(encoding="utf-8"))["क्रम"]; YH = json.loads((R / "data/kosh/yahan.json").read_text(encoding="utf-8"))["यहाँ"]
    for i in P + [i for i in sorted(paath.HAI) if i not in P and paath.ROW[i]["v"] in K.PADYA and paath.ROW[i]["u"].replace(kosh.SRC, "") not in YH]:
        if str(i) in paath.NIYAM.get("अर्थ_नहीं", {}) or str(i) in paath.NIYAM.get("रुकी", {}): continue
        b = sum(not m for _, _, m in K.dohe(i))
        if b: yield i, b


def samaan():
    """अर्थ वाले छंद: सादा पाठ → (पोस्ट, चाबी, पंक्ति के हिस्से)"""
    H = {}
    for f in (R / "data/kosh/bhav").glob("*.txt"):
        i = int(f.stem); C = K.chhand(i); D = {str(n): L for n, L, _ in C} | {k: L for k, L, _ in K.dohe(i, C)}
        for l in f.read_text(encoding="utf-8").splitlines():
            if re.match(r"#\d", l):
                q = (l.split("|") + [""] * 4)[:5]; k = q[0][1:].split(":")[0]
                if k in D and len(sada_v(D[k])) > 12: H.setdefault(sada_v(D[k]), (i, k, q))
    return H


def vishay(i, naye=None):
    """v134: रचना के सारे विषय (vishay-tag.json शब्द देखकर, vishay-jodo.json पढ़कर); naye दो तो पढ़कर तय किए विषय ही रहें"""
    fT, fJ = R / "data/kosh/vishay-tag.json", R / "data/kosh/vishay-jodo.json"; tT, tJ = fT.read_text(encoding="utf-8"), fJ.read_text(encoding="utf-8")
    u = paath.ROW[i]["u"].replace(kosh.SRC, ""); T, J = json.loads(tT)["रचना"], json.loads(tJ)["रचना"]; a = (T.get(u) or [""])[0]
    if naye is None: return " ".join(dict.fromkeys((a + " " + J.get(str(i), "")).split()))
    HAI = {v["id"] for v in json.loads((R / "data/sangrah/vishay.json").read_text(encoding="utf-8"))["विषय"]}
    if not naye or (x := set(naye) - HAI): sys.exit(f"{i}: ऐसा विषय नहीं: {x if naye else 'ख़ाली'}. हैं: {' '.join(sorted(HAI))}")
    n = " ".join(naye)
    if a:
        tT, c = re.subn("(" + re.escape(json.dumps(u, ensure_ascii=False)) + r'\s*:\s*\[\s*)"' + re.escape(a) + '"', lambda m: m[1] + '"' + n + '"', tT); assert c == 1, i
        json.loads(tT); fT.write_text(tT, encoding="utf-8")
    if str(i) in J: tJ, c = re.subn(rf'("{i}":\s*)"[^"]*"', lambda m: m[1] + '"' + n + '"', tJ); assert c == 1, i
    elif not a: tJ = tJ.replace('"रचना": {\n', f'"रचना": {{\n"{i}": "{n}",\n', 1)
    json.loads(tJ); fJ.write_text(tJ, encoding="utf-8")


def gadya(i, had=900):
    """v134: छंद लेख के बीच हों तो आसपास का गद्य (किसने, किससे, कब कहा)"""
    t = " ".join(re.sub(r"<[^>]+>", "", x["x"]).strip() for x in json.loads((R / f"data/kosh/paath/{i}.json").read_text(encoding="utf-8"))["p"] if "x" in x and "~~" not in x["x"])
    return "" if len(t) < 60 else f"गद्य: {t[:int(had)]}" + (f" … (और {len(t) - int(had)} अक्षर: kist.py gadya {i} 9000)" if len(t) > int(had) else "")


def vishay_padho(F):
    """किस्त की फ़ाइलों से 'विषय:' की पंक्तियाँ"""
    i, D = None, {}
    for f in F:
        for l in Path(f).read_text(encoding="utf-8").splitlines():
            if l.startswith("==="): i = int(l.split()[1])
            elif l.startswith("विषय:"): D[i] = l[5:].split()
    return D


def lao(kitne=250):
    W, s = [], 0
    for i, b in kram():
        W.append(i); s += b
        if s >= int(kitne): break
    c, o = ch(sys.executable, "tools/shuru.py", "lo", "ज्ञान-कोश के अर्थ (kist.py)", *W); print(o.splitlines()[-1])
    if c: sys.exit(1)
    dekho, H, o = [], samaan(), []
    for i in W:
        for n, L, m in K.chhand(i):
            if len(L) > KK.LAMBA and not m and not paath.jodi(R, i, n) and len(paath.tukde(L)) < 2:
                P, kaise = bante(L, paath.ROW[i]["v"])
                if P:
                    with contextlib.redirect_stdout(io.StringIO()): KK.baanto(str(i), str(n), ",".join(map(str, P)))
                    paath.jodi.cache_clear()
                    if kaise == "देखो": dekho.append(f"{i} #{n} ({len(L)} पंक्ति) → {','.join(map(str, P))}")
    for i in W:
        r = paath.ROW[i]; C = K.dohe(i); ter = {z for z, n in collections.Counter(nf(l) for _, L, _ in C for l in set(L)).items() if n > 2}; d = set(); o.append(f"\n=== {i} {r['t'][:70]} | {r['p'][:28]} | {r['v']} | विषय: {vishay(i)}"); o += [gadya(i)] if gadya(i) else []
        for k, L, m in C:
            if m: continue
            if sada_v(L) in H: o.append(f"{k}| (एक जैसा छंद, अर्थ अपने-आप: {H[sada_v(L)][0]} #{H[sada_v(L)][1]})"); continue
            x = []
            for l in L:
                z = nf(l)
                if z in ter and z in d: x.append("~")
                else: d.add(z); x.append(l.strip())
            o.append(f"{k}| " + " / ".join(x))
    P, c = [], ""
    for l in o:
        if len(c + l) > PANNA and c: P.append(c); c = ""
        c += l + "\n"
    P.append(c); [f.unlink() for f in GHAR.glob("panna-*.txt")]
    for j, p in enumerate(P, 1): (GHAR / f"panna-{j}.txt").write_text(p, encoding="utf-8")
    print(f"{len(W)} रचनाएँ, {s} छंद, {len(P)} पन्ने (~ = दोहराई हुई टेर)")
    if dekho: print("तुक साफ़ नहीं, बँटवारा देख लो (बदलना हो: karkhana.py baanto):\n  " + "\n  ".join(dekho))
    print(P[0])


def panna(j): print((GHAR / f"panna-{j}.txt").read_text(encoding="utf-8"))


DO_ARTH = set("वीर बाग मोहर पायो तजी पीथल घड़ा जाळ जरा वाव चीत चित बाक कड़ खार रूक तरंग चोल मांझी कोह सक्र षाग राती भाग किर मीन बंब छात मोटी मोटो सास हास हेली चून छार बोदी पूगो सालै माथा धीर नको महीं दाय जनक सीसोद अतर धूर केहा कोडी सेहरो तोरण मरण पवन वित्त सेव कूड़ी बिण पिण सोइ सोई मेटण अशरण वैराट प्रात कदे सागै लारे लारै गाम छांह काम सोच विजय".split())  # प्रसंग से अर्थ बदलता है: ये हाथ से ही


def pakke_shabd():
    """अपने कोश के वे शब्द जो हर जगह एक ही अर्थ में आए (कम से कम 3 बार)"""
    G = collections.defaultdict(collections.Counter)
    for f in [*(R / "data/kosh/bhav").glob("*.txt"), *(R / "data/sangrah/bhav").glob("*/*.txt")]:
        for l in f.read_text(encoding="utf-8").splitlines():
            q = l.split("|")
            if l.startswith("#") and len(q) > 2:
                for j in q[2].split(";"):
                    a, _, b = j.partition("="); a, b = a.strip(), b.strip()
                    if b and " " not in a and "पक्का नहीं" not in b: G[nf(a)][b] += 1
    o = {}; DO = {nf(x) for x in DO_ARTH}
    for a, c in G.items():
        if a in DO: continue
        k = sum(c.values()); b, n = c.most_common(1)[0]
        if k >= 4 and len(a) > 2 and all(x == b or (set(re.findall(r"[^\s,]+", x)) & set(re.findall(r"[^\s,]+", b)) and len(b) > 1) for x in c) and n >= .5 * k and len(b) < 24: o[a] = b
    return o


def halka(Q, C):
    """कितने छंद सिर्फ़ उल्था हैं: न विचार, न प्रसंग, और अर्थ मूल से भी छोटा. Q: चाबी → [भावार्थ, शब्द, विचार, प्रसंग]"""
    return sum(not (q[2] or q[3]) and len(q[0]) < .85 * len(" ".join(dict.fromkeys(C[k][0]))) for k, q in Q.items() if k in C)


def likha(i):
    """पोस्ट का अभी लगा अर्थ → {चाबी: [भावार्थ, शब्द, विचार, प्रसंग]}"""
    O = {}
    for l in (R / f"data/kosh/bhav/{i}.txt").read_text(encoding="utf-8").splitlines():
        if re.match(r"#\d", l): q = (l.split("|") + [""] * 4)[:5]; O[q[0][1:].partition(":")[0]] = [x.strip() for x in q[1:]]
    return O


def chhand_of(i): return {k: (L, m) for k, L, m in K.dohe(i, K.chhand(i))}


def halke(n=15):
    O = []
    for f in (R / "data/kosh/bhav").glob("*.txt"):
        i = int(f.stem); Q = likha(i)
        if i in paath.ROW and Q: O.append((halka(Q, chhand_of(i)), len(Q), not any(q[3] for q in Q.values()), i, sum(not (q[2] or q[3]) for q in Q.values())))
    print(f"{len(O)} रचनाएँ, {sum(x[1] for x in O):,} छंद; मूल से भी छोटा अर्थ {sum(x[0] for x in O):,}; सूखे (न विचार, न प्रसंग) {sum(x[4] for x in O):,}; बिना भूमिका {sum(x[2] for x in O)} रचनाएँ. यह सिर्फ़ इशारा है, गहराई पढ़कर ही पता चलती है. सबसे पहले ये (सूखे/कुल):")
    for h, k, b, i, s in sorted((x for x in O if x[1] > 4), key=lambda x: (-(x[4] + x[0]) / x[1], -x[1]))[:int(n)]: print(f"  {i} {paath.ROW[i]['t'][:60]} | {s}/{k}" + (" | भूमिका नहीं" if b else ""))


def gahra(i):
    i = int(i); Q, C = likha(i), chhand_of(i); f = GHAR / f"gahra-{i}.txt"; f.write_text(f"=== {i}\n" + "\n".join("|".join([k, *q]) for k, q in Q.items()) + "\n", encoding="utf-8")
    for k, q in Q.items(): print(f"{k}| {' / '.join(C[k][0]) if k in C else '?'}\n   अभी: {q[0]}" + (f"\n   विचार: {q[2]}" if q[2] else "") + (f"\n   प्रसंग: {q[3]}" if q[3] else ""))
    print(f"\nसुधारो: {f}  फिर: python3 tools/kist.py lagao {f}")


def lagao(*F):
    D, bhul, thik, apne, ek = {}, [], [], 0, 0; i = None
    for f in F:
        for no, l in enumerate(Path(f).read_text(encoding="utf-8").splitlines(), 1):
            if l.startswith("==="): i = int(l.split()[1]); D.setdefault(i, {})
            elif l.strip() and not l.startswith("विषय:"):
                if "—" in l or l.count("|") > 4 or l.count("|") < 1: bhul.append(f"{Path(f).name}:{no} '—' या '|' की गिनती: {l[:50]}"); continue
                q = (l.split("|") + [""] * 4)[:5]; k = q[0].strip()
                if k in D[i]: bhul.append(f"{i} #{k}: दो बार लिखा")
                D[i][k] = [x.strip() for x in q[1:]]
    G, H = pakke_shabd(), samaan()
    for x in re.split(r"(?m)^=== ", "".join(f.read_text(encoding="utf-8") for f in sorted(GHAR.glob("panna-*.txt"))))[1:]:  # जिस रचना के सारे छंद पहले से जाने हुए हैं, वह लिखनी नहीं पड़ती और छूटती भी नहीं
        V = [l for l in x.splitlines()[1:] if re.match(r"[\d.]+\|", l)]
        if V and all("अर्थ अपने-आप:" in l for l in V): D.setdefault(int(x.split()[0]), {})
    for i, Q in D.items():
        A = K.chhand(i); C = {k: (L, m) for k, L, m in K.dohe(i, A)}; aas = {nf(t) for L, _ in C.values() for x in L for t in re.split(KK.ALAG + "|-", x) if t}; dekhe = set(); apna = set()
        for k, (L, m) in C.items():
            if k in Q or m: continue
            h = H.get(sada_v(L))
            if h: Q[k] = [h[2][1], h[2][2], "", h[2][4]]; ek += 1; apna.add(k)
            elif k.split(".")[0] in Q: bhul.append(f"{i} #{k}: इकट्ठा अर्थ, हर दोहे का अलग चाहिए")
            else: bhul.append(f"{i} #{k}: छंद छूटा: {L[0][:40]}")
        for k, q in Q.items():
            if k not in C: bhul.append(f"{i} #{k}: ऐसा छंद नहीं"); continue
            L = C[k][0]; P = " ".join(L); Hh = nf("".join(L)); TT = [t for t in re.split(KK.ALAG, P) if t]; W = []
            for w in filter(None, (x.strip() for x in q[1].split(";"))):
                a, _, b = w.partition("="); a, b = a.strip(), b.strip()
                if not b: bhul.append(f"{i} #{k}: अर्थ ख़ाली: {w}"); continue
                if not all(nf(x) in Hh for x in re.split(r"[\s,]+", a) if x):  # वर्तनी का छोटा फ़र्क़: छंद वाला रूप ले लो
                    n = len(a.split()); G2 = [" ".join(TT[j:j + n]) for j in range(len(TT) - n + 1)]; p = difflib.get_close_matches(a, G2, 1, .72)
                    if p: thik.append(f"{a}→{p[0]}"); a = p[0]
                    elif k in apna: continue  # एक जैसे छंद से आया अर्थ, इस रूप में वह शब्द नहीं
                    else: bhul.append(f"{i} #{k}: शब्द छंद में नहीं: {a}"); continue
                if nf(a) != nf(b) and nf(a) not in {nf(x.split('=')[0]) for x in W}: W.append(f"{a}={b}")
            dekhe |= {nf(w.split("=")[0]) for w in W}
            for t in TT:
                z = nf(t)
                if len(W) < 9 and z in G and z not in dekhe and nf(G[z]) != z: W.append(f"{t}={G[z]}"); dekhe.add(z); apne += 1
            q[1] = "; ".join(W); z = len(P) - sum(len(x) for x in set(L) if P.count(x) > 1)
            if len(q[0]) < .4 * z: bhul.append(f"{i} #{k}: अर्थ छोटा ({len(q[0])}/{z})")
            if any(len(nf(x)) > 34 and nf(x) in nf(P) for x in re.split("[।,]", q[0])): bhul.append(f"{i} #{k}: मूल पंक्ति ही दोहरा दी")
            bhul += [f"{i} #{k}: {x}" for x in KK.kami(k, ["", *q], L, aas) if "दो बार" not in x and not (("बीच से" in x) and x.split("=")[-1] in G.values())]
    for i, Q in D.items():  # v128: docs/arth-gahrai.md
        if Q and not any(q[3] for q in Q.values()): bhul.append(f"{i}: भूमिका नहीं: पहले छंद के प्रसंग में लिखो कि कौन किससे, किस बात पर कह रहा है")
        h = halka(Q, chhand_of(i))
        if len(Q) > 3 and h > .5 * len(Q): print(f"⚠ {i}: {len(Q)} में {h} छंद सिर्फ़ उल्था लगते हैं. docs/arth-gahrai.md के पाँच सवाल पूछकर दोबारा देखो (लंबा मत करो, गहरा करो).")
    if thik: print("वर्तनी छंद से मिलाई:", ", ".join(thik[:40]))
    if bhul: print(f"✗ {len(bhul)} भूलें, कुछ नहीं लगाया:\n  " + "\n  ".join(bhul[:int(__import__("os").environ.get("KITNI", 60))])); sys.exit(1)
    if "sirf" in __import__("os").environ.get("KIST",""): print(f"✓ सिर्फ़ जाँच: {len(D)} रचनाएँ, {sum(map(len, D.values()))} छंद ठीक"); return
    for i, v in vishay_padho(F).items(): vishay(i, v)
    f = GHAR / f"lagi-{time.strftime('%d%H%M%S')}.txt"; f.write_text("\n".join(f"=== {i}\n" + "\n".join("|".join([k, *q]) for k, q in Q.items()) for i, Q in D.items()) + "\n", encoding="utf-8")
    with taala():
        c, o = ch(sys.executable, "tools/kosh_kist.py", f)
        if c: print(o[-600:]); sys.exit(1)
        ginti = sum(map(len, D.values())); S = json.loads((GHAR / "naya.json").read_text()) if (GHAR / "naya.json").exists() else {}; S |= {str(i): len(Q) for i, Q in D.items()}; (GHAR / "naya.json").write_text(json.dumps(S))
        paath.load(R, kosh.LOC); K.suchi(); print(f"✓ लगा: {len(D)} रचनाएँ, {ginti} छंद. अपने कोश से {apne} शब्द, एक जैसे छंद {ek}.")
        print(ch(sys.executable, "tools/shuru.py", "rakho", f"{len(D)} रचनाएँ {ginti} छंद लगे", f)[1].splitlines()[-1])


def likho(**k): H = json.loads(HAL.read_text()) if HAL.exists() else {}; H |= k; HAL.write_text(json.dumps(H, ensure_ascii=False))


def pakka(baat, *chitra):
    if HAL.exists() and json.loads(HAL.read_text()).get("कदम") in ("build", "जाँच", "push") and Path(f"/proc/{json.loads(HAL.read_text()).get('pid', 0)}").exists(): sys.exit("रुका: पिछला build चल रहा है. kist.py haal ruko")
    with taala():
        S = json.loads((GHAR / "naya.json").read_text()) if (GHAR / "naya.json").exists() else {}; baki = re.search(r"\*\*([\d,]+) बाकी|\*\*([\d,]+)\s*(?:छंद )?बाकी", (R / "docs/arth-kosh-suchi.md").read_text(encoding="utf-8")); b = sum(x for _, x in kram()) + sum(sum(not m for _, _, m in K.dohe(int(i))) for i in paath.NIYAM.get("रुकी", {}))
        y = R / "docs/YOJANA.md"; t = y.read_text(encoding="utf-8"); y.write_text(re.sub(r"(ज्ञान-कोश \(charans\.org\) के अर्थ[^\n]*?\*\* )[\d,]+ छंद बाकी", lambda m: f"{m[1]}{b:,} छंद बाकी", t, count=1), encoding="utf-8")
        with open(R / "PLAN.md", "a", encoding="utf-8") as f: f.write(f"\n**किस्त ({time.strftime('%d-%m-%Y', time.gmtime(time.time() + 19800))}): {baat}.** {len(S)} रचनाएँ, {sum(S.values())} छंद: {', '.join(S)}. बाकी {b:,}.\n")
        ch(sys.executable, "tools/auzar.py"); git("add", "-A", "--", ".", ":!public"); c, o = git("commit", "-qm", baat); c1 = git("rev-parse", "HEAD")[1]; (GHAR / "naya.json").unlink(missing_ok=True)
        if not PRATI.exists(): print(git("worktree", "add", "--detach", PRATI, c1)[1][-200:])
    p = subprocess.Popen([sys.executable, __file__, "_banao", c1, baat, *chitra], cwd=R, stdin=subprocess.DEVNULL, stdout=open(LOG, "w"), stderr=subprocess.STDOUT, start_new_session=True)
    HAL.write_text(json.dumps({"कदम": "build", "pid": p.pid, "बात": baat, "रचनाएँ": len(S), "छंद": sum(S.values()), "बाकी": b, "शुरू": time.time()}, ensure_ascii=False)); print(f"build चालू (अलग प्रति में). रचनाएँ {len(S)}, छंद {sum(S.values())}, बाकी {b:,}. अगली किस्त लिखते रहो; देखना: kist.py haal")


def _banao(c1, baat, *chitra):
    git("checkout", "-qf", "--detach", c1, cwd=PRATI); git("clean", "-fdq", cwd=PRATI)
    c, o = ch(sys.executable, "tools/build.py", cwd=PRATI, t=2400)
    if c: likho(कदम="build रुका", पाठ=o[-900:]); return
    likho(कदम="जाँच", build=o.splitlines()[-1]); c, o = ch(sys.executable, "tools/check_site.py", cwd=PRATI, t=2400)
    if c or "✓ सब ठीक" not in o: likho(कदम="जाँच रुकी", पाठ=o[-1500:]); return
    c, o = ch(sys.executable, "tools/chitr_jaanch.py", cwd=PRATI, t=600)  # v178: हर पट्टी आख़िर तक खिसकाकर; ख़ाली तस्वीर हो तो push नहीं
    if c: likho(कदम="जाँच रुकी", पाठ=o[-1500:]); return
    c, o = ch(sys.executable, "tools/lipi_jaanch.py", cwd=PRATI, t=400)  # v179: गुजराती रचना दोनों लिपियों में पूरी चौड़ाई पर; सिकुड़ी हो तो push नहीं
    if c: likho(कदम="जाँच रुकी", पाठ=o[-1500:]); return
    if chitra: likho(चित्र=ch(sys.executable, "tools/phone_chitra.py", "kist", *chitra, cwd=PRATI, t=200)[1][-500:])
    likho(कदम="push"); git("add", "-A", cwd=PRATI); git("commit", "-qm", baat + " (बनी हुई साइट)", cwd=PRATI); c2 = git("rev-parse", "HEAD", cwd=PRATI)[1]
    c, o = git("push", "-q", "origin", f"{c2}:refs/heads/redesign", cwd=PRATI)
    for _ in range(3):  # v196: दूसरा खाता बीच में सिर्फ़ सूची या दस्तावेज़ डाल गया हो तो ख़ुद जोड़ो; साइट का कुछ बदला हो या टकराव हो तो रुको
        if not c: break
        git("fetch", "-q", "origin", "redesign", cwd=PRATI); b = git("merge-base", "HEAD", "FETCH_HEAD", cwd=PRATI)[1]; N = [x for x in git("diff", "--name-only", "-z", b, "FETCH_HEAD", cwd=PRATI)[1].split("\0") if x]
        if not N or not all(x.startswith(("docs/", "data/gherav/")) or x in ("data/hisab.json", "CLAUDE.md", "PLAN.md", "HANDOFF.md") for x in N): break
        if git("merge", "-q", "--no-edit", "-m", baat + " (दूसरे खाते की सूची के साथ)", "FETCH_HEAD", cwd=PRATI)[0]:
            T = [x for x in git("diff", "--name-only", "-z", "--diff-filter=U", cwd=PRATI)[1].split("\0") if x]
            if T != ["docs/HISAB.md"]: git("merge", "--abort", cwd=PRATI); break
            ch(sys.executable, "tools/hisab.py", cwd=PRATI); git("add", "docs/HISAB.md", cwd=PRATI); git("commit", "-qm", baat + " (दूसरे खाते की सूची के साथ)", cwd=PRATI)  # यह सूची हिसाब की बही से फिर बनती है
        c2 = git("rev-parse", "HEAD", cwd=PRATI)[1]; c, o = git("push", "-q", "origin", f"{c2}:refs/heads/redesign", cwd=PRATI)
    if c: likho(कदम="push रुका", पाठ=o[-600:]); return
    with taala():  # मुख्य प्रति को आगे लाओ; इस बीच लिखी चीज़ें न छुएँ
        F = [x for x in git("diff", "--name-only", "-z", c1, c2)[1].split("\0") if x]; badli = set(git("diff", "--name-only", "-z", "HEAD")[1].split("\0")); L = [x for x in F if x not in badli]
        git("reset", "-q", "--soft", c2)
        for k in range(0, len(L), 400): git("checkout", c2, "--", *[x for x in L[k:k + 400] if (PRATI / x).exists()]); [(R / x).unlink(missing_ok=True) for x in L[k:k + 400] if not (PRATI / x).exists()]
        git("reset", "-q"); nayi = (GHAR / "naya.json").exists() or bool(badli - {""}); ch(sys.executable, "tools/shuru.py", "ho-gaya", baat, *(["chalu"] if nayi else []))
    likho(कदम="हो गया", commit=c2[:10], redesign=git("ls-remote", "origin", "redesign", "main")[1], अंत=time.time())


def haal(ruko=""):
    for _ in range(56 if ruko else 1):
        H = json.loads(HAL.read_text()) if HAL.exists() else {}
        chalu = H.get("कदम") in ("build", "जाँच", "push")
        if chalu and not Path(f"/proc/{H['pid']}").exists(): H["कदम"] += " (बीच में रुक गया, pakka दोबारा)"; H["पाठ"] = LOG.read_text()[-900:]; chalu = False
        if not chalu: break
        if ruko: time.sleep(10)
    if H: H["मिनट"] = round((H.get("अंत", time.time()) - H["शुरू"]) / 60, 1); print("\n".join(f"{k}: {v}" for k, v in H.items() if k not in ("pid", "शुरू", "अंत")))


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    if sys.argv[1] in ("lao", "lagao", "pakka", "halke", "gahra", "gadya"): paath.load(R, kosh.LOC)
    {"lao": lao, "panna": panna, "lagao": lagao, "halke": halke, "gahra": gahra, "pakka": pakka, "_banao": _banao, "haal": haal, "gadya": lambda i, h=900: print(gadya(int(i), h))}[sys.argv[1]](*sys.argv[2:])
