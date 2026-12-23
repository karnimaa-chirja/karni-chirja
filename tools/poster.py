"""Temple QR poster (A4 PDF).  Usage: python3 tools/poster.py [SITE_URL]"""
import io, base64, json, sys
from pathlib import Path
import qrcode
from weasyprint import HTML, CSS
ROOT = Path(__file__).resolve().parent.parent
N = len(json.load(open(ROOT / "data/chirja.json", encoding="utf-8")))
SITE = (sys.argv[1] if len(sys.argv) > 1 else "https://karni-chirja.web.app").rstrip("/")
q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=20, border=4)
q.add_data(SITE + "/?src=poster"); q.make()
buf = io.BytesIO(); q.make_image(fill_color="black", back_color="white").save(buf, "PNG")
img = base64.b64encode(buf.getvalue()).decode()
f, fb = (ROOT / "fonts/m.ttf").as_uri(), (ROOT / "fonts/mb.ttf").as_uri()
html = f"""<html lang="hi"><body><div class="p">
<p class="jai">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</p>
<h1>जय करणी माँ।<br>चिरजा गाओ, फ़ोन में पढ़ो</h1>
<p class="how">📷 कैमरा खोलो, स्कैन करो</p>
<div class="qr"><img src="data:image/png;base64,{img}"></div>
<p class="url">{SITE.replace('https://','')}</p>
<p class="f">{N} चिरजाएँ · हर चिरजा का नंबर · बड़े अक्षर · मुफ़्त · बिना ऐप</p>
<p class="cr">संकलन एवं सेवा: विक्रम चारण, बाड़मेर (राजस्थान)</p></div></body></html>"""
css = f"""@font-face{{font-family:M;src:url({f})}}@font-face{{font-family:M;src:url({fb});font-weight:700}}
@page{{size:A4;margin:12mm}}body{{font-family:M;margin:0}}
.p{{border:4mm solid #7B1E1E;border-radius:6mm;height:265mm;text-align:center;padding:10mm 8mm;box-sizing:border-box;background:#FFF8E7}}
.jai{{color:#E2711D;font-size:15pt;margin:0}}h1{{color:#7B1E1E;font-size:34pt;line-height:1.3;margin:6mm 0}}
.how{{font-size:20pt;margin:0 0 5mm}}.qr img{{width:115mm;height:115mm}}.url{{font-size:22pt;font-weight:700;margin:3mm 0}}
.f{{font-size:14pt;color:#5a4636}}.cr{{margin-top:8mm;font-size:14pt;font-weight:700;color:#7B1E1E}}"""
out = ROOT / "public/poster.pdf"
HTML(string=html).write_pdf(out, stylesheets=[CSS(string=css)]); print("poster", out.stat().st_size // 1024, "KB")
