"""v71 — पुरखों की तस्वीरें बड़ी और साफ़. चलाना: python3 -I tools/sangrah-nikalo/tasveer.py <संग्रह का फ़ोल्डर> [id,id…]
संग्रह (ZIP खोलकर) repo से बाहर रहे. यहाँ सिर्फ़ तैयार तस्वीरें आती हैं: assets/purani/<id>.webp, <id>-s.webp (सूची), <id>-chehra.webp (गोल चेहरा).

नियम: मूल का कोई बिंदु नहीं छोड़ते, तस्वीर कभी छोटी नहीं करते. काम सिर्फ़ इतना: बाहर का किनारा काटना, टेढ़ी हो तो सीधी करना,
किताब की छपाई के दाने हटाना (FFT में उनकी चोटियाँ), उजाला-अँधेरा, हल्की धार. चेहरा या कोई चीज़ बनाई/बदली नहीं जाती, रंग नहीं भरे जाते."""
import base64, io, json, os, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]; O = ROOT / "assets/purani"
def box(a, b, c, d): return [(a, b), (c, b), (c, d), (a, d)]
# id: मूल फ़ाइल का नाम (शुरू का हिस्सा) · चारों कोने, ऊपर-बाएँ से घड़ी की दिशा में · कितने गुना ·
#     धुंध=दाने हल्के करने की · बीडब्लू=काली-सफ़ेद · उजाला=(नीचे %, ऊपर %) या हद=(काला, सफ़ेद) · धार · जाली=छपाई के दाने · aur=किसी के पेज की दूसरी तस्वीर (सूची में नहीं) · रंग=काग़ज़ का एक रंग · q · चेहरा=(x, y, चौड़ाई) तस्वीर की चौड़ाई के हिस्से में
T = {
    "krishnasingh": dict(f="KrishnSinghBarhat", c=box(30, 138, 476, 790), x=2.6, bw=1, uj=(.3, 99.7), dh=.5, ch=(.19, 0, .36)),
    "kesari-singh": dict(f="KesriSingh-3", c=[(29, 3), (388, 16), (409, 573), (8, 563)], x=3, dhun=.55, bw=1, uj=(.4, 99.6), dh=.5, jaali=1, ch=(.27, .1, .54)),
    "manik-kanwar": dict(f="Book-Barhat-33", c=box(3, 2, 281, 338), x=4, dhun=.45, bw=1, had=(18, 231), dh=.4, ch=(.31, 0, .5)),
    "kishorsingh": dict(f="KishorSinghBrahaspatya", c=[(23, 15), (491, 23), (478, 621), (16, 611)], x=2.6, dhun=.95, uj=(.4, 99.6), dh=.7, jaali=1, rang=1, ch=(.17, .27, .58)),
    "joravarsingh": dict(f="JoravarSinghBarhat", c=box(0, 0, 600, 799), x=2, bw=1, uj=(.5, 99.5), gm=1.35, dh=.5, clahe=2.2, ch=(.31, 0, .33)),
    "pratapsingh": dict(f="Book-Barhat-37", c=box(7, 9, 192, 249), x=5, dhun=.8, bw=1, had=(20, 240), dh=.4, jaali=1, ch=(.03, 0, .97)),
    "kesari-singh-2": dict(aur=1, f="Book-Barhat-04", c=box(8, 6, 332, 587), x=3.4, dhun=.5, bw=1, uj=(.4, 99.7), dh=.4),
    "kesari-parivar": dict(aur=1, f="KesriSinghBarhatParivar", c=box(3, 1, 388, 296), x=3.6, dhun=.5, bw=1, uj=(.4, 99.6), dh=.4),
    "kesari-maharana": dict(aur=1, f="Book-Barhat-14", c=box(6, 8, 746, 488), x=2.2, dhun=.6, bw=1, uj=(1, 92), dh=.4, jaali=1),
    "kesari-patra": dict(aur=1, f="Book-Barhat-08", c=box(8, 4, 746, 458), x=2.2, dhun=.3, bw=1, had=(40, 214), dh=.3, q=78),
    "rajasthan-kesari": dict(aur=1, f="Book-Barhat-32", c=box(8, 8, 597, 437), x=2.4, dhun=.5, bw=1, uj=(1, 88), dh=.2, q=66),
    "kesari-hath": dict(aur=1, f="Book-Barhat-57", c=box(28, 268, 402, 640), x=2.8, dhun=.45, bw=1, had=(20, 216), dh=.3),
    "ummedram-palhawat": dict(f="UmmedramJiPalawat", c=box(9, 9, 362, 541), x=3, dhun=.45, dh=.4, ch=(.25, .1, .42)),
    "brahmanand": dict(f="Painting-done-by-a-painter", c=[(27, 10), (162, 11), (168, 224), (18, 224)], x=5, dhun=.35, uj=(.3, 99.7), dh=.5, ch=(.33, .33, .36)),
    "bharatdan": dict(f="BharatdanAsiya", c=box(9, 9, 419, 641), x=2.6, dhun=.9, bw=1, uj=(.5, 99.5), dh=.6, jaali=1, ch=(.32, 0, .46)),
    "shyamaldas": dict(f="ShyamalDasJi01", c=box(0, 0, 447, 641), x=2.6, dhun=.4, dh=.4, ch=(.24, .02, .52)),
    "fatehkaran": dict(f="FatehkaranUjjwal", c=[(72, 1), (540, 1), (519, 652), (49, 641)], x=2.4, dhun=.55, uj=(.4, 99.6), gm=1.25, dh=.5, jaali=1, rang=1, ch=(.35, .18, .38)),
    "jugtidan": dict(f="JugtidanDetha", c=box(1, 1, 499, 602), x=2.4, dhun=.6, uj=(.4, 99.6), dh=.5, jaali=1, rang=1, ch=(.32, .13, .38)),
    "balabaksh": dict(f="BalaBaksh", c=[(29, 1), (499, 1), (499, 638), (13, 634)], x=2.4, dhun=.55, uj=(.4, 99.6), gm=1.12, dh=.5, jaali=1, rang=1, ch=(.62, .06, .28)),
    "meghanand": dict(f="MeghanandGadhvi", c=box(4, 8, 449, 522), x=2.6, dhun=.6, uj=(.4, 99.6), dh=.5, jaali=1, ch=(.34, 0, .34)),
    "hinglajdan": dict(f="HinglajdanKaviya1", c=box(6, 6, 453, 647), x=2.6, dhun=.4, uj=(.4, 99.6), dh=.5, rang=1, ch=(.2, .02, .38)),
    "kesari-singh-sonyana": dict(f="xx156a", c=[(67, 16), (437, 15), (438, 620), (70, 620)], x=3, dhun=1.15, uj=(.4, 99.6), dh=.7, jaali=1, rang=1, ch=(.23, .08, .56)),
    "durgadan": dict(f="DurgadanJiKaviraj", c=box(18, 12, 588, 727), x=2, dh=.5, ch=(.37, .11, .21)),
    "shobhawas-tamrapatra": dict(f="Shobhawas-TamrPatr01", c=box(0, 0, 854, 1280), x=1.4, dh=.35),
    # v183: बस्सी के मानावत आसिया परिवार ने WhatsApp पर भेजी (30-12-2026); साफ़ मूल फ़ोटो आए तो यहीं बदलें
    "bassi-tamrapatra": dict(f="IMG-20261230-WA0103", c=box(0, 294, 720, 1250), x=1.6, dh=.35, ch=(.44, .02, .52)),
    "bassi-jhunjhar": dict(aur=1, f="IMG-20261230-WA0105", c=box(0, 163, 493, 840), x=2.4, dhun=.4, dh=.3),
    "avtar-charitra": dict(f="NarharidasBarhat02-AvtarCharit", c=box(0, 0, 400, 886), x=2.6, dhun=.3, dh=.45, q=74),
    "hathi-siropav": dict(f="HathiSaropavTo19Charans", c=box(125, 13, 353, 333), x=4.4, dhun=.7, bw=1, uj=(.5, 99), dh=.5, jaali=1),
    "suryamal-patra": dict(f="SuryamalJi-Hastlikhit-Patra", c=box(34, 38, 398, 912), x=2.8, dhun=.3, dh=.45, q=76),
    "gangaram-pothi": dict(f="GangaramJiBogsa.", c=box(0, 0, 1280, 832), x=1.5, dh=.3),
    "gangaram-pothi-2": dict(aur=1, f="GangaramJiBogsa05", c=box(0, 0, 1200, 511), x=1.5, dh=.3, q=78),
    # v178: कागवाणी भाग 4 (1956) और भाग 3 (1950) से; पूरा पन्ना जैसा छपा है वैसा. s = सूची वाला टुकड़ा (x, y, चौड़ाई, बिंदु में), pura = सूची में भी पूरा चित्र
    "dula-kag": dict(f="bhag-4-kag-bapu", c=box(0, 0, 891, 1284), x=1, s=(135, 190, 630), ch=(.24, .29, .54), q=80),
    "dula-kag-2": dict(aur=1, f="bhag-3-kag-bapu", c=box(0, 0, 1380, 1934), x=.88, s=(70, 110, 1040), q=55),
    "kagvani-4-mukh": dict(aur=1, f="bhag-4-mukhprushth", c=box(0, 0, 891, 1416), x=1, pura=1, q=76),
    "gangaram-pothi-3": dict(aur=1, f="GangaramJiBogsa06", c=box(0, 0, 1200, 458), x=1.5, dh=.3, q=78),
}


def jaali(a, rmin=.17, k=6.0):
    """छपाई की जाली (halftone) के दाने: FFT में सिर्फ़ उनकी चोटियाँ दबाना"""
    h, w = a.shape[:2]; H, W = cv2.getOptimalDFTSize(h), cv2.getOptimalDFTSize(w)
    y = cv2.copyMakeBorder(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32), 0, H - h, 0, W - w, cv2.BORDER_REFLECT)
    S = np.log1p(np.abs(np.fft.fftshift(np.fft.fft2((y - y.mean()) * np.outer(np.hanning(H), np.hanning(W)))))).astype(np.float32)
    med = cv2.blur(cv2.medianBlur(cv2.normalize(S, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8), 31).astype(np.float32), (15, 15)) * (S.max() - S.min()) / 255 + S.min()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); D = cv2.GaussianBlur(S, (0, 0), 1.2) - med; D[np.hypot((xx - W // 2) / W, (yy - H // 2) / H) < rmin] = 0
    M = np.ones((H, W), np.float32); rad = max(6, min(H, W) * .022)
    for _ in range(60):
        _, m, _, (px, py) = cv2.minMaxLoc(D)
        if m < np.log(k): break
        M *= 1 - np.exp(-((xx - px) ** 2 + (yy - py) ** 2) / (2 * (rad * .6) ** 2)); cv2.circle(D, (px, py), int(rad * 1.5), 0, -1)
    M = np.fft.ifftshift(M)
    out = [np.fft.ifft2(np.fft.fft2(cv2.copyMakeBorder(c.astype(np.float32), 0, H - h, 0, W - w, cv2.BORDER_REFLECT)) * M).real[:h, :w] for c in cv2.split(a)]
    return np.clip(cv2.merge(out), 0, 255).astype(np.uint8)


def bana(p, t):
    a = cv2.cvtColor(np.array(ImageOps.exif_transpose(Image.open(p)).convert("RGB")), cv2.COLOR_RGB2BGR); g = lambda z: cv2.cvtColor(z, cv2.COLOR_BGR2GRAY); L = np.arange(256)
    if t.get("jaali"): a = jaali(a)
    if t.get("dhun"): a = cv2.GaussianBlur(a, (0, 0), t["dhun"])
    q = np.float32(t["c"]); n = np.linalg.norm; x = t["x"]
    W, H = round(max(n(q[1] - q[0]), n(q[2] - q[3])) * x), round(max(n(q[3] - q[0]), n(q[2] - q[1])) * x)
    a = cv2.warpPerspective(a, cv2.getPerspectiveTransform(q, np.float32([(0, 0), (W, 0), (W, H), (0, H)])), (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    if t.get("rang"): l = cv2.cvtColor(a, cv2.COLOR_BGR2LAB); l[..., 1:] = cv2.blur(cv2.blur(l[..., 1:], (161, 161)), (161, 161)); a = cv2.cvtColor(l, cv2.COLOR_LAB2BGR)
    if t.get("bw"): a = cv2.merge([g(a)] * 3)
    if t.get("clahe"): z = g(a); a = cv2.merge([cv2.addWeighted(z, .45, cv2.createCLAHE(t["clahe"], (5, 6)).apply(z), .55, 0)] * 3)
    if t.get("had"): lo, hi = t["had"]; a = cv2.LUT(a, np.clip((L - lo) * 242 / (hi - lo) + 8, 0, 255).astype(np.uint8))
    elif t.get("uj"):
        lo, hi = np.percentile(g(a)[::3, ::3], t["uj"]); lo, hi = min(lo, 60), max(hi, 190)
        a = cv2.LUT(a, np.clip(np.clip((L - lo) / (hi - lo), 0, None) ** t.get("gm", 1) * 236 + 10, 0, 255).astype(np.uint8))
    if t.get("dh"): a = cv2.addWeighted(a, 1 + t["dh"], cv2.GaussianBlur(a, (0, 0), max(1.2, x * .75)), -t["dh"], 0)
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))


if __name__ == "__main__":
    A = Path(sys.argv[1]); chun = sys.argv[2].split(",") if len(sys.argv) > 2 else list(T); F = [p for p in sorted(A.rglob("*")) if p.suffix.lower() in (".jpg", ".jpeg", ".png")]
    O.mkdir(parents=True, exist_ok=True); NP = O / "naap.json"; N = json.loads(NP.read_text(encoding="utf-8")) if NP.exists() else {}
    for k in chun:
        t = T[k]; p = max((p for p in F if p.name.startswith(t["f"])), key=lambda p: Image.open(p).width); im = bana(p, t); m = Image.open(p).size
        im.save(O / f"{k}.webp", quality=t.get("q", 82), method=6)
        w, h = im.size; r = 1.25; cw, chh = (w, round(w * r)) if h >= w * r else (round(h / r), h); x0 = (w - cw) // 2
        if t.get("ch"): x0 = max(0, min(w - cw, round((t["ch"][0] + t["ch"][2] / 2) * w - cw / 2)))
        if t.get("s"): a, b, z = t["s"]; im.crop((a, b, a + z, b + round(z * r))).resize((400, 500), Image.LANCZOS).save(O / f"{k}-s.webp", quality=min(74, t.get("q", 74)), method=6)
        elif t.get("pura"): im.resize((400, round(400 * h / w)), Image.LANCZOS).resize((300, round(300 * h / w)), Image.LANCZOS).save(O / f"{k}-s.webp", quality=58, method=6)
        elif not t.get("aur"): im.crop((x0, 0, x0 + cw, chh)).resize((400, 500), Image.LANCZOS).save(O / f"{k}-s.webp", quality=74, method=6)
        if t.get("ch"): a, b, s = (round(z * w) for z in t["ch"]); im.crop((a, b, a + s, b + s)).resize((240, 240), Image.LANCZOS).save(O / f"{k}-chehra.webp", quality=80, method=6)
        bf = io.BytesIO(); im.resize((14, max(6, round(14 * h / w))), Image.LANCZOS).save(bf, "WEBP", quality=40, method=6)
        N[k] = [w, h, base64.b64encode(bf.getvalue()).decode(), m[0], m[1]]  # बनी नाप · धुंधली झलक (उतरने तक) · मूल नाप
        print(f"{k:24} {m[0]}x{m[1]} → {w}x{h}  {(O / (k + '.webp')).stat().st_size // 1024} KB")
    NP.write_text(json.dumps(N, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
