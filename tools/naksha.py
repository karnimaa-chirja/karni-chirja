"""v39: घेराव चरण 1 का YouTube नक्शा (data/gherav/channels.csv, singers.csv — Perplexity) साइट पर दिखाना.
- कलाकार पेज: उनका YouTube चैनल (लिंक + सब्सक्राइबर) और गाँव — सिर्फ़ जहाँ नक्शे में "पक्का नहीं" न लिखा हो.
- /youtube/ पेज और माँ के पेज: माँ-वार चारण-देवी चैनल (सिर्फ़ नाम + लिंक).
समाज (जाति) कहीं नहीं दिखाते. data/ नहीं बदलता."""
import csv, re, collections
from html import escape as e
import naam

CORE = ["करणी", "मेहाई", "आवड़", "तेमड़", "तैमड़", "इंद्र", "इन्द्र", "हिंगलाज", "गीगा", "गिगा", "गिगई", "सुवा", "चाळकनेची", "चालकनेची", "देवल", "सोनल", "मोगल", "राजल",
        "बिरवड़ी", "विरवड़ी", "चावंड", "चावण्ड़", "खोडियार", "बायण", "सैणल", "चंदू"]
OTHER = ["माजीसा", "भटियाणी", "भाटियाणी", "नागणे", "भादरिया", "सच्चियाय", "जीण", "जमवाय", "आई माता", "सती"]
SHAK = "पक्का नहीं"


def _num(s):
    m = re.search(r"\d+", s or "")
    return int(m.group()) if m else 0


class Naksha:
    def __init__(self, root, mata_rx):
        d = root / "data" / "gherav"
        self.ok = (d / "channels.csv").exists()
        self.ch, self.by_name, self.singer = [], {}, {}
        if not self.ok:
            return
        for c in csv.DictReader(open(d / "channels.csv", encoding="utf-8-sig")):
            c = {k: (v or "").strip() for k, v in c.items()}
            if not c["चैनल_लिंक"].startswith("https://www.youtube.com/"):
                continue
            self.by_name[c["चैनल_नाम"].lower()] = c
            dv = c["देवी"]
            core, oth = sum(x in dv for x in CORE), sum(x in dv for x in OTHER)
            if SHAK in c["नोट"] or not core or oth > core:
                continue
            # पहली देवी (नक्शे में जो पहले लिखी) — उसी माँ के पेज पर
            first = None
            for part in dv.split(";"):
                for nm, sl, rx in mata_rx:
                    if sl != "mataji" and re.search(rx, part):
                        first = (nm, sl); break
                if first: break
            if not first:
                continue
            c["_m"], c["_n"] = first, _num(c["माताजी_वीडियो_लगभग"])
            self.ch.append(c)
        self.ch.sort(key=lambda c: -c["_n"])
        for s in csv.DictReader(open(d / "singers.csv", encoding="utf-8-sig")):
            s = {k: (v or "").strip() for k, v in s.items()}
            for nm in (s["गायक"], s["artist_english"]):
                if nm:
                    self.singer.setdefault(naam.chabi(nm), []).append(s)

    def _chan(self, name):
        return self.by_name.get((name or "").strip().lower())

    def kalakar(self, v):
        """कलाकार पेज के लिए छोटा डिब्बा (या "")"""
        if not self.ok:
            return ""
        rows, c, gaon = [], None, ""
        own = v.get("समूह") == "चैनल"
        if own:
            c = self._chan(v["नाम"].replace(" जी", ""))
        else:
            m = self.singer.get(naam.chabi(v["नाम"]), [])
            if len(m) == 1:  # एक से ज़्यादा मिले तो अंदाज़ा नहीं
                s = m[0]
                c = self._chan(s["मुख्य_चैनल"])
                # गाँव नहीं दिखाते: नक्शे के गाँव जाँचे हुए नहीं (जैसे गणपतदान सांगड़ जी → "सुवाप"), गलत गाँव किसी के पेज पर ठीक नहीं
        if c and SHAK not in c["नोट"]:
            sub = f' · {e(c["सब्सक्राइबर"])} सब्सक्राइबर' if c["सब्सक्राइबर"] else ""
            rows.append(f'<a class="nkr" href="{e(c["चैनल_लिंक"])}" target="_blank" rel="noopener"><span>📺</span><span><b>{"YouTube चैनल" if own else "YouTube पर इनके सबसे ज़्यादा वीडियो"}: {e(c["चैनल_नाम"])}</b><small>चैनल खोलें{sub}</small></span><i>↗</i></a>')
        if gaon:
            rows.append(f'<div class="nkr"><span>🏡</span><span><b>{e(gaon)}</b><small>गाँव / शहर</small></span></div>')
        return f'<div class="nkx">{"".join(rows)}</div>' if rows else ""

    def card(self, c):
        g = "; ".join(x for x in c["मुख्य_गायक"].split(";")[:3] if x.strip())
        sub = f'{e(c["सब्सक्राइबर"])} सब्सक्राइबर · ' if c["सब्सक्राइबर"] else ""
        return (f'<li><a href="{e(c["चैनल_लिंक"])}" target="_blank" rel="noopener"><span class="n">📺</span><span><span class="t">{e(c["चैनल_नाम"])}</span>'
                f'<span class="tags">{sub}माताजी के लगभग {c["_n"]} वीडियो{(" · " + e(g)) if g else ""}</span></span><i class="cv">↗</i></a></li>')

    def mata_list(self, sl):
        return [c for c in self.ch if c["_m"][1] == sl]

    def mata_box(self, nm, sl, mdn):
        L = self.mata_list(sl)
        if not L:
            return ""
        return (f'<h2 class="sec" id="youtube">📺 {mdn} — YouTube चैनल <small class="cnt">{len(L)}</small></h2><div class="box kbx"><ul class="list">'
                + "".join(self.card(c) for c in L[:6]) + f'</ul><a class="kdx more2" href="/youtube/#{sl}">सभी {len(L)} चैनल ›</a></div>')

    def page_body(self, morder, mdn):
        out, toc = [], []
        for nm, sl in morder:
            L = self.mata_list(sl)
            if not L:
                continue
            toc.append(f'<a class="chip" href="#{sl}">{mdn(nm)} <small>{len(L)}</small></a>')
            li = [self.card(c) for c in L]
            out.append(f'<h2 class="sec" id="{sl}">{mdn(nm)} <small class="cnt">{len(L)} चैनल</small></h2><div class="box kbx"><ul class="list">{"".join(li[:12])}</ul>'
                       + (f'<details class="kdx"><summary>और {len(li) - 12} चैनल</summary><ul class="list">{"".join(li[12:])}</ul></details>' if len(li) > 12 else "") + '</div>')
        n = sum(len(self.mata_list(sl)) for _, sl in morder)
        return n, ('<p class="intro">माताजी की चिरजा, स्तुति और जागरण डालने वाले YouTube चैनल — माँ के हिसाब से। गिनती लगभग है। चैनल खोलकर वहीं सुनें, '
                   'और इनमें से चुनी हुई चिरजाएँ यहाँ भी जुड़ती जा रही हैं।</p>'
                   f'<div class="chips wrapc">{"".join(toc)}</div>' + "".join(out))
