"""'शायद' वाले मिलान Gemini से जाँचना: वीडियो का शीर्षक 65 चिरजाओं में से किसकी टेर है?
GitHub Action "YouTube सूची" में gali=shayad देने पर चलता है (Secret GEMINI_API_KEY).
लिखता: data/gherav/gemini/shayad.json  {video_id: {"n": चिरजा नंबर या 0, "pakka": true/false, "karan": "..."}}
फिर Claude: tools/gemini_shayad.py lagao  → bhajan.json में लगाना (पक्का मिला → "शायद" हटे; ग़लत नंबर → सही नंबर)."""
import json, os, re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/gherav/gemini/shayad.json"

PROMPT = ("नीचे 65 चिरजाओं की टेर (पहली पंक्तियाँ) हैं, फिर YouTube वीडियो के शीर्षक। हर वीडियो के लिए बताओ उसका शीर्षक किस चिरजा की टेर है। "
          "सिर्फ़ तब pakka=true जब शीर्षक में उसी चिरजा की टेर के शब्द साफ़ हों (वर्तनी/भाषा का फ़र्क़ चलेगा: ण/न, री/की, Roman)। मिलती-जुलती दूसरी चिरजा से भ्रम हो या शीर्षक में टेर ही न हो तो n=0, pakka=false। "
          'सिर्फ़ JSON array: [{"id":"...","n":12,"pakka":true,"karan":"छोटा कारण"}]\n\nचिरजाएँ:\n')

def teks():
    D = json.load(open(ROOT / "public/data.json", encoding="utf-8")) if (ROOT / "public/data.json").exists() else []
    out = []
    for c in D:
        s = c["s"] if isinstance(c["s"], list) else []
        first = " / ".join(s[0]["l"][:2]) if s and s[0].get("l") else c["t"]
        out.append(f'{c["n"]}: {first}')
    return "\n".join(out)

def rows():
    B = json.load(open(ROOT / "data/bhajan.json", encoding="utf-8"))
    for x in B["भजन"]:
        if x.get("शायद") and x.get("चिरजा"):
            yield re.search(r"([\w-]{11})$", x["यूट्यूब"]).group(1), x

if __name__ == "__main__" and sys.argv[1:] == ["lagao"]:
    R = json.load(open(OUT, encoding="utf-8")); B = json.load(open(ROOT / "data/bhajan.json", encoding="utf-8"))
    ok = mv = dup = 0
    sure = {(x["यूट्यूब"][-11:], x["चिरजा"]) for x in B["भजन"] if x.get("चिरजा") and not x.get("शायद")}
    out = []
    for x in B["भजन"]:
        r = R.get(x["यूट्यूब"][-11:]) if x.get("शायद") and x.get("चिरजा") else None
        if not r or not r.get("pakka") or not r.get("n") or not 1 <= int(r["n"]) <= 65: out.append(x); continue
        n = int(r["n"])
        # चिरजा 24 "करनादे किनीयाणी…" है; "करणी इंद्र थारो नाम प्यारो" अलग रूप — शायद ही रहे
        if n == 24 and re.search(r"इंद्र|इन्द्र|indra", x.get("शीर्षक", ""), re.I): out.append(x); continue
        # v44: मिलते-जुलते दूसरे गीत अलग रहें — टेर का ख़ास शब्द शीर्षक में हो तभी पक्का
        tt = x.get("शीर्षक", "")
        if n == 5 and re.search(r"थान[ेै]? विन|than?e vin", tt, re.I) and not re.search(r"कठ[ोेै]|सुरराय", tt): n = 15
        KH = {24: r"(कर[नण]ा? ?दे|किन|किण|karnade).*(नाम|naam)", 8: r"(डूं?ु?ं?गरिय|भाख?क?रि?ी?यो|भादरियो|bhakh?a?r|dungr)(?!.*वांकल)", 39: r"क[िृ]?र?पा|kripa|kirpa",
              64: r"चवदस|चौदस|चौदश|चवदश|chav?w?da|chau?da", 5: r"बार|bar ", 1: r"जोधाण|jodhan", 16: r"(दर[सश]|दर्[सश]|dar[as]*h).*(ओ|ol|av)", 43: r"आवड़|आवड|aawad"}
        if n in KH and not re.search(KH[n], tt, re.I): out.append(x); continue
        k = (x["यूट्यूब"][-11:], n)
        if k in sure: dup += 1; continue  # यही वीडियो सही चिरजा पर पहले से पक्का है
        if n != x["चिरजा"]: x["चिरजा"] = n; mv += 1
        x.pop("शायद", None); sure.add(k); ok += 1; out.append(x)
    B["भजन"] = out
    json.dump(B, open(ROOT / "data/bhajan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"पक्के हुए {ok} (इनमें नंबर बदला {mv}), दोहराव हटे {dup}"); sys.exit()

if __name__ == "__main__":
    import gemini_bharo as GB
    if not GB.KEY: sys.exit("GEMINI_API_KEY नहीं मिली")
    R = json.load(open(OUT, encoding="utf-8")) if OUT.exists() else {}
    todo = [(v, x) for v, x in rows() if v not in R]
    T = teks(); print("शायद:", len(todo), flush=True)
    P = PROMPT + T + "\n\nवीडियो:\n"
    for i in range(0, len(todo), 50):
        part = todo[i:i + 50]
        items = "\n".join(json.dumps({"id": v, "t": x.get("शीर्षक", ""), "abhi": x["चिरजा"]}, ensure_ascii=False) for v, x in part)
        ans, m = GB.call(P + items)
        for a in ans if isinstance(ans, list) else []:
            if isinstance(a, dict) and a.get("id"): R[a["id"]] = a
        OUT.parent.mkdir(parents=True, exist_ok=True)
        json.dump(R, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print(f"  {i + len(part)}/{len(todo)} ({m})", flush=True); time.sleep(4)
