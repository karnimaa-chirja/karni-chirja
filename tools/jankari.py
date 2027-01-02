"""v221: हर छोटी जानकारी (शब्द, पाठ-भेद, किस्से, तारीख, पोथी) साइट पर. डेटा data/sangrah/jankari/ (tools/bada_lagao.py jankari बनाता है).
रचना के पेज पर एक बंद डिब्बा; भीतर का सामान खोलने पर ही उतरता है (/jankari/<नाम>.json), ताकि पेज भारी न हो. जिस किताब का पाठ अभी नहीं लगा, उसकी जानकारी /sahitya/jankari/ पर."""
import functools, json
from html import escape as e
from pathlib import Path
R = Path(__file__).resolve().parent.parent; D = R / "data/sangrah/jankari"; U = "/sahitya/jankari/"
KISM = ["किस्से और मौके", "माँ और देवी", "कवि और सम्मान", "तारीख और जगह", "दूसरी रचनाएँ और पोथियाँ", "पाठ-भेद", "मूल पंक्ति और उसका अर्थ", "छपाई और पाठ की बात", "कठिन शब्द"]
AAM = {"_KHOJ-KARNI": ("माँ करणी, हिंगलाज और आवड़ पर लिखे ग्रंथ", "जिन ग्रंथों का नाम मिलता है, पर पाठ अभी नहीं मिला; और उनकी हाथ की लिखी पोथी कहाँ है"), "_KHOJ-ANUKRAM": ("बिना नाम के छपे डिंगल गीत", "छपी अनुक्रमणिकाओं से उनके असली कवि"),
       "_RUKHMANI-1": ("रुषमणी-हरण (सांयाजी झूला)", "छपी पुस्तक के सब पाठ-भेद, सं. पुरुषोत्तमलाल मेनारिया; पूरा पाठ अर्थ के साथ बाद में"), "_KHYAT-1": ("दयालदास और बांकीदास री ख्यात के गीत", "शब्द, प्रसंग और कवि; पाठ दूसरी प्रति से मिलाकर लगेगा"),
       "_ABU-1": ("आबूजी रो छंद और आबू शैल री गजल", "शोध-पत्रिका से; छपाई टूटी है, पाठ दूसरी प्रति से मिलाकर लगेगा"), "_BRAHMPAD-1": ("ब्रह्मानंद स्वामी के 31 पद", "भजनसारसिंधु (1942) से, गुजराती शब्दों के अर्थ"), "_DEVANAND-1": ("देवानंद स्वामी के 16 पद", "भजनसारसिंधु (1942) से, गुजराती शब्दों के अर्थ"),
       "_MEGHANI-1": ("झवेरचंद मेघाणी की पुस्तकों से", "जीवण रोहड़िया की बारमासी, मेह-उजळी के दुहे और दूसरी चारणी रचनाएँ"), "_KESARI-2": ("ठाकुर केसरीसिंह जी बारहठ की रचनाएँ", "राजस्थान साहित्य अकादमी की पुस्तक (1984) से हर रचना का भाव और प्रसंग"),
       "_NAINSI-1": ("मुंहता नैणसी री ख्यात", "चारण कवियों के पद्यों के आसपास के किस्से और प्रसंग"), "_KAVIRATNA-1": ("कविरत्नमाला के चारण कवि", "मुंशी देवीप्रसाद (1911) की लिखी बातें: जन्म, देहांत, ग्रंथ और सम्मान")}
@functools.cache
def lo(k): f = D / (k + ".json"); return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
def dibba(k, khand=None, naam="इस रचना की हर छोटी जानकारी"):
    """k = कवि__रचना; khand None = सब, नहीं तो उसी भाग की"""
    L = [x for x in lo(k) if khand is None or x[1] == khand]; s = [KISM[i] for i in sorted({x[0] for x in L})][:4]
    return f'<details class="kdx jnk noprint" data-jnk="{e(k)}" data-k="{"" if khand is None else khand}"><summary>{e(naam)} <small>{len(L)}</small></summary><p class="jnb">{e(", ".join(s))}</p><div class="jnd"></div></details>' if L else ""
def build(OUT, put, crumbs, RC):
    (OUT / "jankari").mkdir(exist_ok=True); g = 0
    for f in sorted(D.glob("*.json")): L = lo(f.stem); g += len(L); (OUT / "jankari" / f.name).write_text(json.dumps([x[:9] for x in L], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    assert not [f.stem for f in D.glob("_*.json") if f.stem not in AAM], "jankari.AAM में नाम लिखो"
    h = "".join(f'<section class="jnh"><h2 class="sec">{e(t)}</h2><p class="jnb">{e(b)}</p>{dibba(k, None, "सारी जानकारी खोलें")}</section>' for k, (t, b) in AAM.items() if lo(k))
    o = "".join(f'<li><a href="/sahitya/{f.stem.replace("__", "/")}/"><span><span class="t">{e(RC[tuple(f.stem.split("__"))]["शीर्षक"])}</span><span class="tags">{len(lo(f.stem))} बातें, इसी के पेज पर</span></span><i class="cv">›</i></a></li>' for f in sorted(D.glob("[!_]*.json")))
    put(U, "चारण साहित्य की छोटी-छोटी जानकारी | शब्द, पाठ-भेद, किस्से और पोथियाँ", f"पुरानी छपी पुस्तकों के पन्नों से जुटाई {g:,} बातें: कठिन शब्द, पाठ-भेद, किस्से, कवियों का ब्योरा, तारीखें और हाथ की लिखी पोथियों के पते, हर एक पन्ने के साथ.",
        crumbs(("/sahitya/", "साहित्य"), (None, "छोटी-छोटी जानकारी")) + f'<p class="jnb">पुरानी छपी पुस्तकों के पन्ने पढ़ते समय जो भी छोटी बात मिली, वह यहाँ है, पन्ने के नंबर और लिखने वाले के नाम के साथ। कुल <b>{g:,}</b> बातें। जहाँ {{?}} है, वहाँ पन्ने पर अक्षर साफ़ नहीं था, इसलिए अंदाज़े से नहीं भरा।</p>{h}<h2 class="sec">इन रचनाओं के अपने पेज पर</h2><ul class="list card">{o}</ul>', "/sahitya/", "छोटी-छोटी जानकारी", "पन्ने के साथ")
