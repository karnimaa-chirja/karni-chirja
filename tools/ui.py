"""v43: पूरी साइट के एक जैसे रेखा-चिह्न, और JS/CSS को हल्का करना.

- चिह्न एक बार पेज के शुरू में (SPRITE), बाकी जगह सिर्फ़ <use> — हर फ़ोन पर एक जैसे दिखें
  (🪔 जैसे नए emoji Android 9 और पुराने फ़ोन में डिब्बा ☒ बन जाते हैं).
- emo(html): हमारे अपने शीर्षक/बटन के शुरू का emoji → चिह्न. सिर्फ़ टैग के ठीक बाद वाला; पाठ के बीच का कुछ नहीं छूता.
"""
import json
import re

ICONS = {
    "home": '<path d="M4 11.500 12 5l8 6.500V20h-5.500v-5h-5v5H4z"/>',
    "diya": '<path d="M12 3c2 2.400 2.600 3.700 2.600 5a2.600 2.600 0 0 1-5.200 0c0-1.300.6-2.600 2.600-5zM3 13h18c-.8 4-4.300 6-9 6s-8.200-2-9-6zM8.500 21h7"/>',
    "book": '<path d="M12 6.500C10 5 7 4.500 3.500 4.500v13.500c3.500 0 6.500.5 8.500 2 2-1.500 5-2 8.500-2V4.500C17 4.500 14 5 12 6.500zm0 0V20"/>',
    "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.500 11.500a6.500 6.500 0 0 0 13 0M12 18v3"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4.500 20.500c.6-4 3.600-6 7.500-6s6.900 2 7.500 6"/>',
    "share": '<path d="M12 15V4m0 0L8 8m4-4 4 4M5 13v7h14v-7"/>',
    "temple": '<path d="M12 7V2.500h4M12 7c-.8 2.800-4 4-4 7h8c0-3-3.200-4.200-4-7zM5 14h14M6.500 14v7M17.500 14v7M4 21h16M10 21v-2.500a2 2 0 0 1 4 0V21"/>',
    "books": '<path d="M5 4h4v16H5zM9 4h4v16H9zM13.500 5l3.800-1 3.700 15-3.800 1z"/>',
    "heart": '<path d="M12 20S4 15 4 9.300A4.300 4.300 0 0 1 12 7a4.300 4.300 0 0 1 8 2.300C20 15 12 20 12 20z"/>',
    "search": '<circle cx="10.500" cy="10.500" r="6.500"/><path d="m15.500 15.500 5 5"/>',
    "play": '<path fill="currentColor" d="M8.500 5.500v13l10.500-6.500z"/>',
    "pause": '<path fill="currentColor" stroke="none" d="M7 5.500h3.500v13H7zM13.500 5.500H17v13h-3.500z"/>',
    "note": '<path d="M9 18V6l10-2v12"/><circle cx="6.500" cy="18" r="2.500"/><circle cx="16.500" cy="16" r="2.500"/>',
    "full": '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5M8.500 10h7M8.500 14h7"/>',
    "pdf": '<path d="M6 3h8.500L19 7.500V21H6zM14 3v5h5M12.500 11v6.500m0 0L10 15m2.500 2.500L15 15"/>',
    "pen": '<path d="m4 20 1-4.500L16 4.500a2.100 2.100 0 0 1 3.500 3.500L8.500 19z"/>',
    "chat": '<path d="M4 5h16v11.500H10L5.500 20v-3.500H4z"/>',
    "flower": '<circle cx="12" cy="12" r="2.200"/><path d="M12 9.800c-2.500-2-2.500-6 0-6.300 2.500.3 2.500 4.300 0 6.300zm2.200 1.500c1.200-3 5-3.800 6-1.600.5 2.500-3.200 3.700-6 1.600zm-.8 2.500c3.200-.2 5.200 3.100 3.400 4.800-2.200 1.300-4.400-1.900-3.400-4.800zm-2.800 0c1 2.900-1.200 6.100-3.400 4.800-1.800-1.700.2-5 3.400-4.800zm-.8-2.500c-2.800 2.100-6.500.9-6-1.600 1-2.200 4.800-1.400 6 1.600z"/>',
    "ext": '<path d="M8 16 17 7M9.500 7H17v7.500"/>',
    "key": '<circle cx="8" cy="15.500" r="4"/><path d="m11 12.500 8.500-8.500M15.500 8l3 3M18 5.500l2 2"/>',
    "spark": '<path d="M12 3.500c.8 5 3.500 7.700 8.500 8.500-5 .8-7.700 3.500-8.500 8.500-.8-5-3.500-7.700-8.500-8.500 5-.8 7.700-3.500 8.500-8.500z"/>',
    "list": '<path d="M8.500 6H20M8.500 12H20M8.500 18H20M4.500 6h.01M4.500 12h.01M4.500 18h.01"/>',
    "mala": '<circle cx="12" cy="9.500" r="6.500" stroke-dasharray="1.500 2.600"/><path d="M12 16v2.500m0 0-2 3m2-3 2 3"/>',
    "phone": '<rect x="7" y="2.500" width="10" height="19" rx="2.200"/><path d="M10.500 18.500h3"/>',
    "save": '<path d="M14 2.500H9A2.200 2.200 0 0 0 6.800 4.700v14.600A2.200 2.200 0 0 0 9 21.500h6a2.200 2.200 0 0 0 2.200-2.200V14M10.500 18.500h3M17.500 3v7.500m0 0-3-3m3 3 3-3"/>',
    "tv": '<rect x="3.500" y="6.500" width="17" height="11.500" rx="2"/><path d="m8.500 2.500 3.500 4 3.500-4M8 21.500h8"/>',
    "off": '<path d="M3 3l18 18M8.500 15.500a5 5 0 0 1 6-.8M5 12a10 10 0 0 1 4-2.500M19 12a10 10 0 0 0-6.500-3M12 19h.01"/>',
    "speak": '<path d="M4 10v4h3l7 4.500v-13L7 10zM17.500 9a4 4 0 0 1 0 6M20 6.500a8 8 0 0 1 0 11"/>',
    "group": '<circle cx="12" cy="8" r="3"/><circle cx="5" cy="10" r="2.200"/><circle cx="19" cy="10" r="2.200"/><path d="M6.500 20c.3-4 2.500-6 5.500-6s5.200 2 5.500 6M1.800 18c.2-2.600 1.500-4 3.700-4M22.200 18c-.2-2.600-1.500-4-3.700-4"/>',
    "phonein": '<rect x="7" y="2.500" width="10" height="19" rx="2.200"/><path d="M10 8h4M10 11h4M10 14h2.500"/>',
    "wa": '<path fill="currentColor" stroke="none" d="M12 2a10 10 0 0 0-8.600 15.100L2 22l5-1.300A10 10 0 1 0 12 2Zm0 18.200a8.200 8.200 0 0 1-4.200-1.200l-.3-.2-3 .8.8-2.900-.2-.3A8.200 8.200 0 1 1 12 20.200Zm4.500-6.100c-.2-.1-1.500-.7-1.700-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.700 6.700 0 0 1-3.300-2.900c-.3-.4.2-.4.7-1.300.1-.2 0-.3 0-.4l-.8-1.800c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.200 5.200 5.200 0 0 0 1.100 2.700 11.800 11.800 0 0 0 4.500 4c1.700.7 2.300.8 3.100.6a2.700 2.700 0 0 0 1.800-1.200 2.200 2.200 0 0 0 .2-1.200c-.1-.1-.3-.2-.5-.3Z"/>',
}
# सिर्फ़ app.js में लगने वाले चिह्न — app.js खुद पेज में जोड़ता है, हर पेज में दोहराते नहीं
ICONS_JS = {
    "ok": '<path d="M4.500 12.500 10 18 20 6.500"/>',
    "prev": '<path fill="currentColor" d="M18 6v12l-9-6z"/><path d="M6.500 6v12"/>', "next": '<path fill="currentColor" d="M6 6v12l9-6z"/><path d="M17.500 6v12"/>',
    "back10": '<path d="M5 4.500V10h5.500M5.500 10a7.500 7.500 0 1 1-.9 4"/>', "fwd10": '<path d="M19 4.500V10h-5.500M18.500 10a7.500 7.500 0 1 0 .9 4"/>',
    "grip": '<path stroke-width="3" d="M9 6h.01M15 6h.01M9 12h.01M15 12h.01M9 18h.01M15 18h.01"/>',
    "grow": '<path d="M14 4h6v6M20 4l-7 7M10 20H4v-6M4 20l7-7"/>', "shrink": '<path d="M20 10h-6V4M14 10l6-6M4 14h6v6M10 14l-6 6"/>',
    "loop": '<path d="m17 3.500 3 3-3 3M20 6.500H8a4 4 0 0 0-4 4V12M7 20.500l-3-3 3-3M4 17.500h12a4 4 0 0 0 4-4V12"/>',
    "mix": '<path d="M4 7h3.500l7.500 10H20M4 17h3.500l2.300-3M13.200 10 15 7h5M17.500 4.500 20 7l-2.500 2.500M17.500 14.500 20 17l-2.500 2.500"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.600 5.600 7 7M17 17l1.400 1.400M5.600 18.400 7 17M17 7l1.400-1.400"/>',
    "moon": '<path d="M19.500 14.500a8 8 0 0 1-10-10 8 8 0 1 0 10 10z"/>', "half": '<circle cx="12" cy="12" r="8"/><path fill="currentColor" stroke="none" d="M12 4a8 8 0 0 1 0 16z"/>',
    "trash": '<path d="M5 7h14M10 7V4.500h4V7M7 7l.8 12.500h8.400L17 7M10.500 10.500v6M13.500 10.500v6"/>', "exit": '<path d="M14 4H6v16h8M10 12h10M17 8.500l3.500 3.500-3.500 3.500"/>',
    "link": '<path d="M10 14a3.500 3.500 0 0 0 5 0l3.500-3.500a3.500 3.500 0 0 0-5-5l-1 1M14 10a3.500 3.500 0 0 0-5 0l-3.500 3.500a3.500 3.500 0 0 0 5 5l1-1"/>',
    "copy": '<path d="M9 8h10v12H9zM6 16H5V4h10v1"/>', "qr": '<path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h2.500v2.500H14zM17.500 17.500H20V20h-2.500zM18 14h2M14 20h.5"/>', "image": '<path d="M4 5h16v14H4zM4 16l4.500-4.500 4 4 3-3L20 16"/><circle cx="15.500" cy="9" r="1.300"/>',
    "sync": '<path d="M12 4v16M8 8l4-4 4 4M8 16l4 4 4-4"/>', "undo": '<path d="m8.500 5.500-4 4 4 4M5 9.500h9a5 5 0 0 1 0 10h-3"/>',
}
_num = lambda v: re.sub(r"\.0+(?!\d)", "", re.sub(r"(\.\d*?[1-9])0+(?!\d)", r"\1", v))
SPRITE = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">'
          + "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{_num(v)}</symbol>' for k, v in ICONS.items()) + "</svg>")


SPRITE_JS = "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{_num(v)}</symbol>' for k, v in ICONS_JS.items())


def ic(k, cls="ic"):
    assert k in ICONS, k
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{k}"/></svg>'


# शीर्षक/बटन के शुरू में लगने वाले emoji → चिह्न
EMO = {"🪔": "diya", "🎤": "mic", "📜": "book", "📖": "book", "📚": "books", "🎵": "note", "🎶": "note", "🎼": "note", "👤": "user", "❤️": "heart", "♡": "heart", "🔍": "search",
       "📤": "share", "📕": "pdf", "📄": "list", "📰": "list", "📺": "tv", "🌼": "flower", "🌟": "flower", "✍️": "pen", "✒️": "pen", "🖋️": "pen", "🗣️": "chat", "💬": "chat",
       "📿": "mala", "▶️": "play", "▶": "play", "📲": "phone", "📥": "phone", "📌": "list", "📴": "off", "↗": "ext", "📞": "phone", "🔑": "key", "✨": "spark"}
_ALT = "|".join(sorted((re.escape(k) for k in EMO), key=len, reverse=True))
_RX = re.compile(r'(<(?!title|option|textarea|script|style)[a-z][a-z0-9]*(?:\s[^<>]*)?>)(\s*)(' + _ALT + r')\ufe0f?(?= |<|$)( ?)')


def emo(h):
    """<h2>🪔 चिरजाएँ → <h2>[दीया] चिरजाएँ — सिर्फ़ जहाँ emoji किसी टैग का पहला अक्षर हो"""
    return _RX.sub(lambda m: m.group(1) + ic(EMO[m.group(3)]) + m.group(4), h)


def _icq(k):  # बिना उद्धरण-चिह्न — JS के '…' और "…" दोनों में सुरक्षित
    return f"<svg class=ic aria-hidden=true><use href=#i-{k} /></svg>"


_JS1 = re.compile(r"(?<=>)(" + _ALT + r")\ufe0f?(?= |<|')")
_JS2 = re.compile(r'"(' + _ALT + r')\ufe0f?"')


def emo_js(src):
    """app.js के HTML-टुकड़ों में भी वही चिह्न: '>🪔 ' और अकेला "🪔" (toast/alert के वाक्य नहीं छूते)"""
    src = _JS1.sub(lambda m: _icq(EMO[m.group(1)]), src)
    assert not re.search(r'textContent = [^;]*"(?:' + _ALT + r')\ufe0f?"', src), "textContent में चिह्न नहीं, innerHTML + ic() लगाएँ"
    src = _JS2.sub(lambda m: '"' + _icq(EMO[m.group(1)]) + '"', src)
    ks = set(re.findall(r'\bic\("(\w+)"', src)) - set(ICONS) - set(ICONS_JS)
    assert not ks, f"ऐसे चिह्न नहीं बने: {ks}"
    assert src.count('"/*ICJS*/"') == 1
    return src.replace('"/*ICJS*/"', json.dumps(SPRITE_JS))


def min_css(c):
    c = re.sub(r"/\*.*?\*/", "", c, flags=re.S)
    c = re.sub(r"\s*\n\s*", "", c)
    return re.sub(r"\s*([{};,>])\s*", r"\1", c).replace(";}", "}")


def min_js(j):
    """सुरक्षित हल्का करना: पूरी पंक्ति वाली टिप्पणियाँ और आगे की खाली जगह हटाना (बाकी कोड जस का तस)"""
    out, blk = [], False
    for ln in j.split("\n"):
        t = ln.strip()
        if blk:
            if "*/" in t:
                blk = False
                t = t.split("*/", 1)[1].strip()
            else:
                continue
        if t.startswith("/*"):
            if "*/" in t:
                t = t.split("*/", 1)[1].strip()
            else:
                blk = True
                continue
        if not t or t.startswith("//"):
            continue
        out.append(t)
    return "\n".join(out) + "\n"


def arpt(teen=True, nitya=False, x=""):
    """v140: अर्थ कितना दिखे — तीन खुले विकल्प (सिर्फ़ मूल, भावार्थ, पूरा अर्थ); जहाँ भावार्थ अलग नहीं, वहाँ दो. चुनाव फ़ोन में याद: app.js applyAr(). नित्य पाठ (हरिरस, देवियांण) अलग याद रखता है और छिपा खुलता है"""
    # v142: खाने वाली ऐप जैसे सरकने वाले छोटे स्विच: चालू = हरा. "b" = अर्थ, "1" = शब्द और प्रसंग भी
    S = lambda k, t: f'<button type="button" role="switch" data-arth="{k}" aria-checked="{"false" if nitya else "true"}"><i class="sw"></i>{t}</button>'
    return f'<div class="arp" role="group" aria-label="अर्थ दिखाएँ या छिपाएँ"{" data-nitya" if nitya else ""}{x}>' + (S("b", "अर्थ") + S("1", "शब्द व कथा") if teen else S("1", "अर्थ")) + '</div>'


def lipi():
    """v178: गुजराती रचना — तीन स्विच: ગુજરાતી (मूल), देवनागरी (वही शब्द), हिंदी अर्थ. कम से कम एक लिपि हमेशा चालू; याद app.js applyLipi()"""
    B = lambda k, t, on, l="": f'<button type="button" role="switch" data-lpk="{k}" aria-checked="{"true" if on else "false"}"{l}><i class="sw"></i>{t}</button>'
    return '<div class="lpp noprint" role="group" aria-label="कौन-सी लिपि दिखे">' + B("g", "ગુજરાતી", False, ' lang="gu"') + B("d", "देवनागरी", True) + '</div>'
