"""v69 "झरोखा": गेरू की दीवार पर खड़िया का मांडणा — साइट की अपनी रेखा-चित्र पहचान (सब गणित से बनता है, कोई बाहर की फ़ाइल नहीं).

jharokha()  → मुख्य पेज और माँ के पेज का झरोखा: गेरू की दीवार, बीच में नौ-फाँक मेहराब का खुला हिस्सा (पीछे फ़ोटो), चारों ओर खड़िया की रेखाएँ
chowk()     → गोल/चौकोर चौक (बीच में त्रिशूल) — हल्की छाप
patti()     → किनारे की पट्टी का एक टुकड़ा (CSS में दोहराता है)
mehrab()    → छोटी मेहराब का साँचा (माँ के छोटे चित्र)
पहचान का नियम: माँ = झरोखा, गायक = गोल, ग्रंथ = पोथी का पन्ना, वीडियो = 16:9, ★ = बैंगनी"""
import math, random
from urllib.parse import quote


def _f(x):
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


class Kalam:
    """खड़िया की कलम: हाथ से खींची रेखा जैसी ज़रा-सी थिरकन, हर बार वही"""
    def __init__(self, beej=7, thirak=.35):
        self.r = random.Random(beej); self.t = thirak; self.d = []; self.b = []
    def p(self, x, y, t=None):
        t = self.t if t is None else t
        return _f(x + self.r.uniform(-t, t)) + " " + _f(y + self.r.uniform(-t, t))
    def rekha(self, *P, band=False):
        self.d.append("M" + "L".join(self.p(*q) for q in P) + ("Z" if band else ""))
    def bindu(self, x, y, r=1.2):
        r = _f(r); self.b.append(f"M{_f(x)} {_f(y)}m-{r} 0a{r} {r} 0 1 0 {_f(2 * float(r))} 0a{r} {r} 0 1 0 -{_f(2 * float(r))} 0")
    def gol(self, x, y, r):
        r = _f(r); self.d.append(f"M{_f(x)} {_f(y)}m-{r} 0a{r} {r} 0 1 0 {_f(2 * float(r))} 0a{r} {r} 0 1 0 -{_f(2 * float(r))} 0")
    def patta(self, x, y, a, l, w):  # पंखुड़ी: केंद्र (x,y), कोण a, लंबाई l, चौड़ाई w
        ca, sa = math.cos(a), math.sin(a); q = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
        s, c1, c2, z = q(0, 0), q(l * .45, w), q(l * .45, -w), q(l, 0)
        self.d.append(f"M{self.p(*s, .1)}Q{self.p(*c1)} {self.p(*z)}Q{self.p(*c2)} {self.p(*s, .1)}")
    def phool(self, x, y, r, n=8, r0=0, w=.36, moti=True):
        for i in range(n):
            a = 2 * math.pi * i / n - math.pi / 2; self.patta(x + r0 * math.cos(a), y + r0 * math.sin(a), a, r - r0, r * w)
        if moti: self.bindu(x, y, max(1.4, r * .1))
    def heera(self, x, y, w, h, bhar=3):  # हीरा: अंदर भरत की आड़ी रेखाएँ
        self.rekha((x, y - h), (x + w, y), (x, y + h), (x - w, y), band=True)
        for i in range(1, bhar + 1):
            k = i / (bhar + 1); self.rekha((x - w + w * k, y - h * k), (x + w * k, y + h * (1 - k)))
    def svg(self, w=1.5, kr="var(--khadi,#FFFDF8)"):
        return (f'<path d="{"".join(self.d)}" fill="none" stroke="{kr}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>' if self.d else "") + (f'<path d="{"".join(self.b)}" fill="{kr}"/>' if self.b else "")


def _bez(P, t):
    a, b, c, d = P; u = 1 - t
    return tuple(u ** 3 * a[i] + 3 * u * u * t * b[i] + 3 * u * t * t * c[i] + t ** 3 * d[i] for i in (0, 1))


def _kaman(L, R, S, T, n):
    """मेहराब पर बराबर दूरी के बिंदु: बाएँ पाये से चोटी तक, फिर दाएँ"""
    C, w, h = (L + R) / 2, (R - L) / 2, S - T
    B = [(L, S), (L, S - h * .60), (C - w * .50, T + h * .16), (C, T)]
    Q = [_bez(B, i / 200) for i in range(201)]; ln = [0]
    for i in range(1, 201): ln.append(ln[-1] + math.dist(Q[i], Q[i - 1]))
    P = []
    for k in range(n + 1):
        z = ln[-1] * k / n; i = min(range(201), key=lambda j: abs(ln[j] - z)); P.append(Q[i])
    return P + [(2 * C - x, y) for x, y in reversed(P[:-1])]


def _mehrab_d(L, R, S, T, B, n=5, ub=.56):
    P = _kaman(L, R, S, T, n); d = f"M{_f(L)} {_f(B)}V{_f(S)}"
    for i in range(1, len(P)):
        if ub != .56 or n != 5: pass
        elif i == n: (a, b), (c, t), (p, q) = P[n - 1], P[n], P[n + 1]; d += f"C{_f(a + 3)} {_f(b - 13)} {_f(c - 11)} {_f(t + 3)} {_f(c)} {_f(t - 6)}C{_f(c + 11)} {_f(t + 3)} {_f(p - 3)} {_f(q - 13)} {_f(p)} {_f(q)}"; continue  # v178: चोटी ऊपर को नुकीली (पहले बीच में नीचे लटकती नोक थी)
        elif i == n + 1: continue
        r = math.dist(P[i], P[i - 1]) * ub; d += f"A{_f(r)} {_f(r)} 0 0 1 {_f(P[i][0])} {_f(P[i][1])}"
    return d + f"V{_f(B)}"


JW, JH = 390, 242
JL, JR, JS, JT = 41, 349, 110, 19  # खुला हिस्सा: बायाँ, दायाँ, पाया, चोटी


def _phaank(P, kadam, ub=.56):
    """मेहराब की फाँकों पर बराबर दूरी के बिंदु (मोती पिरोने के लिए)"""
    out, bacha = [], 0
    for p, q in zip(P, P[1:]):
        l = math.dist(p, q); r = l * ub; h = math.sqrt(r * r - l * l / 4); mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        nx, ny = -(q[1] - p[1]) / l, (q[0] - p[0]) / l; cx, cy = mx + nx * h, my + ny * h  # केंद्र खुले हिस्से की ओर
        a0, a1 = math.atan2(p[1] - cy, p[0] - cx), math.atan2(q[1] - cy, q[0] - cx); a1 += 2 * math.pi if a1 < a0 else 0
        L = r * (a1 - a0); z = bacha
        while z < L: out.append((cx + r * math.cos(a0 + z / r), cy + r * math.sin(a0 + z / r))); z += kadam
        bacha = z - L
    return out


def jharokha(JH=330):
    """JH 330 = पेज का झरोखा (v143: ऊँचा, ताकि माँ का मुख और सिर पूरा आए); 242 = शेयर-चित्र वाला"""
    k = Kalam(11, .3)
    # दोहरी रेखा के बीच मोती
    for x, y in _phaank(_kaman(JL - 6.5, JR + 6.5, JS, JT - 6.5, 5), 7.6)[1:]: abs(x - JW / 2) > 30 and k.bindu(x, y, 1)
    for y in range(JS + 7, JH, 8):
        k.bindu(JL - 6.5, y, 1); k.bindu(JR + 6.5, y, 1)
    # दोनों पाये: हीरा और फूल बारी-बारी
    for x in (13.5, JW - 13.5):
        for i, y in enumerate(range(122, JH - 20, 31)):
            if i % 2: k.phool(x, y, 10, 8, 0, .34)
            else: k.heera(x, y, 9, 13)
            k.bindu(x - 9, y + 15.5, 1); k.bindu(x + 9, y + 15.5, 1); k.bindu(x, y + 15.5, 1.3)
    # कंधे: बड़ा फूल, पत्तियाँ, मोती
    for s in (1, -1):
        X = lambda v: v if s == 1 else JW - v
        x, y = X(27), 36
        k.phool(x, y, 19, 8, 4.5, .27, False); k.gol(x, y, 4.2); k.bindu(x, y, 1.6)
        for i in range(16):
            a = 2 * math.pi * i / 16 + math.pi / 16; k.bindu(x + 22.5 * math.cos(a), y + 22.5 * math.sin(a), 1)
        for (u, v, a, l) in ((63, 27, -.28, 21), (63, 27, .42, 14), (63, 27, -1.02, 13), (11, 90, 1.0, 11), (11, 90, 2.1, 11), (11, 90, -1.57, 17)):
            k.patta(X(u), v, a if s == 1 else math.pi - a, l, 4.4)
        k.bindu(X(59), 28, 1.5); k.bindu(X(11), 94, 1.5)
        for u, v in ((92, 16), (101, 13), (110, 10.5)): k.bindu(X(u), v, 1.1)
    khula = _mehrab_d(JL, JR, JS, JT, JH); bahar = _mehrab_d(JL - 13, JR + 13, JS, JT - 13, JH)
    return (f'<svg class="jhs" viewBox="0 0 {JW} {JH}" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0H{JW}V{JH}H0Z{khula}Z" fill="var(--wall)" fill-rule="evenodd"/>'
            f'<path d="{khula}" fill="none" stroke="var(--sona2,#E9C873)" stroke-width="7.5"/><path d="{khula}" fill="none" stroke="var(--sona,#B8862B)" stroke-width="4.6"/><path d="{khula}" fill="none" stroke="var(--khadi)" stroke-width="2"/>'  # v140: सोने की किनारी
            f'<path d="{bahar}" fill="none" stroke="var(--sona2,#E9C873)" stroke-width="1.7"/>'
            f'<g opacity=".9">{k.svg(1.25)}</g></svg>')


OGL, OGR, OGS, OGT = 470, 758, 196, 42  # शेयर-चित्र (800×420) में झरोखे का खुला हिस्सा


def og():
    """WhatsApp वाले शेयर-चित्र की दीवार 800×420: दाएँ खुला झरोखा, बाएँ लिखने की जगह (assets/og/diwar.png इसी से बना — python3 tools/mandana.py og)"""
    k = Kalam(5, .5); W, H = 800, 420
    for x, y in _phaank(_kaman(OGL - 10, OGR + 10, OGS, OGT - 10, 5), 11)[1:]: k.bindu(x, y, 1.6)
    for y in range(OGS + 11, H - 22, 12): k.bindu(OGL - 10, y, 1.6); k.bindu(OGR + 10, y, 1.6)
    for x, y in ((OGL, 42), (OGR, 42)):
        k.phool(x, y, 25, 8, 5.5, .27, False); k.gol(x, y, 5.2); k.bindu(x, y, 2)
        for i in range(16):
            a = 2 * math.pi * i / 16 + math.pi / 16; k.bindu(x + 30 * math.cos(a), y + 30 * math.sin(a), 1.4)
    kh, ba = _mehrab_d(OGL, OGR, OGS, OGT, H), _mehrab_d(OGL - 20, OGR + 20, OGS, OGT - 20, H)
    c = Kalam(9, .5); c.phool(120, 372, 150, 16, 60, .1, False); c.phool(120, 372, 58, 12, 20, .2, False); c.gol(120, 372, 164); c.gol(120, 372, 60)
    pt = patti(); pt = pt[pt.index(">") + 1:-6]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><path d="M0 0H{W}V{H}H0Z{kh}Z" fill="#8C2F1B" fill-rule="evenodd"/><g opacity=".13">{c.svg(2, "#FFFDF8")}</g>'
            f'<path d="{kh}" fill="none" stroke="#FFFDF8" stroke-width="4"/><path d="{ba}" fill="none" stroke="#FFFDF8" stroke-width="2" opacity=".9"/><g opacity=".92">{k.svg(1.8, "#FFFDF8")}</g>'
            f'<path d="M0 {H - 18}H{W}V{H}H0Z" fill="#8C2F1B"/>' + "".join(f'<g transform="translate({i * 80} {H - 16}) scale(1.6667)">{pt}</g>' for i in range(10)) + '</svg>')


def chowk(kr="#FFFDF8", trishul=True):
    k = Kalam(3, .45); c = 100
    for q in (0, 45):
        for r in (68, 60.5):
            k.rekha(*[(c + r * math.cos(math.radians(q + 45 + 90 * i)), c + r * math.sin(math.radians(q + 45 + 90 * i))) for i in range(4)], band=True)
    k.gol(c, c, 29)
    k.phool(c, c, 41, 16, 31, .06, False)
    for i in range(8):  # नोकों पर भरत और पंखुड़ी
        a = math.radians(45 * i); x, y = c + 71 * math.cos(a), c + 71 * math.sin(a)
        k.patta(x, y, a, 21, 8); k.patta(x, y, a, 12, 3.6); k.bindu(c + 96 * math.cos(a), c + 96 * math.sin(a), 1.9)
        a += math.radians(22.5); x, y = c + 57 * math.cos(a), c + 57 * math.sin(a)
        for z in (-.55, 0, .55): k.patta(x, y, a + z, 19 if not z else 14, 4)
        k.bindu(c + 81 * math.cos(a), c + 81 * math.sin(a), 1.5)
    if trishul:
        k.d.append("M100 124V86M100 92C86 92 84 84 87 74M100 92C114 92 116 84 113 74M87 74L84.500 78M87 74L90 77.500M113 74L115.500 78M113 74L110 77.500M100 88C95.500 82 96 77 100 70C104 77 104.500 82 100 88M92 107H108".replace(".500", ".5"))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">{k.svg(1.5, kr)}</svg>'


def patti(kr="#FFFDF8"):
    """48×9: तिकोने शिखर, बीच में मोती"""
    d = "M0 8.2L6 1.6L12 8.2L18 1.6L24 8.2L30 1.6L36 8.2L42 1.6L48 8.2M3.6 8.2L6 5.4L8.4 8.2M15.6 8.2L18 5.4L20.4 8.2M27.6 8.2L30 5.4L32.4 8.2M39.6 8.2L42 5.4L44.4 8.2"
    m = "".join(f"M{x} 2.2m-.9 0a.9 .9 0 1 0 1.8 0a.9 .9 0 1 0 -1.8 0" for x in (12, 24, 36)) + "M0 1.3a.9 .9 0 0 1 0 1.8M48 1.3a.9 .9 0 0 0 0 1.8"
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 9" width="48" height="9"><path d="{d}" fill="none" stroke="{kr}" stroke-width="1.1" stroke-linejoin="round"/><path d="{m}" fill="{kr}"/></svg>'


def mehrab():
    """छोटे चित्र का साँचा 100×112"""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 112" preserveAspectRatio="none"><path d="{_mehrab_d(0, 100, 50, 0, 112, 4)}Z"/></svg>'


def uri(svg):
    return 'url("data:image/svg+xml,' + quote(svg, safe=" =:/,'()-.;") .replace("%22", "'") + '")'


def css():
    """app.css में /*मांडणा*/ की जगह"""
    return (f":root{{--patti:{uri(patti())};--pattig:{uri(patti('#9A3A20'))};--chowk:{uri(chowk())};--mehrab:{uri(mehrab())}}}")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["og"]:  # शेयर-चित्र की दीवार दोबारा बनानी हो तो (Playwright चाहिए); build सिर्फ़ PNG पढ़ता है
        from pathlib import Path; from playwright.sync_api import sync_playwright
        o = Path(__file__).resolve().parent.parent / "assets/og"; o.mkdir(exist_ok=True)
        with sync_playwright() as pw:
            b = pw.chromium.launch(); g = b.new_page(viewport={"width": 800, "height": 420}, device_scale_factor=1.5)
            g.set_content("<style>*{margin:0}svg{display:block;width:800px}</style>" + og()); g.screenshot(path=str(o / "diwar.png"), omit_background=True); b.close()
        print("assets/og/diwar.png", (o / "diwar.png").stat().st_size); sys.exit()
    p = sys.argv[1] if len(sys.argv) > 1 else "/tmp/mandana.html"
    open(p, "w").write(f'''<meta charset=utf-8><style>{css()}:root{{--wall:#8C2F1B;--khadi:#FFFDF8}}body{{margin:0;background:#fff;width:390px}}.j{{position:relative;height:236px;background:#555 url(/tmp/w/j.jpg) center/cover}}.j svg{{position:absolute;inset:0;width:100%;height:100%}}
    .p{{height:9px;background:var(--wall) var(--patti)}}.q{{height:9px;margin:20px 0;background:var(--pattig)}}.c{{height:230px;background:var(--wall) var(--chowk) center/220px no-repeat}}.m{{display:inline-block;width:92px;height:104px;margin:8px;background:url(/tmp/w/j.jpg) center/cover;-webkit-mask:var(--mehrab) center/100% 100%;mask:var(--mehrab) center/100% 100%}}</style>
    <div class=j>{jharokha()}</div><div class=q></div><div class=p></div><div class=c></div><div class=m></div><div class=m></div><div class=m></div>''')
    print(len(jharokha()), len(css()))
