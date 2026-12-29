"""v159: एक नए आदमी के आने पर Firebase से कितना उतरता है और GitHub वाली प्रति से कितना (gzip, service worker समेत).
python3 tools/firebase_naap.py <public> [दूसरा public]"""
import re,sys,gzip,threading,http.server,mimetypes,json
from pathlib import Path
if len(sys.argv)>2:
    import subprocess
    for d in sys.argv[1:]: print('===',d,flush=True); subprocess.run([sys.executable,__file__,d])
    sys.exit()
from collections import Counter
from playwright.sync_api import sync_playwright
OUT=Path(sys.argv[1]); LOG=[]; Z={}; GH=[]; PB=0
class H(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a):pass
    def do_GET(s):
        p=s.path.split('?')[0]; f=OUT/p.strip('/'); 
        if f.is_dir(): f=f/'index.html'
        if not f.exists(): s.send_response(404);s.send_header('Content-Length','0');s.end_headers();return
        b=f.read_bytes(); dus=s.server.server_port==PB
        if f.name in('app.js','sw.js'): b=b.replace(b'https://karnimaa-chirja.github.io/karni-chirja',f'http://127.0.0.1:{PB}'.encode())
        LOG=GH if dus else globals()['LOG']; t=mimetypes.guess_type(str(f))[0] or 'application/octet-stream'; g=0
        if f.suffix in('.html','.js','.css','.json','.svg','.xml','.txt','.webmanifest'):
            b=gzip.compress(b,6); g=1
        et=f'"{hash(str(f))}"'
        c='no-cache' if f.suffix=='.html' or f.name in('sw.js','version.json') else 'public,max-age=31536000'
        if s.headers.get('If-None-Match')==et: s.send_response(304);s.send_header('ETag',et);s.end_headers();LOG.append((p,200));return
        r=s.headers.get('Range');s.send_response(206 if r else 200)
        if r:
            m=re.match(r'bytes=(\d+)-(\d*)',r);n=len(b);a=int(m[1]);z=int(m[2] or n-1);b=b[a:z+1];s.send_header('Content-Range',f'bytes {a}-{a+len(b)-1}/{n}')
        s.send_header('ETag',et);s.send_header('Access-Control-Allow-Origin','*');s.send_header('Content-Type',t);s.send_header('Cache-Control',c)
        if g:s.send_header('Content-Encoding','gzip')
        s.send_header('Content-Length',str(len(b)));s.end_headers()
        try: s.wfile.write(b); LOG.append((p,len(b)+250))
        except Exception: pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=sv.serve_forever,daemon=True).start();B=f'http://127.0.0.1:{sv.server_port}'
s2=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);PB=s2.server_port;threading.Thread(target=s2.serve_forever,daemon=True).start()
def ginti(n,big=6):
    t=sum(x for _,x in LOG);print(f'{n}: {t/1024:.0f} KB (GitHub से {sum(x for _,x in GH)/1024:.0f}), {len(LOG)} चीज़ें |',' '.join(f'{p}={x//1024}' for p,x in sorted(LOG,key=lambda z:-z[1])[:big]));LOG.clear();GH.clear();return t
with sync_playwright() as p:
    b=p.chromium.launch(args=['--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1','--no-proxy-server'])
    for nm,first in(('मुख्य','/'),('चिरजा','/c/1/'),('कवि','/sahitya/hinglajdan-kaviya/'),('रचना','/kosh/r/12/'),('माँ','/mata/karni/'),('साहित्य','/sahitya/'),('कलाकार','/kalakar/narayandan/'),('★','/special/')):
        c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True)
        g=c.new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.goto(B+first); g.wait_for_timeout(3000); ginti(nm+' पहली बार 3 सेकंड')
        g.wait_for_timeout(16000); ginti('   20 सेकंड तक (फ़ोन में रखना)')
        for i in range(14): g.mouse.wheel(0,900); g.wait_for_timeout(120)
        g.wait_for_timeout(700); ginti('   नीचे तक सरकाने पर')
        g.goto(B+'/c/5/'); g.wait_for_timeout(2000); ginti('   फिर एक चिरजा')
        c.close()
