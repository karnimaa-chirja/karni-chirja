# v116: फ़ोन के चित्र. python3 tools/phone_chitra.py <नाम> "<पता>|<पाठ या y=नंबर>" … → ../kaam/<नाम>.jpg (फ़ोन-आकार, साथ-साथ)
import http.server,functools,threading,sys
from playwright.sync_api import sync_playwright
from PIL import Image
from pathlib import Path
R=Path(__file__).resolve().parent.parent; OUT=str(R/'public'); KAAM=R.parent/'kaam'; KAAM.mkdir(exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=OUT)); threading.Thread(target=srv.serve_forever,daemon=True).start(); B=f'http://127.0.0.1:{srv.server_port}'
I=[]
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1.25,is_mobile=True,has_touch=True,service_workers='block')
    c.route('**/*',lambda r: r.continue_() if r.request.url.startswith(B) else r.abort())
    for i,a in enumerate(sys.argv[2:]):
        u,_,t=a.partition('|'); g=c.new_page(); er=[]; g.on('pageerror',lambda x: er.append(str(x)[:160])); g.goto(B+u); g.wait_for_timeout(600)
        if t.startswith('y='): g.evaluate(f'scrollTo(0,{t[2:]})'); g.wait_for_timeout(250)
        elif t:
            y=g.evaluate("""t=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode())if(n.data.includes(t)&&n.parentElement.getBoundingClientRect().height){const r=n.parentElement.getBoundingClientRect();return r.top+scrollY}return -1}""",t); g.evaluate(f'scrollTo(0,{y}-220)'); g.wait_for_timeout(250)
        f=f'/tmp/s{i}.jpg'; g.screenshot(path=f,type='jpeg',quality=72); I.append(Image.open(f)); print(u,er,'चौड़ाई',g.evaluate('document.documentElement.scrollWidth'),'ऊँचाई',g.evaluate('document.documentElement.scrollHeight')); g.close()
    b.close()
W=sum(i.width for i in I)+24*(len(I)-1); m=Image.new('RGB',(W,max(i.height for i in I)),'white'); x=0
for i in I: m.paste(i,(x,0)); x+=i.width+24
m.save(KAAM/f'{sys.argv[1]}.jpg',quality=78); print(KAAM/f'{sys.argv[1]}.jpg')
