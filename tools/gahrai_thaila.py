"""दूसरे खाते के लिए "सूखे अर्थ गहरे करो" का थैला (v167): पूरी रचना, अभी का अर्थ, नियम, जाँच.
  python3 tools/gahrai_thaila.py [एक किस्त के सूखे छंद=110] [पहले हिस्से के छंद=1300]  → /home/claude/kaam/duet-gahrai-auzar.zip
वापसी: हर फ़ाइल पर python3 tools/gahrai.py lagao gahra-NN.txt (वही ढाँचा, वही कड़ी जाँच), फिर kist.py pakka. साइट का कुछ नहीं बदलता."""
import contextlib, io, re, sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import gahrai as G
T = G.T
SANDESH = """जय माँ हिंगलाज, जय माँ करणी, जय माँ आवड़।
यह नया काम है, मेरी तरफ़ से शुरू करने की पूरी हाँ है। kaam-26 से आगे वाला पुराना काम मत उठाना, वह दूसरी जगह हो रहा है।

काम: राजस्थानी, डिंगल, गुजराती और हिंदी कविताओं के {KUL} छंदों के अर्थ पहले से लिखे हैं, पर सूखे हैं: न विचार, न प्रसंग। हर छंद पर एक फ़ैसला: गहरा करो, ग़लत हो तो सुधारो, या पहले से पूरा हो तो "ठीक" लिखो।

=== शुरू में एक बार
1. NIYAM.txt और NAMUNE.txt पूरा पढ़ो।
2. python3 kaam.py haal

=== हर पन्ने का क्रम (यही बार-बार)
1. python3 kaam.py agla : अगला पन्ना देता है, हर कठिन शब्द के हमारे कोश वाले अर्थ के साथ।
2. पढ़ो। कौन बोल रहा है, किससे, बात कहाँ मुड़ती है, यह समझो। शब्द पर शक हो तो python3 kaam.py shabd <शब्द> ; लंबी रचना का बीच का हिस्सा चाहिए तो python3 kaam.py poori <नंबर>
3. अपने फ़ैसले likha.txt में लिखो (Write से, ढाँचा NIYAM.txt में)।
4. python3 kaam.py rakho : जाँचकर जमा करता है। भूल दिखे तो likha.txt सुधारकर दोबारा। "ध्यान" वाली पंक्ति दिखे तो वह शब्द एक बार फिर देखो; बदलना हो तो badlo।
फिर अगला पन्ना।

=== रफ़्तार: धीरे और पक्का
- एक समय में एक ही पन्ना। सहायक मत लगाओ, दो काम साथ मत चलाओ, अर्थ स्क्रिप्ट से मत बनाओ।
- जल्दी नहीं है। गिनती नहीं, हर छंद का असर मायने रखता है।
- पहले पढ़े पन्ने और फ़ाइलें दोबारा मत खोलो; kaam.py सब याद रखता है। बातचीत लंबी होकर कट जाए तब भी बस haal और agla चलाओ, काम वहीं से चलेगा।
- मुझे हर पन्ने पर संदेश नहीं; हर 3 किस्त पर बस एक पंक्ति।

=== कहाँ रुकना है
- हिस्सा 1 (अभी): किस्त 01 से {J}, {JCH} छंद। पूरा होते ही: python3 kaam.py zip 1 {J} gahra-hissa-1.zip , वह ZIP मुझे दो और रुक जाओ।
- हिस्सा 2: किस्त {J1} से {FILE}, मेरे "आगे" लिखने पर ही। ZIP: python3 kaam.py zip {J1} {FILE} gahra-hissa-2.zip
- किस्त 04 और 08 पूरी होने पर भी अब तक की ZIP दे दो (python3 kaam.py zip 1 4 gahra-ab-tak.zip), ताकि कुछ खोए नहीं; फिर बिना पूछे आगे चलो।
- मैं "रुको" लिखूँ, या सीमा आ जाए, तो उसी समय अब तक की ZIP दे दो।

GitHub, वेबसाइट या मेरे किसी ऐप को मत छूना।

आख़िर की रिपोर्ट 5 पंक्ति में: कितने गहरे, कितने ठीक, कौन-से ग़लत अर्थ सुधारे (नंबर के साथ), कितनी जगह "(पक्का नहीं)"।
"""
NIYAM = """सूखे अर्थ गहरे करने के नियम

=== पन्ना कैसे पढ़ें
"5| मूल पंक्ति / मूल पंक्ति"। जिस छंद के नीचे "= …" है वही सूखा छंद है: "=" अभी का अर्थ, "श:" अभी के शब्दार्थ, "कोश:" इस छंद के शब्द हमारे दूसरे छंदों में किस अर्थ में आए (इशारा है, आदेश नहीं; जो यहाँ बैठे वही लो)। बाकी छंद संदर्भ के लिए हैं; "वि (पहले से)" और "प्र (पहले से)" दोहराना नहीं। "~" = दोहराई हुई पंक्ति। शीर्षक में "भूमिका नहीं" हो तो पहले सूखे छंद पर प्रसंग ज़रूरी।

=== likha.txt कैसे लिखें
=== 4312
2|नया भावार्थ|शब्द=अर्थ; -पुराना शब्द|विचार|प्रसंग
5|||विचार|
ठीक: 1 3 4 6.2
- हर सूखे छंद पर एक फ़ैसला: या उसकी पंक्ति, या "ठीक:" की सूची में नंबर।
- पंक्ति में पाँच खाने, यानी चार | । जो खाना ख़ाली छोड़ो, वहाँ पहले वाली बात रहेगी।
- शब्द वाले खाने में सिर्फ़ नए या सुधारे शब्द, ठीक वैसे जैसे छंद में छपे हैं। ग़लत शब्दार्थ हटाना हो तो "-" लगाकर वह शब्द, फिर सही अर्थ। "राम=राम" जैसा शब्दार्थ नहीं।
- खाने के भीतर | = ; और लंबी लकीर (—) नहीं।
- पुराने अर्थ में "(पक्का नहीं)" हो तो चुपचाप मत हटाओ।

=== फ़ैसला कैसे लें, इस क्रम से
1. अभी का अर्थ सही है? हर शब्द मूल से मिलाओ, "कोश:" देखो। ग़लत हो तो नया भावार्थ और सही शब्दार्थ।
2. अर्थ में कोई पंक्ति या बात छूटी है? छूटी हो तो नया भावार्थ।
3. छंद में ऐसी बात है जो पढ़ने वाला पहली बार में चूक जाए? हो तो विचार।
4. कोई कथा, रीत, नाम या इतिहास है जिसके बिना छंद अधूरा लगे? हो तो प्रसंग।
5. इनमें से कुछ नहीं, तो "ठीक"। लगभग आधे छंद ऐसे ही निकलेंगे; विचार गढ़ना मना है।

=== हो चुकी गलतियाँ, इनसे बचो
- शब्द देखकर अंदाज़ा: "सूंक" = रिश्वत है, "कुछ भी" नहीं। "पंगी" = कीर्ति, पगड़ी नहीं। "दूथियां" और "रेणव" = चारण। "करमाळ" = तलवार, माला नहीं। "मांझी" = मुखिया, खेवनहार नहीं।
- मुहावरे का सीधा अर्थ: "हथेली छाला" = बहुत जतन से सँभाला हुआ।
- नाम से धोखा: "प्रताप" हर जगह महाराणा प्रताप नहीं होता, क्रांतिकारी प्रताप सिंह बारहठ भी हैं।
- अर्थ में ऐसा गाँव, नाम या साल जोड़ देना जो पाठ में नहीं।

=== सच्चाई
- नाम, गाँव, साल, रिश्ता गढ़ना मना। जो पाठ में या पक्के इतिहास में नहीं, वह नहीं। कथा हो तो "कथा है कि"। शक हो तो "(पक्का नहीं)" और किस पर।
- माँ के परचे भक्त की श्रद्धा की तरह; किसी जाति, धर्म या दल पर अपनी राय नहीं। सती या जान देने के प्रसंग की बड़ाई नहीं।
- "भजन" शब्द अपनी ओर से नहीं; "चिरजा", "पद" या "स्मरण"। "पिछली रचना" मत लिखो। कहीं यह न लिखो कि अर्थ किसने या किससे लिखवाया।

=== गहरा अर्थ क्या है

"""


def bada_kosh():
    """हमारे सारे अर्थों से: शब्द=अर्थ / अर्थ / अर्थ (ज़्यादा आए पहले)"""
    import collections; H = collections.defaultdict(collections.Counter); R = {}
    for f in [*(T.R / "data/kosh/bhav").glob("*.txt"), *(T.R / "data/sangrah/bhav").glob("*/*.txt")]:
        for l in f.read_text(encoding="utf-8").splitlines():
            q = l.split("|")
            if l.startswith("#") and len(q) > 2:
                for w in q[2].split(";"):
                    a, _, b = w.partition("="); a, b = a.strip(), b.strip()
                    if a and b and " " not in a and "पक्का नहीं" not in b and T.nf(a) != T.nf(b) and len(b) < 45: H[T.nf(a)][b] += 1; R.setdefault(T.nf(a), a)
    return "\n".join(f"{R[k]}={' / '.join(x for x, _ in c.most_common(4))}" for k, c in sorted(H.items()))


def namune():
    """असली सुधार: पहले क्या था, अब क्या है (kaam/gh*.txt)"""
    import subprocess; o = []
    for f in sorted(Path("/home/claude/kaam").glob("gh?.txt")):
        for x in re.split(r"(?m)^=== ", f.read_text(encoding="utf-8"))[1:]:
            i = int(x.split()[0]); C = T.chhand_of(i); n = 0
            old = {l[1:].split("|")[0].split(":")[0]: l.split("|")[1] for l in subprocess.run(["git", "show", f"7837cbded92:data/kosh/bhav/{i}.txt"], capture_output=True, text=True, cwd=T.R).stdout.splitlines() if l.startswith("#") and "|" in l}
            for l in x.splitlines()[1:]:
                q = l.split("|")
                if len(q) == 5 and q[3] and n < 2 and q[0] in C and q[0] in old: n += 1; o.append(f"मूल: {' / '.join(C[q[0]][0])}\nपहले: {old[q[0]]}\nलिखा: {l}")
    return "असली नमूने: मूल, पहले का अर्थ, और क्या लिखा गया\n\n" + "\n\n".join(o[:22])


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
    Z = Path("/home/claude/kaam/duet-gahrai-auzar.zip")
    with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("SANDESH.txt", S); z.writestr("NIYAM.txt", NIYAM + md.replace("## ", "").replace("**", "").strip() + "\n"); z.writestr("kaam.py", (Path(__file__).parent / "gahrai_kaam.txt").read_text(encoding="utf-8")); z.writestr("NAMUNE.txt", namune())
        z.writestr("bada-kosh.txt", bada_kosh())
        for a, (c, n) in enumerate(F, 1): z.writestr(f"sookha-{a:02d}.txt", "\n\n".join(c) + "\n")
    print(v, "| घर पर:", ghar, "|", Z.stat().st_size // 1024, "KB", [n for _, n in F])


NAYE = T.GHAR / "naye-likhe.txt"
if __name__ == "__main__": main(*map(int, sys.argv[1:]))
