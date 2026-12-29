"""दूसरे खाते के लिए "सूखे अर्थ गहरे करो" का थैला (v167): पूरी रचना, अभी का अर्थ, नियम, जाँच.
  python3 tools/gahrai_thaila.py [एक किस्त के सूखे छंद=110] [पहले हिस्से के छंद=1300]  → /home/claude/kaam/duet-gahrai.zip
वापसी: हर फ़ाइल पर python3 tools/gahrai.py lagao gahra-NN.txt (वही ढाँचा, वही कड़ी जाँच), फिर kist.py pakka. साइट का कुछ नहीं बदलता."""
import contextlib, io, re, sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import gahrai as G
T = G.T
SANDESH = """जय माँ हिंगलाज, जय माँ करणी, जय माँ आवड़।
यह नया काम है, मेरी तरफ़ से शुरू करने की पूरी हाँ है। पुराना कोई काम मत उठाना; kaam-26 से आगे वाली किस्तें अब दूसरी जगह हो रही हैं।

पहले लिखे अर्थ सही हैं, पर कई छंदों में सूखे हैं: न कोई विचार, न प्रसंग। इन्हें दोबारा देखना है: जहाँ छंद में सचमुच कुछ और है, वहाँ अर्थ गहरा करो; जहाँ अर्थ पहले से पूरा है, वहाँ "ठीक" लिखो; जहाँ अर्थ ग़लत है, वहाँ सुधारो।
ZIP में {FILE} किस्तें हैं (sookha-01 से sookha-{FILE}), कुल {KUL} छंद।

1. पहले NIYAM.txt पूरा पढ़ो।
2. किस्त क्रम से, एक के बाद एक। पूरी रचना पढ़ो, फिर हर सूखे छंद पर फ़ैसला करो। हर छंद ख़ुद पढ़कर, स्क्रिप्ट से नहीं।
3. sookha-01 का नतीजा gahra-01.txt में, इसी तरह आगे। हर फ़ाइल के बाद: python3 jaanch.py sookha-01.txt gahra-01.txt । "ठीक" आए तभी अगली किस्त।
4. हिस्सा 1 (अभी): sookha-01 से sookha-{J} तक, {JCH} छंद। बीच में मुझसे पूछना नहीं, अपने-आप अगली किस्त लेते रहो।
5. हर 5 किस्त पर नतीजे यहाँ लगा दो, साथ में बस एक पंक्ति।
6. sookha-{J} पूरा होते ही रुक जाओ और नतीजे एक ZIP में दो: gahra-hissa-1.zip
7. हिस्सा 2 (sookha-{J1} से {FILE}) मेरे "आगे" लिखने पर ही। उसकी ZIP: gahra-hissa-2.zip
8. सीमा बीच में आ जाए तो जितना हुआ वह दे दो और लिखो कि कहाँ रुके।
9. सहायक या दूसरे काम साथ-साथ मत चलाओ। GitHub, वेबसाइट या मेरे किसी ऐप को मत छूना।

आख़िर की रिपोर्ट 5 पंक्ति में: कितने छंद गहरे किए, कितने ठीक निकले, कितने ग़लत अर्थ सुधारे (कौन-से), और कितनी जगह "(पक्का नहीं)"।
"""
NIYAM = """सूखे अर्थ गहरे करने के नियम

=== sookha फ़ाइल कैसे पढ़ें
"=== नंबर शीर्षक", फिर पूरी रचना। "5| मूल पंक्ति / मूल पंक्ति"। जिस छंद के नीचे "= …" लिखा है वही सूखा छंद है, "=" के आगे अभी का अर्थ है और "श:" के आगे अभी के शब्दार्थ। बाकी छंद सिर्फ़ पढ़ने को हैं; "वि:" और "प्र:" वहाँ पहले से लगे विचार और प्रसंग हैं, उन्हें दोहराना नहीं। "~" = दोहराई हुई पंक्ति।

=== gahra फ़ाइल कैसे लिखें
=== 4312
2|नया भावार्थ|शब्द=अर्थ; -पुराना शब्द|विचार|प्रसंग
5|||विचार|
ठीक: 1 3 4 6.2
- हर सूखे छंद पर एक फ़ैसला ज़रूरी: या उसकी पंक्ति, या "ठीक:" की सूची में उसका नंबर। दोनों नहीं।
- पंक्ति में पाँच खाने, यानी चार | । जो खाना ख़ाली छोड़ो, वहाँ पहले वाली बात रहेगी। सिर्फ़ विचार जोड़ना हो तो 5|||विचार|
- शब्द वाले खाने में सिर्फ़ नए या सुधारे शब्द। पहले का ग़लत शब्दार्थ हटाना हो तो आगे "-" लगाकर वह शब्द लिखो (-मरम), फिर सही अर्थ जोड़ो। शब्द ठीक वैसा जैसा उस छंद में छपा है।
- खाने के भीतर | = ; और लंबी लकीर (—) नहीं।
- पुराने अर्थ में "(पक्का नहीं)" हो तो वह हटाओ मत; पक्का पता हो तो भी नए अर्थ में लिखो कि क्या बदला और क्यों।
- पुराना अर्थ ग़लत लगे तो नया भावार्थ लिखो और रिपोर्ट में उसका नंबर दो। shabd-kosh.txt में हमारे जाँचे हुए शब्द हैं, पहले वहाँ देखो।

=== कितना बदलना है
लगभग आधे छंद सीधे होते हैं; उन पर "ठीक" लिखना ही सही फ़ैसला है। गिनती बढ़ाने के लिए विचार मत गढ़ो। पर हर छंद को "ठीक" कहकर निकल जाना भी काम नहीं है।
विचार एक से तीन वाक्य, 300 अक्षर के भीतर। एक ही विचार दो छंदों पर नहीं।

=== सच्चाई
- नाम, गाँव, साल, रिश्ता गढ़ना मना। जो अंक न पाठ में है न पुराने अर्थ में, वह मत लिखो। कथा हो तो "कथा है कि"।
- माँ के परचे भक्त की श्रद्धा की तरह; किसी जाति, धर्म या दल पर अपनी राय नहीं। सती या जान देने के प्रसंग की बड़ाई नहीं।
- "भजन" शब्द अपनी ओर से नहीं; "चिरजा", "पद" या "स्मरण"। "पिछली रचना" या "पिछली किस्त" मत लिखो, पढ़ने वाला क्रम नहीं जानता। कहीं यह न लिखो कि अर्थ किसने या किससे लिखवाया।

=== गहरा अर्थ क्या है

"""
JAANCH = '''"""python3 jaanch.py sookha-01.txt gahra-01.txt : छूटा फ़ैसला, ग़लत खाने, छंद में न मिलने वाला शब्द, बाहर का अंक, दोहराया विचार"""
import difflib, re, sys, unicodedata
def nf(s): return re.sub(r"[^\\w\\u0900-\\u097f\\u0a80-\\u0aff]", "", unicodedata.normalize("NFC", s)).replace("\\u093c", "")
ANK = str.maketrans("०१२३४५६७८९", "0123456789")
M, S, SAB, i, k = {}, {}, {}, None, None
for l in open(sys.argv[1], encoding="utf-8-sig"):
    l = l.rstrip("\\n"); m = re.match(r"(\\d+(?:\\.\\d+)?)\\| ?(.*)", l)
    if l.startswith("==="): i = re.search(r"\\d+", l)[0]; M[i], S[i], SAB[i] = {}, {}, l; continue
    if not i: continue
    SAB[i] += " " + l
    if m: k = m[1]; M[i][k] = m[2]
    elif l.startswith("  = "): S[i][k] = l[4:]
b, N, dekhe, i, th = [], {}, [], None, {}
for no, l in enumerate(open(sys.argv[2], encoding="utf-8-sig"), 1):
    l = l.strip()
    if not l or l.startswith("विषय:"): continue
    if l.startswith("==="): i = re.search(r"\\d+", l)[0]; N.setdefault(i, {}); th.setdefault(i, []); continue
    if l.startswith("ठीक:"): th[i] += l[4:].split(); continue
    q = l.split("|")
    if len(q) != 5: b.append(f"पंक्ति {no}: खाने {len(q)}, चाहिए 5: {l[:40]}"); continue
    if i not in M or q[0] not in M[i]: b.append(f"{i} {q[0]}: ऐसा छंद नहीं"); continue
    if q[0] in N[i]: b.append(f"{i} {q[0]}: दो बार")
    N[i][q[0]] = q; mool = M[i][q[0]]
    if "\\u2014" in l: b.append(f"{i} {q[0]}: लंबी लकीर")
    if not any(x.strip() for x in q[1:]): b.append(f"{i} {q[0]}: सब ख़ाली; ठीक है तो ठीक: में लिखो")
    if q[1] and "~" not in mool and len(q[1]) < .4 * len(mool): b.append(f"{i} {q[0]}: अर्थ छोटा")
    if len(q[3]) > 330: b.append(f"{i} {q[0]}: विचार लंबा ({len(q[3])})")
    if "पक्का नहीं" in S[i].get(q[0], "") and q[1] and "पक्का नहीं" not in l: b.append(f"{i} {q[0]}: पुराना (पक्का नहीं) मिट रहा है")
    for w in filter(None, (x.strip() for x in q[2].split(";"))):
        if w.startswith("-"): continue
        a, _, c = w.partition("=")
        if not c.strip() or "=" in c: b.append(f"{i} {q[0]}: शब्द का ढाँचा: {w}")
        elif "~" not in mool and not all(nf(x) in nf(mool) for x in a.split()): b.append(f"{i} {q[0]}: शब्द छंद में नहीं: {a}")
    x = set(re.findall(r"\\d{3,}", "".join(q[1:]).translate(ANK))) - set(re.findall(r"\\d{3,}", SAB[i].translate(ANK)))
    if x: b.append(f"{i} {q[0]}: यह अंक पाठ में नहीं: {x}")
    if re.search("सिखात[ाी] है|सीख (?:देत|मिलत)|अद्भुत चित्रण|सुंदर (?:चित्रण|उपमा|वर्णन)|गहरी (?:बात|सीख)|मार्मिक|अनूठ[ाी]|बख़ूबी|दर्शात[ाी] है", "".join(q[1:])): b.append(f"{i} {q[0]}: बना-बनाया वाक्य; क्यों सुंदर है वह लिखो")
    if re.search("पिछली (?:रचना|किस्त|कविता)", l): b.append(f"{i} {q[0]}: 'पिछली रचना' नहीं")
    if q[3]:
        y = next((d for t, d in dekhe if difflib.SequenceMatcher(None, t, nf(q[3])).ratio() > .8), None)
        if y: b.append(f"{i} {q[0]}: यही विचार {y} पर भी है")
        dekhe.append((nf(q[3]), f"{i} {q[0]}"))
for i, Q in S.items():
    ch = [k for k in Q if k not in N.get(i, {}) and k not in th.get(i, [])]
    if ch: b.append(f"{i}: इन पर फ़ैसला नहीं: {' '.join(ch)}")
    b += [f"{i} {k}: ठीक भी और बदला भी, या सूखा छंद नहीं" for k in th.get(i, []) if k in N.get(i, {}) or k not in Q]
g = sum(map(len, N.values()))
print("\\n".join(b) if b else f"ठीक: {sum(map(len, S.values()))} छंद; {g} बदले, {sum(map(len, th.values()))} पहले से ठीक")
'''


def rachna(i, Q, S):
    C = T.chhand_of(i); ter = set(); o = [f"=== {i} {re.sub('<[^>]+>', '', T.paath.ROW[i]['t'])[:90]} | {T.paath.ROW[i]['p'][:40]} | सूखे {len(S)}/{len(Q)}" + ("" if any(q[3] for q in Q.values()) else " | भूमिका नहीं: पहले छंद पर प्रसंग लिखो")]
    if g := T.gadya(i, 1500): o.append(re.sub(r" … \(और.*", " …", g))
    for k, q in Q.items():
        if k not in C: return None  # पुराना इकट्ठा अर्थ: वह घर पर ही
        L = []
        for l in C[k][0]: z = T.nf(l); L.append("~" if z in ter and len(z) > 12 and k not in S else l.strip()); ter.add(z)
        o.append(f"{k}| " + " / ".join(L).replace("\n", " ") + (f"\n  = {q[0]}\n  श: {q[1]}" if k in S else "") + (f"\n  वि: {q[2]}" if q[2] else "") + (f"\n  प्र: {q[3]}" if q[3] else ""))
    return "\n".join(o)


def main(ek=110, pehla=1300):
    T.paath.load(T.R, T.kosh.LOC); F, c, s, ghar = [], [], 0, []
    X = G.baki(G.bahi()); naye = set(map(int, NAYE.read_text().split())) if NAYE.exists() else set()
    for h, i, Q, S in sorted(X, key=lambda x: (x[1] in naye, -x[0], x[1])):  # जो इसी खाते ने अभी लिखे, वे बाद में
        t = rachna(i, Q, S)
        if not t: ghar.append(i); continue
        if c and (s + len(S) > ek * 1.2 or sum(map(len, c)) + len(t) > 70000): F.append((c, s)); c, s = [], 0
        c.append(t); s += len(S)
        if s >= ek: F.append((c, s)); c, s = [], 0
    if c: F.append((c, s))
    j = next((a for a in range(1, len(F) + 1) if sum(n for _, n in F[:a]) >= pehla), len(F)); kul = sum(n for _, n in F)
    v = {"FILE": len(F), "KUL": f"{kul:,}", "J": f"{j:02d}", "J1": f"{j + 1:02d}", "JCH": f"{sum(n for _, n in F[:j]):,}"}
    S = re.sub(r"\{(\w+)\}", lambda m: str(v[m[1]]), SANDESH); md = (T.R / "docs/arth-gahrai.md").read_text(encoding="utf-8"); md = md[md.index("## लिखने से पहले"):md.index("## एक किस्त की आख़िरी नज़र")]
    Z = Path("/home/claude/kaam/duet-gahrai.zip")
    with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("SANDESH.txt", S); z.writestr("NIYAM.txt", NIYAM + md.replace("## ", "").replace("**", "").strip() + "\n"); z.writestr("jaanch.py", JAANCH)
        z.writestr("shabd-kosh.txt", "\n".join(f"{a}={b}" for a, b in sorted(T.pakke_shabd().items())))
        for a, (c, n) in enumerate(F, 1): z.writestr(f"sookha-{a:02d}.txt", "\n\n".join(c) + "\n")
    print(v, "| घर पर:", ghar, "|", Z.stat().st_size // 1024, "KB", [n for _, n in F])


NAYE = T.GHAR / "naye-likhe.txt"
if __name__ == "__main__": main(*map(int, sys.argv[1:]))
