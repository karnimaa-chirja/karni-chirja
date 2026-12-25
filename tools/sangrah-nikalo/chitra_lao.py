"""v73 — संग्रह के चित्र: Word फ़ाइल या मूल फ़ोल्डर (जो बड़ा हो) से assets/kosh/*.webp, और उनकी सूची assets/kosh/chitra.json.

  python3 -I tools/sangrah-nikalo/chitra_lao.py <खुली हुई ZIP का फ़ोल्डर> <dhako.json>

paath_lao.py के बाद चलाएँ (वह <फ़ोल्डर>/../chitra.json में लिखता है कि कौन-सा चित्र चाहिए).
dhako.json (repo के बाहर): {md5: [[x0,y0,x1,y1], …]} — जहाँ किसी का फ़ोन नंबर, ईमेल या घर का पता छपा है, वह जगह आस-पास के रंग से भर जाती है."""
import collections, glob, hashlib, io, json, os, re, sys, zipfile
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageOps
REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "assets/kosh"
BADA = 1100  # पेज पर: लंबी तरफ़ ज़्यादा से ज़्यादा इतने px
MOOL = 2600  # मूल इससे 10% से ज़्यादा बड़ा हो तो पूरे नाप का रूप भी (-b.webp): सिर्फ़ चित्र छूने पर उतरता है


def padho(b):
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(b)))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im); im = bg
    icc = im.info.get("icc_profile")
    if icc:
        from PIL import ImageCms
        try: im = ImageCms.profileToProfile(im.convert("RGB"), ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"), outputMode="RGB")
        except Exception: pass
    return im.convert("RGB")


def ek(a):
    h, src, box = a
    b = zipfile.ZipFile(src[0]).read(src[1]) if len(src) > 1 else open(src[0], "rb").read(); im = padho(b)
    if box:
        g = np.array(im)[:, :, ::-1].copy(); m = np.zeros(g.shape[:2], np.uint8); H, W = m.shape
        for x0, y0, x1, y1 in box:
            x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(H, int(y1)); m[y0:y1, x0:x1] = 255
            bd = np.concatenate([g[max(0, y0 - 3):y0, x0:x1].reshape(-1, 3), g[y1:y1 + 3, x0:x1].reshape(-1, 3)])
            if len(bd): g[y0:y1, x0:x1] = np.median(bd, 0)
        im = Image.fromarray(cv2.inpaint(g, m, 3, cv2.INPAINT_TELEA)[:, :, ::-1])
    b = []
    if max(im.size) > BADA * 1.1: z = im.copy(); z.thumbnail((MOOL, MOOL), Image.LANCZOS); b = [f"{h[:10]}-b.webp"]; z.save(OUT / b[0], "WEBP", quality=76, method=6)
    im.thumbnail((BADA, BADA), Image.LANCZOS); f = OUT / f"{h[:10]}.webp"; im.save(f, "WEBP", quality=76, method=6); return h, [f.name, *im.size, *b]


def main(root, dhako):
    root = Path(root).resolve(); N = json.loads((root.parent / "chitra.json").read_text(encoding="utf-8"))["चाहिए"]; D = json.loads(Path(dhako).read_text()); OUT.mkdir(parents=True, exist_ok=True)
    O = collections.defaultdict(list)
    for f in glob.glob(str(root / "12_IMAGES_AND_MEDIA/Original_Images/**/*"), recursive=True):
        if os.path.isfile(f): O[re.sub(r"-\d+x\d+$", "", Path(f).stem)].append(f)
    J = []; bada = 0
    for h, v in N.items():
        s = [str(root / v["f"][0]), v["f"][1]] if len(v["f"]) > 1 else v["f"]
        if len(s) > 1 and h not in D:  # मूल फ़ोल्डर में इसी का बड़ा रूप हो तो वह
            w = Image.open(io.BytesIO(zipfile.ZipFile(s[0]).read(s[1]))).size; best = None
            for q in O.get(re.sub(r"(-\d+x\d+)?(\.\w{3,4})?$", "", v["k"][0][1]), []):
                z = Image.open(q).size
                if z[0] > w[0] * 1.15 and abs(z[0] / z[1] - w[0] / w[1]) < .04 * w[0] / w[1]: best = q
            if best: s = [best]; bada += 1
        J.append((h, s, D.get(h)))
    with Pool(2) as P: R = dict(P.imap_unordered(ek, J, 8))
    for f in OUT.glob("*.webp"):
        if f.name not in {n for r in R.values() for n in (r[0], *r[3:])}: f.unlink()
    (OUT / "chitra.json").write_text(json.dumps(dict(sorted(R.items())), separators=(",", ":")), encoding="utf-8")
    print(len(R), "चित्र,", round(sum(f.stat().st_size for f in OUT.glob("*.webp")) / 1e6, 1), "MB; मूल फ़ोल्डर से बड़े", bada, "; ढके", len(D))
    assert set(D) <= set(R), set(D) - set(R)


if __name__ == "__main__": main(*sys.argv[1:])
