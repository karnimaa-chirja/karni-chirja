#!/usr/bin/env python3
"""ग्रंथ जोड़ो (v151): दूसरे खाते से लिखवाए मूल रचनाओं के अर्थ (ZIP की .txt) जाँचकर data/sangrah/bhav/ में मिलाना. मूल पाठ कभी नहीं छूता.
  python3 tools/granth_jodo.py parakh <फ़ोल्डर> …          → हर अर्थ मूल छंद से मिलाना: छूटे, दोहराए, खिसके हुए, शब्द छंद में नहीं, बाहर के अंक, छोटे अर्थ, मनाही के शब्द
  python3 tools/granth_jodo.py naam <फ़ोल्डर> …            → अर्थ में आए वे शब्द जो न उस रचना में हैं न हमारे पुराने अर्थों में (बाहर से जुड़ा नाम, गाँव यहीं पकड़ा जाता है)
  python3 tools/granth_jodo.py kosh <फ़ोल्डर> …            → "(पक्का नहीं)" वाले शब्द, जिनका पक्का अर्थ हमारे अपने कोश में है: छंद देखकर सुधारो (व्रहास=घोड़ा, समोभ्रम=पुत्र यहीं पकड़े गए)
  python3 tools/granth_jodo.py dekho <कवि/रचना> <से> <तक> <फ़ोल्डर> …  → मूल और अर्थ आमने-सामने (अंक = उस रचना में आए अर्थों का क्रम)
  python3 tools/granth_jodo.py lagao <फ़ोल्डर> …           → सब ठीक हो तभी लगाना; पहले की पंक्तियाँ ज्यों की त्यों
फ़ाइल: "=== कवि/रचना" (या नाम नीचे NAAM में), "@भाग", "#छंद|भावार्थ|शब्द=अर्थ; …|विचार|प्रसंग".
सुधार: <फ़ोल्डर> की फ़ाइल में ही करो, या बाद वाले फ़ोल्डर में वही "@भाग/#छंद" दोबारा लिखो (बाद वाला मान्य)."""
import collections, difflib, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import saral, karkhana as KK
R = saral.ROOT; S = saral.S; nf = KK.nf; ank = saral.ank
NAAM = {"lavarasa-arth": "gopaldan-kaviya/lavarasa", "arth-jaitsi": "suja-vithu/jaitsi-chhand", "arth-ratansingh": "jaga-khidiya/ratansingh-vachanika", "arth-achaldas": "shivdas-gadan/achaldas-vachanika", "arth-gajgun": "kesodas-gadan/gaj-gun-rupak", "arth-jasvant": "umardan-lalas/jasvant-jas-jalad", "arth-mrigaya": "hinglajdan-kaviya/mrigaya-mrigendra"}
MANA = r"\bAI\b|एआई|Claude|मज़ा|मजा |भजन|[A-Za-z]{4,}|\d{10}|—"
RD = lambda f: f.read_text(encoding="utf-8")


def mool(k): return json.loads(RD(S / f"rachna/{k}.json"))["खंड"]


def chhand(k):
    """→ {(भाग, छंद का क्रम): (पंक्तियाँ, छपा अंक, खंड में जगह)}"""
    return {(z, n): (x["p"][j]["l"], ank(x["p"][j].get("n")), j) for z, x in enumerate(mool(k), 1) for n, j in enumerate([j for j, y in enumerate(x["p"]) if "l" in y], 1)}


def padho(*D):
    """→ {रचना: {(भाग, छंद): [भावार्थ, शब्द, विचार, प्रसंग]}}, भूलें"""
    O, bhul = {}, []
    for d in D:
        yahi = set()
        for f in sorted(Path(d).glob("*.txt")) if Path(d).is_dir() else [Path(d)]:
            if f.name == "SANDESH.txt": continue
            k = next((v for a, v in NAAM.items() if f.name.startswith(a)), None); z = 1; C = chhand(k) if k else {}
            for no, l in enumerate(RD(f).splitlines(), 1):
                l = l.strip()
                if not l or l == "!विचार" or re.match(r"#(?!\d)", l): continue
                if l.startswith("==="): k = l[3:].strip(); C = chhand(k); z = 1; continue
                if l[0] == "@": z = int(l[1:]); continue
                q = [x.strip() for x in l.split("|")]
                if len(q) > 5 or len(q) < 2: bhul.append(f"{f.name}:{no} '|' की गिनती {len(q) - 1}: {l[:50]}"); continue
                if q[0][:1] == "#": n = int(q[0][1:])
                else:
                    J = [b for (a, b), v in C.items() if a == z and v[1] == ank(q[0])]
                    if len(J) != 1: bhul.append(f"{f.name}:{no} अंक {q[0]} के {len(J)} छंद"); continue
                    n = J[0]
                if (z, n) not in C: bhul.append(f"{k} @{z}#{n}: ऐसा छंद नहीं"); continue
                if (k, z, n) in yahi: bhul.append(f"{k} @{z}#{n}: दो बार")
                yahi.add((k, z, n)); O.setdefault(k, {})[z, n] = (q[1:] + [""] * 4)[:4]
    return O, bhul


def lage(k):
    """जिन छंदों पर अर्थ पहले से है"""
    a, b = k.split("/"); C = {(z, v[2]): (z, n) for (z, n), v in chhand(k).items()}
    H = {C[x[0] + 1, x[1]] for x in saral.padho(a, b) if x[2]["sr"] == "a"}; f = S / f"arth/{k}.json"; d = json.loads(RD(S / f"rachna/{k}.json"))
    if f.exists() and (not d.get("पुस्तक") or d.get("छपा_भावार्थ")): H |= {C[q[0] + 1, q[1]] for q in json.loads(RD(f))["p"] if set(q[2]) & {"x", "l"} and (q[0] + 1, q[1]) in C}
    return H


def shabd(q, L, thik):
    """कठिन शब्द छंद से मिलाना; वर्तनी का छोटा फ़र्क़ छंद वाले रूप से → (नई सूची, [जो छंद में नहीं])"""
    P = " ".join(L); H = nf("".join(L)); TT = [t for t in re.split(KK.ALAG, P) if t]; W, X, d = [], [], set()
    for w in filter(None, (x.strip() for x in re.split(r";|\n", q))):
        a, s, b = w.partition("="); a, b = a.strip(), b.strip()
        if not s: X.append(f"'=' नहीं: {w}"); continue
        if not b or b == "(पक्का नहीं)": b = "अर्थ पक्का नहीं मिला"
        if not all(nf(x) in H for x in re.split(r"[\s,/\-]+", re.sub(r"\(.*?\)", "", a)) if x):
            n = len(a.split()); p = difflib.get_close_matches(a, [" ".join(TT[j:j + n]) for j in range(len(TT) - n + 1)], 1, .7)
            if not p: X.append(a); continue
            thik.append(f"{a}→{p[0]}"); a = p[0]
        if nf(a) in d or nf(a) == nf(b): continue
        d.add(nf(a)); W.append(f"{a}={b}")
    return "; ".join(W), X


def parakh(*D):
    O, bhul = padho(*D); thik, dhyan = [], []; kul = pn = 0
    for k, Q in O.items():
        C, H = chhand(k), lage(k); sab = nf(" ".join(" ".join(v[0]) for v in C.values()))
        if x := set(C) - H - set(Q): bhul.append(f"{k}: {len(x)} छंद छूटे: {sorted(x)[:12]}")
        if x := set(Q) & H: dhyan.append(f"{k}: {len(x)} पर अर्थ पहले से है (पुराना रहेगा): {sorted(x)[:8]}"); [Q.pop(y) for y in x]
        if not H and not any(q[3] for q in Q.values()): dhyan.append(f"{k}: भूमिका नहीं")
        dek = {}
        for (z, n), q in sorted(Q.items()):
            L = C[z, n][0]; P = " ".join(L); T = f"{k} @{z}#{n}"; kul += 1; pn += sum(x.count("पक्का नहीं") for x in q)
            q[1], X = shabd(q[1], L, thik); m = len(q[1].split(";")) if q[1] else 0
            if X: dhyan.append(f"{T}: शब्द छंद में नहीं ({len(X)}/{m + len(X)}): {', '.join(X)}")
            if len(X) > 1 and len(X) >= m: dhyan.append(f"{T}: ★ शायद दूसरे छंद का अर्थ")
            if not q[0]: bhul.append(f"{T}: भावार्थ ख़ाली")
            if q[0] in dek: dhyan.append(f"{T}: वही अर्थ @{dek[q[0]]} पर भी" + ("" if nf(P) == nf(" ".join(C[dek[q[0]]][0])) else " (छंद अलग हैं)"))
            dek[q[0]] = z, n; u = len(" ".join(dict.fromkeys(L)))
            if len(q[0]) < .5 * u: dhyan.append(f"{T}: छोटा अर्थ {len(q[0])}/{u}")
            if x := set(re.findall(MANA, " ".join(q))): dhyan.append(f"{T}: मनाही: {x}")
            if x := {y for y in re.findall(r"\d{2,}", " ".join(q).translate(saral._D)) if y not in P.translate(saral._D)}: dhyan.append(f"{T}: अंक छंद में नहीं: {x}")
            if any(len(nf(x)) > 34 and nf(x) in nf(P) for x in re.split("[।,]", q[0])): dhyan.append(f"{T}: मूल पंक्ति ही दोहराई")
            if re.search(r"सिखाता है कि|सीख देता है कि|सुंदर उपमा|अद्भुत चित्रण", " ".join(q)): dhyan.append(f"{T}: ख़ाली बड़ाई/उपदेश")
        nv = sum(not (q[2] or q[3]) for q in Q.values()); print(f"{k}: {len(Q)} नए, {len(H)} पहले से, कुल {len(C)}; विचार {sum(bool(q[2]) for q in Q.values())}, प्रसंग {sum(bool(q[3]) for q in Q.values())}, सूखे {nv}")
    print(f"\nकुल {len(O)} रचनाएँ, {kul} छंद, (पक्का नहीं) {pn}; वर्तनी छंद से मिलाई {len(thik)}")
    return O, bhul, dhyan, thik


def naam(*D):
    O, _ = padho(*D); V = collections.Counter()
    for f in [*(R / "data/kosh/bhav").glob("*.txt"), *(S / "bhav").glob("*/*.txt")]: V.update(set(re.findall(r"[ऀ-ॿ़]+", RD(f))))
    for k, Q in O.items():
        sab = nf(" ".join(" ".join(v[0]) for v in chhand(k).values())); G = collections.defaultdict(list)
        for (z, n), q in sorted(Q.items()):
            for t in set(re.findall(r"[ऀ-ॣॱ-ॿ]+", " ".join([q[0], q[2], q[3]]))):
                if len(t) > 2 and V[t] < 2 and nf(t) not in sab and nf(t)[:max(4, len(nf(t)) - 2)] not in sab: G[t].append(f"{z}#{n}")
        print(f"\n=== {k}: {len(G)}\n" + " · ".join(f"{t}({','.join(v[:3])})" for t, v in sorted(G.items())))


def kosh(*D):
    """हर कच्चा शब्द और हमारे कोश (ज्ञान-कोश + मूल रचनाएँ) में उसके पक्के अर्थ"""
    K = collections.defaultdict(collections.Counter)
    for f in [*(R / "data/kosh/bhav").glob("*.txt"), *(S / "bhav").glob("*/*.txt")]:
        for l in RD(f).splitlines():
            for w in (l.split("|") + ["", "", ""])[2].split(";"):
                a, _, b = w.partition("=")
                if b.strip() and "पक्का नहीं" not in b: K[nf(a.strip())][b.strip()] += 1
    for k, Q in padho(*D)[0].items():
        for (z, n), q in sorted(Q.items()):
            for w in q[1].split(";"):
                a, _, b = w.partition("=")
                if "पक्का नहीं" in b and (o := K.get(nf(a.strip()))): print(f"{k} @{z}#{n} {a.strip()} = {b.strip()} ⇒ " + " / ".join(f"{x}×{c}" for x, c in o.most_common(3)))


def dekho(k, a, b, *D):
    Q = padho(*D)[0][k]; C = chhand(k)
    for (z, n) in sorted(Q)[int(a) - 1:int(b)]:
        q = Q[z, n]; print(f"@{z}#{n} {' / '.join(C[z, n][0])}\n  → {q[0]}\n  श: {q[1]}" + (f"\n  वि: {q[2]}" if q[2] else "") + (f"\n  प्र: {q[3]}" if q[3] else ""))


def lagao(*D):
    O, bhul, dhyan, _ = parakh(*D)
    if bhul: print("✗ कुछ नहीं लगाया:\n  " + "\n  ".join(bhul[:60])); sys.exit(1)
    for k, Q in O.items():
        f = S / f"bhav/{k}.txt"; f.parent.mkdir(parents=True, exist_ok=True); p = RD(f).rstrip("\n") if f.exists() else ""
        o = [p, ""] if p else [f"# {json.loads(RD(S / f'rachna/{k}.json'))['शीर्षक']}"]
        if "!विचार" not in p.splitlines(): o.append("!विचार")  # पुराने विचार इस पंक्ति से ऊपर रहकर छिपे ही रहते हैं
        if re.search(r"(?m)^%.", p): o.append("%")
        zz = None
        for (z, n), q in sorted(Q.items()):
            if z != zz: o.append(f"@{z}"); zz = z
            o.append(f"#{n}|" + "|".join(q).rstrip("|"))
        f.write_text("\n".join(o) + "\n", encoding="utf-8"); saral.padho(*k.split("/"))
    print(f"✓ लगा: {len(O)} रचनाएँ, {sum(map(len, O.values()))} छंद")


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    if sys.argv[1] == "parakh":
        O, b, d, t = parakh(*sys.argv[2:]); print("\nवर्तनी:", ", ".join(t[:60])); print(f"\n✗ भूलें {len(b)}\n  " + "\n  ".join(b)); print(f"\n⚠ देखने लायक {len(d)}\n  " + "\n  ".join(d))
    else: {"naam": naam, "kosh": kosh, "dekho": dekho, "lagao": lagao}[sys.argv[1]](*sys.argv[2:])
