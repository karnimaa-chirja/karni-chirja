"""v145: विक्रम जी के दिए स्क्रॉल के चित्रों से तीन टुकड़े (ऊपर का बेलन, दोहरने वाला काग़ज़, नीचे का बेलन), ताकि लंबाई बढ़े तो बेलन न खिंचे.
python3 tools/patra.py <बेलन वाला.png> <सादा पुराना.png> <रेगिस्तान.png> <विक्रम जी.png> → assets/img/patra/*.webp"""
import sys, os
from pathlib import Path
from PIL import Image, ImageOps
O = Path(__file__).resolve().parent.parent / "assets/img/patra"
def rakho(i, n, w, q):
    i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); i.save(O / f"{n}.webp", quality=q, method=6, alpha_quality=70); print(n, i.size, (O / f"{n}.webp").stat().st_size)
def dohra(i, y0, y1):
    """नीचे उसी का उलटा जोड़ो: ऊपर-नीचे सिरे एक जैसे, इसलिए जोड़ नहीं दिखता"""
    a = i.crop((0, y0, i.width, y1)); b = Image.new("RGBA", (a.width, a.height * 2)); b.paste(a, (0, 0)); b.paste(ImageOps.flip(a), (0, a.height)); return b
def halka(i, m, rang=(255, 247, 226)):
    """पढ़ने के लिए काग़ज़ हल्का, किनारे का पुरानापन बना रहे"""
    r = Image.blend(i.convert("RGB"), Image.new("RGB", i.size, rang), m); r.putalpha(i.getchannel("A")); return r
if __name__ == "__main__":
    s, k, d, v = (Image.open(x) for x in sys.argv[1:5]); O.mkdir(parents=True, exist_ok=True)
    bina = s.copy(); bina.paste((0, 0, 0, 0), (0, 178, 131, 620))  # फुँदना अलग
    rakho(bina.crop((0, 28, 1024, 200)), "menu-u", 660, 50); rakho(dohra(bina, 640, 1000), "menu-m", 660, 40); rakho(bina.crop((0, 1362, 1024, 1512)), "menu-n", 660, 50); rakho(s.crop((26, 178, 131, 606)), "menu-f", 80, 62)
    k = halka(k, .34); rakho(k.crop((0, 4, 1024, 176)), "path-u", 760, 58); rakho(dohra(k, 640, 1000), "path-m", 700, 30); rakho(k.crop((0, 1364, 1024, 1530)), "path-n", 760, 58)
    rakho(d.convert("RGB"), "ret", 640, 46); rakho(v.convert("RGB"), "vikram", 560, 74)
