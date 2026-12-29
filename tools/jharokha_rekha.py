#!/usr/bin/env python3
"""v176: माँ का झरोखा और चिह्नों का कमल-घेरा, रेखा (SVG) में: कोई चित्र नहीं, हर फ़ोन पर बिलकुल साफ़, 2-3 KB.
  python3 tools/jharokha_rekha.py → assets/img/roop/jharokha.svg, kamal-ghera.svg
झरोखा = बंगला छज्जा, तीन कलश, नौ कटाव वाली मेहराब, पतले खंभे, कमल की पीठिका. घंटी नहीं (विक्रम जी, 29-12-2026, 22:14)। बीच आर-पार: माँ की फ़ोटो पीछे से दिखे"""
from math import cos, sin, pi, hypot
from pathlib import Path
O = Path(__file__).resolve().parent.parent / "assets/img/roop"
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
p = lambda x, y: f"{f(x)} {f(y)}"


def mehrab(l, r, sy, top, foot, n=4, d=0.0):
    """नुकीली कटावदार मेहराब: दोनों ओर n कटाव, बीच में एक नोक. d = भीतर/बाहर खिसकाना"""
    l, r, top, foot = l - d, r + d, top - d * 1.5, foot
    m = (l + r) / 2; w = m - l; h = sy - top
    q = []
    for i in range(n + 1):  # एक ओर का ढाँचा: खंभे के सिर से नोक तक
        t = i / n; a = t * pi / 2
        q.append((l + w * (1 - cos(a)) , sy - h * (sin(a) * .8 + .2 * t ** 3)))
    s = f"M{p(l, foot)}V{f(sy)}"
    nok = lambda a, b, u: f"C{p(a[0] + u * w * .02, a[1] - h * .2)} {p(b[0] - u * w * .1, b[1] + h * .07)} {p(*b)}"
    for a, b in zip(q[:-1], q[1:-1]):
        c = hypot(b[0] - a[0], b[1] - a[1]); s += f"A{f(c * .53)} {f(c * .53)} 0 0 1 {p(*b)}"
    s += nok(q[-2], (m, top - 7), 1); q2 = [(2 * m - x, y) for x, y in q[::-1]]
    x, y = q2[1]; s += f"C{p(m + w * .1, top - 7 + h * .07)} {p(x - w * .02, y - h * .2)} {p(x, y)}"
    for a, b in zip(q2[1:], q2[2:]):
        c = hypot(b[0] - a[0], b[1] - a[1]); s += f"A{f(c * .53)} {f(c * .53)} 0 0 1 {p(*b)}"
    return s + f"V{f(foot)}"


def phool(x, y, r, n=8):
    s = ""
    for i in range(n):
        a = 2 * pi * i / n; b = pi / n * .95
        s += f"M{p(x, y)}Q{p(x + r * .75 * cos(a - b), y + r * .75 * sin(a - b))} {p(x + r * cos(a), y + r * sin(a))}Q{p(x + r * .75 * cos(a + b), y + r * .75 * sin(a + b))} {p(x, y)}"
    return s


def patta(x, y, a, L, k=.32):
    """बेल का एक पत्ता"""
    c, s = cos(a), sin(a); P = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
    return f"M{p(x, y)}Q{p(*P(L * .4, -L * k))} {p(*P(L, 0))}Q{p(*P(L * .5, L * k))} {p(x, y)}"


def kalash(x, y, k):
    P = lambda a, b: p(x + a * k, y + b * k)
    return f"M{P(-5, 0)}H{f(x + 5 * k)}L{P(3, -3)}C{P(9, -6)} {P(7, -13)} {P(2, -14)}L{P(3.5, -16.500)}H{f(x - 3.5 * k)}L{P(-2, -14)}C{P(-7, -13)} {P(-9, -6)} {P(-3, -3)}ZM{P(0, -26)}Q{P(4.5, -20)} {P(0, -16.500)}Q{P(-4.5, -20)} {P(0, -26)}Z"


def jharokha():
    L, R, T, B = 20, 220, 66, 270
    khula = mehrab(42, 198, 140, 80, B)
    panel = f"M{L} {T}H{R}V{B}H198" + khula.replace("M42 270", "M42 270", 1)
    panel = f"M{L} {T}H{R}V{B}H{L}ZM42 {B}" + khula[len("M42 270"):] + "Z"
    # बेल: बाएँ कोने में कमल, उससे दो घुमाव
    bel = "M52 96C46 118 50 128 45 142M66 86C76 86 84 78 98 74M56 108C62 112 62 120 57 122M72 89C78 94 86 92 87 87"
    pat = "".join(patta(*q) for q in ((49, 118, 2.6, 11), (48, 126, .5, 9), (76, 87, -1.1, 11), (88, 80, -.6, 10), (98, 74, -.1, 12), (45, 142, 1.7, 12), (57, 122, 2.4, 7), (87, 87, -1.7, 7)))
    chhajja = "M3 72C14 40 66 24 120 24S226 40 237 72L227 74C214 50 166 37 120 37S26 50 13 74Z"
    neeche = "M13 74C26 50 74 36 120 36S214 50 227 74Z"
    # छज्जे के नीचे जाली
    jali = ""
    for i in range(-3, 24):
        for d in (1, -1):
            q = [(x, y) for k in range(41) for x, y in [(12 + i * 10 + d * k, 25 + k)] if abs(x - 120) > 17 and y < 65 and (abs(x - 120) / 103) ** 2.3 + ((75 - y) / 37) ** 2.3 < 1]
            if len(q) > 3: jali += f"M{p(*q[0])}L{p(*q[-1])}"
    pan = "".join(f"M{f(x)} 288q-3.200-9 5-12q8.200 3 5 12z" for x in [14 + i * 10.6 for i in range(20)])
    khamba = lambda x: (f'<path d="M{x} 92h14v164h-14z" fill="url(#k)"/><path d="M{x - 2} 84h18l-3 8h-12zM{x - 1} 150h16v3h-16zM{x - 1} 200h16v3h-16zM{x - 3} 262h20v8h-20zM{x - 1} 256h16l2 6h-20z" fill="url(#g)"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 300"><defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="#FFF0B5"/><stop offset=".35" stop-color="#E2AE48"/><stop offset=".62" stop-color="#A66C1B"/><stop offset=".8" stop-color="#EFCB72"/><stop offset="1" stop-color="#8F5A14"/></linearGradient><linearGradient id="k"><stop stop-color="#8F5A14"/><stop offset=".3" stop-color="#FBE3A0"/><stop offset=".55" stop-color="#DDA743"/><stop offset="1" stop-color="#7E4C10"/></linearGradient><linearGradient id="e" x2="0" y2="1"><stop stop-color="#94241A"/><stop offset=".5" stop-color="#6E140D"/><stop offset="1" stop-color="#4C0B07"/></linearGradient></defs>
<path d="{neeche}" fill="#3F0905"/><path d="{jali}" fill="none" stroke="#C98F34" stroke-width="1.100"/><path d="{phool(120, 58, 15, 12)}" fill="#F0C96B"/><circle cx="120" cy="58" r="4" fill="#7A170F"/><path d="M20 66H220" stroke="url(#k)" stroke-width="3"/><path d="{panel}" fill="url(#e)" fill-rule="evenodd"/>
<g id="b"><path d="{bel}" fill="none" stroke="#D9A441" stroke-width="1.600" stroke-linecap="round"/><path d="{phool(54, 86, 13)}{pat}" fill="#F0C96B"/><circle cx="54" cy="86" r="3" fill="#7A170F"/></g><use href="#b" transform="matrix(-1 0 0 1 240 0)"/>
<path d="{khula}" fill="none" stroke="#3F0905" stroke-width="7"/><path d="{khula}" fill="none" stroke="url(#k)" stroke-width="4.500"/><path d="{khula}" fill="none" stroke="#FFF3C4" stroke-width="1"/>
{khamba(22)}{khamba(204)}
<path d="{chhajja}" fill="url(#g)"/><path d="{kalash(120, 26, 1.0)}{kalash(52, 37.5, .7)}{kalash(188, 37.5, .7)}" fill="#D9A03C"/><path d="M9 70C22 45 70 30.500 120 30.500S218 45 231 70" fill="none" stroke="#7A170F" stroke-width="1.500" stroke-dasharray="3 4"/>
<path d="M12 270h216v5H12zM4 289h232v8H4z" fill="url(#g)"/><path d="M10 275h220v14H10z" fill="#6E140D"/><path d="{pan}" fill="#E9BE5C"/></svg>'''


def ghera():
    """चिह्नों का घेरा: सोलह पंखुड़ी का कमल, भीतर दो रेखा"""
    s = "".join(f'<use href="#p" transform="rotate({i * 22.5} 50 50)"/>' for i in range(1, 16))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><linearGradient id="g" x2="1" y2="1"><stop stop-color="#FCE6A4"/><stop offset=".5" stop-color="#D59C3A"/><stop offset="1" stop-color="#8F5A14"/></linearGradient><radialGradient id="e" cy=".35"><stop stop-color="#A32C1F"/><stop offset="1" stop-color="#5E110B"/></radialGradient></defs><circle cx="50" cy="50" r="43" fill="#8F5A14"/><path id="p" d="M41 13Q41 4 50 1Q59 4 59 13L50 20Z" fill="url(#g)" stroke="#7A4A10" stroke-width=".8"/>{s}<circle cx="50" cy="50" r="38" fill="url(#g)"/><circle cx="50" cy="50" r="35.500" fill="url(#e)"/><circle cx="50" cy="50" r="32.500" fill="none" stroke="#E9BE5C" stroke-width=".8" opacity=".75"/></svg>'''


if __name__ == "__main__":
    import re
    O.mkdir(parents=True, exist_ok=True)
    for n, s in (("jharokha", jharokha()), ("kamal-ghera", ghera())):
        s = re.sub(r"(\.\d*?[1-9])0+(?=\D)", r"\1", s).replace("\n", ""); (O / f"{n}.svg").write_text(s); print(n, len(s))
