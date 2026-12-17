"""docx (pandoc plain text) -> data/chirja.json. Text is kept exactly as in the source."""
import json, re, sys, unicodedata

src = open(sys.argv[1], encoding="utf-8").read()
src = unicodedata.normalize("NFC", src)
lines = [l.strip() for l in src.splitlines()]

head = re.compile(r"^च[िर]?रजा\s*[–\-]?\s*(\d+)\s*$")
blocks, cur = [], None
for l in lines:
    m = head.match(l)
    if m:
        cur = {"n": int(m.group(1)), "raw": []}
        blocks.append(cur)
    elif cur is not None and l:
        cur["raw"].append(l)

END = re.compile(r"।।\s*(टेर|टरे|टर|\(?\d+\)?)\s*।।?\s*$|\(टेर\)\s*$")
DEITY = [
    ("करणी", r"करणी|करनी|करनल|करणल|किनियाणी|किनीयाणी|कनियाणी|कीनियाणी|किनयाणी|देषनोक|देशनोक|दिसणोक|देसाणे|देषाण|देसाण|रिद्धू|मेहाई|महाई"),
    ("आवड़", r"आवड़|आवड|आयल|तेमड़|तेमडा|मामड़"),
    ("हिंगलाज", r"हिंगलाज|हिगलाज"),
    ("राजल", r"राजल"),
    ("बायण", r"बायण"),
    ("देवल", r"देवल"),
]

out = []
for b in blocks:
    stanzas, buf = [], []
    for l in b["raw"]:
        buf.append(l)
        if buf[0].startswith("दोहा") and l.endswith("।।") and not END.search(l):
            stanzas.append({"k": "दोहा", "l": buf}); buf = []; continue
        mm = END.search(l)
        if mm:
            kind = "टेर" if re.search("टेर|टरे|टर", mm.group(0)) else "अंतरा"
            stanzas.append({"k": kind, "l": buf})
            buf = []
    if buf:
        stanzas.append({"k": "अंत", "l": buf})
    text = " ".join(b["raw"])
    tags = [name for name, rx in DEITY if re.search(rx, text)] or ["माताजी"]
    first = next((s for s in stanzas if s["k"] == "टेर"), stanzas[0])
    tl = next((x for x in first["l"] if not re.match(r"^(तर्ज|दोहा)", x)), first["l"][0])
    title = re.sub(r"[।,\.]+.*$", "", tl).strip() or tl
    out.append({"n": b["n"], "t": title, "tags": tags, "s": stanzas})

nums = [c["n"] for c in out]
assert nums == list(range(1, len(out) + 1)), nums
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "chirjas;", sum(len(c["s"]) for c in out), "stanzas")
from collections import Counter
print(Counter(t for c in out for t in c["tags"]))
print([ (c["n"],c["t"]) for c in out][:8])
print("no-tek:", [c["n"] for c in out if not any(s["k"]=="टेर" for s in c["s"])])
