"""v143: हर रचना की झलक: एक ठोस बात और उसी की एक असरदार पंक्ति (data/sangrah/jhalak.txt), ताकि खोलने से पहले ही मन बने.
पंक्ति मूल पाठ से उठती है (हाथ से नहीं लिखी जाती), इसलिए अक्षर नहीं बदल सकता. चलाना: python3 tools/jhalak.py → जो रचना छूटी, लंबी बात, खाली विशेषण."""
import json, re
from html import escape as e
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; J, PAT = {}, {}
KHALI = re.compile("अद्भुत|अनुपम|अद्वितीय|बेमिसाल|अतुलनीय|शानदार")
def _saf(l): return re.sub(r"\s*([।॥|]+\s*\(?[\d०-९]+\)?\s*[।॥|]*|॥\s*[\d०-९]*\s*॥?|।।\s*\(?[\d०-९]*\)?।*|\|\|\s*[\d०-९]*)\s*$", "", re.sub(r"^॥?[^॥]{0,16}॥\s*(?=\S)", "", l.strip()) or l).strip()
def load():
    if J: return J
    for no, l in enumerate((ROOT / "data/sangrah/jhalak.txt").read_text(encoding="utf-8").splitlines(), 1):
        if not l.strip() or l[0] == "#": continue
        k, b, p = l.split("|"); P = []
        if p.strip() != "-":
            z, j, d = (list(map(int, p.split("."))) + [0])[:3]; r_ = json.loads((ROOT / f"data/sangrah/rachna/{k}.json").read_text(encoding="utf-8")); x = r_["खंड"][z]["p"][j]["l"]
            P = [_saf(y) for y in x[d:d + 2]]; P = [__import__("gujarati").nagari(y) for y in P] if r_.get("लिपि") else P; assert all(P) and max(map(len, P)) < 130, f"jhalak.txt पंक्ति {no}: {P}"
        J[k] = (b.strip(), P)
    return J
KO = {}
def ab(k):
    if k.startswith("k/"):  # v144: ज्ञान-कोश की पोस्ट (tools/kosh_jhalak.py)
        f = ROOT / "data/kosh/jhalak.json"
        if not KO and f.exists(): KO.update({f"k/{i}": (b, [_saf(y) for y in P]) for i, (b, P) in json.loads(f.read_text(encoding="utf-8")).items()})
        return KO.get(k, ("", []))
    return load().get(k, ("", []))
def dabba(k):
    """मुखपृष्ठ पर: बात, फिर रचना की अपनी पंक्ति"""
    b, P = ab(k); return (f'<p class="jhb1">{e(b)}</p>' + (f'<blockquote class="jhp">{"<br>".join(map(e, P))}</blockquote>' if P else "")) if b else ""
def patte(L, naam, x=""):
    """खिसकने वाली पट्टी: L = [(चाबी, शीर्षक, पता, कवि)]"""
    L = [(k, t, u, n) for k, t, u, n in L if ab(k)[0]]
    return (f'<h2 class="sec">{naam}</h2>{x}<div class="hs jks">' + "".join(f'<a class="jkc" href="{u}">' + (f'<q>{"<br>".join(map(e, ab(k)[1]))}</q>' if ab(k)[1] else "") + f'<span>{e(ab(k)[0])}</span><b>{e(t)}</b>' + (f'<small>{e(n)}</small>' if n else "") + '</a>' for k, t, u, n in L) + '</div>') if L else ""
MJ = {}
_n = lambda x: re.sub(r"[\s।॥|,;0-9०-९.]+", " ", x).strip()
def _paath(u):
    """उस पते का मूल पाठ (पंक्ति मिलाने के लिए)"""
    P = u.strip("/").split("/")
    if P[0] == "c": D = json.loads((ROOT / "data/chirja.json").read_text(encoding="utf-8")); D = D if isinstance(D, list) else D.get("चिरजाएँ") or list(D.values()); return json.dumps(D[int(P[1]) - 1], ensure_ascii=False).replace('"', " ")
    if P[0] == "kosh": return " ".join(l for b in json.loads((ROOT / f"data/kosh/paath/{P[2]}.json").read_text(encoding="utf-8"))["p"] for l in b.get("l", []))
    f = ROOT / f"data/sangrah/rachna/{P[1]}/{P[2]}.json"
    if f.exists(): return " ".join(l for s in json.loads(f.read_text(encoding="utf-8"))["खंड"] for x in s["p"] for l in x.get("l", []))
    return " ".join(g.read_text(encoding="utf-8").replace('"', " ") for g in (ROOT / f"data/sahitya/{P[1]}/{P[2]}").glob("*.json"))
def maa(sl, nm):
    """माँ के पेज पर: "महिमा, अपने ही साहित्य से" — शीर्षक, मूल पंक्ति और उसी रचना का रास्ता"""
    if not MJ:
        k = ""
        for l in (ROOT / "data/sangrah/maa-jhalak.txt").read_text(encoding="utf-8").splitlines():
            if not l.strip() or l[0] == "#": continue
            if l[0] == "[": k = l.strip("[] "); MJ[k] = []; continue
            t, p, u, n = l.split("|"); assert _n(p) in _n(re.sub(r"<[^>]+>|\\n", " ", _paath(u))), f"maa-jhalak.txt: {u} के पाठ में यह पंक्ति नहीं: {p}"; MJ[k].append((t, p, u, n))
    L = MJ.get(sl)
    return (f'<h2 class="sec">महिमा, कवियों की वाणी में</h2><div class="hs jks mjs{" ek" if len(L) == 1 else ""}">' + "".join(f'<a class="jkc mjc" href="{u}"><b>{e(t)}</b><q>{e(p)}</q><small>{e(n)} ›</small></a>' for t, p, u, n in L) + '</div>') if L else ""
if __name__ == "__main__":
    load(); S = {f"{f.parent.name}/{f.stem}" for f in (ROOT / "data/sangrah/rachna").glob("*/*.json")}
    print("झलक:", len(J), "; छूटी:", sorted(S - set(J)), "; फ़ालतू:", sorted(set(J) - S)); [print("लंबी/खाली:", k, len(b)) for k, (b, _) in J.items() if len(b) > 175 or KHALI.search(b)]
