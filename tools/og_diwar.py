"""v181: लिंक की झलक (WhatsApp का अपने-आप वाला चित्र) की दीवार: लाल-सोने का झरोखा, 1200×630 → assets/og/diwar.png. रूप mandana.darbar का ही; बदलो तो यह फिर चलाओ.
  python3 tools/og_diwar.py"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "tools"))
import mandana
def main():
    from playwright.sync_api import sync_playwright
    d = mandana.darbar(411); c = mandana.chowk("#EBC262")
    f = d.index('<path d="'); e = d.index('fill-rule="evenodd"/>') + 21; kh = d[f + 9:d.index('"', f + 9)]; kh = kh[kh.index("Z") + 1:]; d = d[:f] + d[e:]  # झरोखे की अपनी दीवार हटाकर पूरी चौड़ाई की एक ही दीवार, ताकि जोड़ न दिखे
    h = f'''<style>*{{margin:0}}:root{{--wall:#6E1018}}body{{width:1200px;height:630px;position:relative;overflow:hidden}}body>svg.a{{position:absolute;inset:0}}
    .j{{position:absolute;left:603px;top:0;width:597px;height:630px}}.j svg{{width:100%;height:100%}}.p{{position:absolute;left:0;bottom:0;width:1200px;height:10px;background:linear-gradient(90deg,#7E4F10,#FFF0B8,#D79A34,#FFF0B8,#7E4F10)}}</style>
    <svg class=a width=1200 height=630 viewBox="0 0 1200 630"><defs><radialGradient id="wl" cx=".32" cy="0" r="1"><stop offset="0" stop-color="#A3222A"/><stop offset=".6" stop-color="#6E1018"/><stop offset="1" stop-color="#4C080E"/></radialGradient><mask id="mk"><rect width="1200" height="630" fill="#fff"/><path transform="translate(603 0) scale({597 / 390} {630 / 411})" d="{kh}" fill="#000"/></mask></defs>
    <g mask="url(#mk)"><rect width="1200" height="630" fill="url(#wl)"/><g opacity=".16" transform="translate(-150 250) scale(2.6)">{c[c.index(">") + 1:-6]}</g></g></svg><div class=j>{d}</div><div class=p></div>'''
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport={"width": 1200, "height": 630}); g.set_content(h); g.screenshot(path=str(R / "assets/og/diwar.png"), omit_background=True); b.close()
if __name__ == "__main__": main()
