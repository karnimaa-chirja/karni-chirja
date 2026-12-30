#!/usr/bin/env python3
"""v176: विक्रम जी की दी डिज़ाइन पैक (पोथीघर में भी) की दो चादरों से साफ़ कटे टुकड़े, पीछे का काग़ज़ हटाकर.
  python3 tools/roop.py <.../01_Original_Images> → assets/img/roop/*.webp
(माँ का झरोखा चित्र नहीं, रेखा में है: tools/jharokha_rekha.py) dwar-* = साहित्य के पाँच दरवाज़े · dhora = फ़ुटर का धोरा और गढ़"""
import sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image
O = Path(__file__).resolve().parent.parent / "assets/img/roop"


def kato(im, box, beech=None, d=5, z=2):
    """box काटो; किनारों से (और beech हो तो बीच से भी) काग़ज़ का रंग बहकर हटे: सोने की रेखा पर रुकता है. किनारा नरम"""
    a = np.array(im.crop(box).convert("RGB")); a = cv2.resize(a, None, fx=z, fy=z, interpolation=cv2.INTER_LANCZOS4); h, w = a.shape[:2]; b = cv2.bilateralFilter(a, 7, 24, 5); M = np.zeros((h + 2, w + 2), np.uint8)
    bij = [(x, y) for x in range(0, w, 6) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 6) for x in (0, w - 1)]
    bij = [p for p in bij if b[p[1], p[0]].min() > 175] + [(int(x * w), int(y * h)) for x, y in beech or ()]
    for p in bij:
        if not M[p[1] + 1, p[0] + 1]: cv2.floodFill(b.copy(), M, p, 0, (d,) * 3, (d,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
    m = M[1:-1, 1:-1]; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); m = cv2.dilate(m, np.ones((3, 3), np.uint8)); al = 255 - cv2.GaussianBlur(m, (0, 0), 1.1)
    return Image.fromarray(np.dstack([a, al]))


def rakho(i, n, w, q=62):
    i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); O.mkdir(parents=True, exist_ok=True); i.save(O / f"{n}.webp", quality=q, method=6, alpha_quality=80); print(n, i.size, (O / f"{n}.webp").stat().st_size)


if __name__ == "__main__":
    P = Path(sys.argv[1]); A = Image.open(P / "a_detailed_graphic_design_asset_sheet_in_a_warm_ma.png").convert("RGB"); B = Image.open(P / "a_detailed_ornate_ui_design_asset_sheet_in_high_re.png").convert("RGB")
    for n, x in (("lal", (16, 868, 174, 1063)), ("hara", (184, 868, 341, 1063)), ("kesar", (351, 868, 505, 1063)), ("ped", (514, 868, 665, 1063)), ("neel", (676, 868, 824, 1063))):
        i = kato(B, x); c = i.getchannel("A").point(lambda v: 255 * (v > 90)).getbbox(); rakho(i.crop(c).resize((600, 760), Image.LANCZOS), "dwar-" + n, 270, 56)  # पाँचों एक नाप के
    d = np.array(A.crop((0, 1402, 1024, 1516))).astype(np.float32); h, w = d.shape[:2]; hsv = cv2.cvtColor(d.astype(np.uint8), cv2.COLOR_RGB2HSV)  # आसमान आर-पार: काग़ज़ जैसा उजला-फीका हिस्सा
    al = np.clip((cv2.GaussianBlur(hsv[..., 1].astype(np.float32), (0, 0), .8) - 62) / 34, 0, 1); al[:34, :840] = 0
    rakho(Image.fromarray(np.dstack([d, al * 255]).astype(np.uint8)), "dhora", 860, 44)


def jharokha_lal():
    """v179: भंडार का लाल झरोखा (jharokha-26): भीतर पारदर्शी ताकि माँ की असली फ़ोटो दिखे; घंटियाँ हटाई हुईं (विक्रम जी को पसंद नहीं)"""
    from collections import deque
    from PIL import ImageFilter
    R = O.parent.parent.parent / "saamagri/chitr"; im = Image.open(R / "jharokha-26.webp").convert("RGBA"); W, H = im.size; px = im.load(); q = deque([(W // 2, H // 2)]); seen = set(q); chhed = Image.new("L", (W, H), 0)
    while q:
        x, y = q.popleft(); r, g, b, a = px[x, y]; m = max(r, g, b)
        if a and not (m > 118 and (m - min(r, g, b)) / m < .5): continue
        chhed.putpixel((x, y), 255)
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if W * .17 < n[0] < W * .83 and H * .2 < n[1] < H * .9 and n not in seen: seen.add(n); q.append(n)
    chhed = chhed.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.7)); a = np.array(im); a[..., 3] = np.minimum(a[..., 3], 255 - np.array(chhed))
    a[96:128, :19, 3] = 0; a[96:128, W - 19:, 3] = 0; a[128:192, :30, 3] = 0; a[128:192, W - 30:, 3] = 0
    Image.fromarray(a).save(O / "jharokha-lal.webp", quality=80, method=6); print("jharokha-lal", (O / "jharokha-lal.webp").stat().st_size)
