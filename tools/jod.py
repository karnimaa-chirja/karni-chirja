#!/usr/bin/env python3
"""v127: रचनाओं का आपसी जोड़, पुरानी और नई सब पर एक ही नियम से. हाथ से लिंक नहीं लगते.
1. naam():   पाठ और उसके अर्थ में जिस कवि, माँ, लोकदेवता या वीर का नाम साफ़ लिखा है, उसका पेज; और उनके पेज से वापस (zikr)
2. saathi(): जिन दो रचनाओं में एक ही छंद छपा है, वे आपस में
नाम का नियम NAAM में: सिर्फ़ वही रूप, जिससे पहचान पक्की हो (अकेला पहला नाम नहीं)."""
import re, unicodedata, html, collections
D = "\u0900-\u097f"; J = r"(?: ?जी)?"
_n = lambda s: unicodedata.normalize("NFC", s).replace("ल़", "ळ").replace("ऴ", "ळ")
NAAM = [  # (पता, दिखने वाला नाम, रूप)
    ("/sahitya/isardas-ji/", "महात्मा ईसरदास जी", r"[ईइ][सश]रदास(?! मोयल| मोहिल)|ईसाणंद"),
    ("/sahitya/narharidas-barhath/", "नरहरिदास बारहठ", r"नरहरिदास" + J + r" ?(?:बार|रोह)|नरहरदास|अवतार ?चरित्र"),
    ("/sahitya/dursa-adha/", "दुरसा आढ़ा", r"दुरसा|दुरसो|दुरसै"),
    ("/sahitya/bankidas-asiya/", "बांकीदास आसिया", r"बा[ंँ]कीदास"),
    ("/sahitya/suryamal-mishran/", "सूर्यमल्ल मिश्रण", r"सू(?:र्यमल्?ल?|रजमाल|रजमळ|रजमल)" + J + r" ?(?:मिश्रण|मिसण|मी[सशष]ण|मीश्रण)|वंश[ -]?भास्कर"),
    ("/sahitya/umardan-lalas/", "ऊमरदान लाळस", r"[ऊउ]मरदान"),
    ("/sahitya/karnidan-kaviya/", "करणीदान कविया", r"करणीदान" + J + r" कविया|सूरज ?प्रका[सश]"),
    ("/sahitya/prithviraj-rathore/", "पृथ्वीराज राठौड़ (पीथल)", r"(?:पृथ्वीराज|प्रिथीराज|प्रथीराज)" + J + r" राठौ[ड़ड]|वेलि क्रिसन"),
    ("/sahitya/sanyaji-jhula/", "सांयाजी झूला", r"सांया ?जी|सांया ?झूला"),
    ("/sahitya/alunath-kaviya/", "अलूनाथ जी कविया", r"अलूनाथ|अलू ?जी"),
    ("/sahitya/kriparam-khidiya/", "कृपाराम खिड़िया (राजिया)", r"(?:कृपाराम|किरपाराम)" + J + r" ?खिड़िया|राजिया (?:रा|रे|रै|के) "),
    ("/sahitya/ramnath-kaviya/", "रामनाथ जी कविया", r"रामनाथ" + J + r" कविया"),
    ("/sahitya/brahmanand-swami/", "स्वामी ब्रह्मानंद जी", r"ब्रह्मान(?:ंद|न्द) ?(?:जी|स्वामी)|स्वामी ब्रह्मान(?:ंद|न्द)"),
    ("/sahitya/swarupdas-swami/", "स्वामी स्वरूपदास जी", r"स्वर[ूु]पदास|पांडव यशेन्दु"),
    ("/sahitya/kesari-singh-ji/", "केसरीसिंह बारहठ", r"के[सश]री ?सिंह" + J + r" ?(?:सौदा )?बारह?[ठट]"),
    ("/sahitya/hinglajdan-kaviya/", "हिंगलाजदान कविया", r"हिंगळाज ?दान" + J + r" कविया|हिंगलाज ?दान" + J + r" कविया|मेहाई महिमा"),
    ("/sahitya/dula-kag/", "दुला भाया काग", r"द[ुू]ला भाया|काग ?बापू|कवि काग|भगत बापू"),
    ("/sahitya/ganeshpuri-swami/", "स्वामी गणेशपुरी जी", r"गणेशपुरी"),
    ("/sahitya/opa-adha/", "ओपा आढ़ा", r"ओपा" + J + r" ?आढ|ओपै आढ"),
    ("/sahitya/saman-bai/", "समान बाई", r"समान ?बाई"),
    ("/sahitya/hamirdan-ratnu/", "हमीरदान रतनू", r"हमीर(?:दान)?" + J + r" रतनू"),
    ("/sahitya/kisnaji-adha/", "किसनाजी आढ़ा", r"किसना" + J + r" ?आढ|रघुवर ?जस ?प्रका[सश]"),
    ("/sahitya/meghani-zaverchand/", "झवेरचंद मेघाणी", r"मेघाणी"),
    ("/sahitya/aasaji-rohadiya/", "आसाजी रोहड़िया", r"आसा" + J + r" (?:बारह?ठ|रोहड़िया)|आसै बारठ|आसो बारठ"),
    ("/sahitya/mehaji-vithu/", "मेहाजी वीठू", r"मेहा" + J + r" [वब]ीठू"),
    ("/sahitya/chand-bardai/", "महाकवि चंद बरदाई", r"च(?:ंद|न्द) ?बरदाई|पृथ्वीराज रासो"),
    ("/sahitya/shivdas-gadan/", "शिवदास गाडण", r"शिवदास" + J + r" गाडण|अच[ळल]दास खीची री व"),
    ("/sahitya/jaga-khidiya/", "खिड़िया जगाजी", r"ज(?:ग्गा|गा)" + J + r" खिड़िया|खिड़िया जगा"),
    ("/sahitya/raysingh-sandu/", "रायसिंह सांदू (मोतिया)", r"रायसिंह" + J + r" सांदू|मोतिया रा (?:सोरठा|दूहा)"),
    ("/sahitya/gopaldan-kaviya/", "गोपालदान कविया", r"गोपालदान" + J + r" कविया|लावा ?रासा"),
    ("/sahitya/mahadan-mehdu/", "महादान मेहडू", r"महादान" + J + r" मेह[डड़]ू"),
    ("/sahitya/hukmichand-khidiya/", "हुकमीचंद खिड़िया", r"हुक(?:मी|म)च(?:ंद|न्द)" + J + r" खिड़िया"),
    ("/sahitya/kesodas-gadan/", "केसोदास गाडण", r"के(?:सो|शव)दास" + J + r" गाडण"),
    ("/vishay/pabuji/", "पाबूजी", r"पाबू(?!दान| ?दान|सर)"),
    ("/vishay/gogaji/", "गोगाजी", r"गोगा ?जी|जाहर ?वीर|गोगादे(?!व)"),
    ("/vishay/ramdevji/", "बाबा रामदेव जी", r"बाबा रामदेव|रामदेव ?जी|रामदेव ?पीर|राम(?:सा|दे) ?पीर"),
    ("/vishay/jambhoji/", "गुरु जांभोजी", r"जा(?:ंभो|म्भो) ?जी|ज(?:ंभे|म्भे)[शसष्व]"),
    ("/vishay/durgadas/", "दुर्गादास राठौड़", r"दुर[गग्]*ादास|दुर्गादास"),
    ("/vishay/maharana-pratap/", "महाराणा प्रताप", r"(?:महाराणा|राणा|राण) (?:प्रताप|परताप|पातळ|पातल)|हळ?ल?्?दी ?घाटी"),
    ("/vishay/aauwa-dharna/", "आऊवा का धरणा", r"आ[ऊउ]वा|आ[ऊउ]वै"),
    ("/vishay/hanuman/", "हनुमान जी", r"हनुमान(?!म|प्र|सिं|दा|ला|ग| ?सिंह| ?दान| ?प्र)|बजरंग(?!ल|दा|सिं| ?लाल| ?सिंह)"),
    ("/vishay/mahabharat/", "महाभारत के प्रसंग", r"द्र[ोौ]पदी|पा[ंँ]चा[लळ]ी|कुरुक्षेत्र|महाभारत"),
    ("/mata/karni/", "करणी माँ", r"करणी ?(?:माँ|मां|माता|मात|जी)|करनी ?(?:माता|जी)|करनळ|करनल|दे[सश]नोक|मेहाई|किनियाणी|किनियांणी"),
    ("/mata/aavad/", "आवड़ माँ", r"आवड़?(?: ?(?:माँ|मां|माता|मात|जी|देवी))|तेमड़ा?|तनोट"),
    ("/mata/hinglaj/", "हिंगलाज माँ", r"हिंग[लळ]ाज(?! ?दान)"),
    ("/mata/deval/", "देवल माँ", r"देवल (?:माँ|मां|माता|देवी|बाई|चारणी)"),
    ("/mata/khodiyar/", "खोडियार माँ", r"खोडियार|खोडल"),
    ("/mata/saini/", "सैणी माँ", r"सैणी"),
    ("/mata/chandu/", "चंदू माँ", r"चंदू ?(?:माँ|मां|माता|माऊ|बाई|आई)"),
    ("/mata/sonal/", "सोनल माँ", r"सोनल ?(?:माँ|मां|आई)|आई सोनल"),
    ("/mata/mogal/", "मोगल माँ", r"मोगल ?(?:माँ|मां|माता|आई|धाम)"),
    ("/mata/gatrad/", "गात्राड़ माँ", r"गात्राड़|गातराड़|गात्राड|गातराड"),
    ("/mata/rajal/", "राजल माँ", r"राज[लळ] ?(?:माँ|मां|माता|बाई|आई)"),
    ("/mata/chalkanechi/", "चाळकनेची माँ", r"चा[लळ]कनेची|चा[लळ]कराय"),
    ("/mata/indra-baisa/", "इंद्र बाईसा", r"इ(?:ंद्र|न्द्र) ?(?:बाई|कंवर)"),
]
RX = [(u, n, re.compile(f"(?<![{D}])(?:{_n(r)})")) for u, n, r in NAAM]
CHIP = 10
ZIKR = collections.defaultdict(list)  # पता → [(हमारा पेज, शीर्षक, किसकी, विधा)]


def naam(t, chhodo=()):
    """→ [(पता, नाम)], ज़्यादा बार आया नाम पहले"""
    t = _n(t); L = [(len(rx.findall(t)), u, n) for u, n, rx in RX if u not in chhodo]
    return [(u, n) for c, u, n in sorted((x for x in L if x[0]), key=lambda x: -x[0])]


def darj(L, pata, shirshak, kisne, vidha):
    for u, _ in L: ZIKR[u].append((pata, shirshak, kisne, vidha))


CHH, DIKHE = collections.defaultdict(list), {}  # छंद की छाप → [रचना का पता]; पता → (शीर्षक, किसकी)
def _chhap(L):
    s = re.sub(rf"[^{D}]|[\u093c\u0964-\u096f\u0970]", "", unicodedata.normalize("NFD", _n("".join(L)))).translate({0x902: None, 0x901: None}); return s if len(s) > 34 else ""
def chhand(pata, shirshak, kisne, SS):
    """SS: रचना के छंद (हर छंद = पंक्तियाँ)"""
    DIKHE[pata] = (shirshak, kisne, len(SS))
    for x in {_chhap(L) for L in SS} - {""}: CHH[x].append(pata)
def saathi_():
    """→ {पता: [(दूसरा पता, कितने छंद एक जैसे)]}: कम से कम दो छंद, या छोटी रचना का आधा"""
    C = collections.Counter()
    for x in CHH.values():
        P = sorted(set(x))
        if 1 < len(P) < 9:
            for a in P:
                for b in P:
                    if a != b: C[a, b] += 1
    O = collections.defaultdict(list)
    for (a, b), n in C.most_common():
        if n > 1 or n * 2 >= min(DIKHE[a][2], DIKHE[b][2]): O[a].append((b, n))
    return O

SAATH = {}


def html_naam(pata, have=()):
    """रचना के नीचे: "इसमें जिनका नाम आया" और एक जैसे छंद वाली दूसरी रचनाएँ"""
    e = html.escape; L = [x for x in NM.get(pata, []) if x[0] not in have][:CHIP]; S = SAATH.get(pata, [])[:6]
    return ((f'<h2 class="sec">इसमें जिनका नाम आया</h2><div class="chips wrapc vjd">' + "".join(f'<a class="chip" href="{u}">{e(n)}</a>' for u, n in L) + "</div>") if L else "") + (
        '<h2 class="sec">यही छंद इनमें भी हैं</h2><div class="box kbx">' + suchi([(b, DIKHE[b][0], DIKHE[b][1], f"{n} छंद एक जैसे" if n > 1 else "एक छंद एक जैसा") for b, n in S]) + "</div>" if S else "")


def suchi(L, first=0):
    e = html.escape; li = [f'<li class="kr"><a href="{u}"><span class="n">📄</span><span><span class="t">{e(t)}</span><span class="tags">{e(" · ".join(x for x in (v, k) if x))}</span></span><i class="cv">›</i></a></li>' for u, t, k, v in L]
    if first and len(li) > first + 3: return f'<ul class="list klist">{"".join(li[:first])}</ul><details class="kdx"><summary>बाकी {len(li) - first} देखें</summary><ul class="list klist">{"".join(li[first:])}</ul></details>'
    return f'<ul class="list klist">{"".join(li)}</ul>'


def zikr(u, shirshak, chhodo=()):
    """कवि या विषय के पेज पर: वे रचनाएँ, जिनके पाठ या अर्थ में इनका नाम आया (जो ऊपर पहले से दिखीं, वे नहीं)"""
    L = [x for x in ZIKR.get(u, []) if x[0] not in chhodo and not x[0].startswith(u)]
    return f'<h2 class="sec">{shirshak} <small class="cnt">{len(L)}</small></h2><div class="box kbx">{suchi(L, 5)}</div>' if L else ""


NM = {}
def sab(RACHNA):
    """RACHNA: [(पता, शीर्षक, किसकी, विधा, पाठ + अर्थ, [छंद], कवि का अपना पेज)] — पुरानी और नई सब एक साथ"""
    for u, t, k, v, x, SS, apna in RACHNA:
        NM[u] = naam(x, {apna}); darj(NM[u], u, t, k, v); chhand(u, t, k, SS)
    SAATH.update(saathi_()); print(f"  🔗 जोड़: {len(NM)} रचनाएँ, {sum(map(len, NM.values()))} नाम पेजों से जुड़े, {len(SAATH)} रचनाएँ एक जैसे छंद से आपस में")
