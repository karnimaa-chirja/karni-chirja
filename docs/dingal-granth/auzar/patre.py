# सब पन्नों की पंक्तियाँ लगातार पत्रों में (हर पत्र में ~34 पंक्ति)
import sys,json,io,base64
from milao import *
fn,pre,per,*ns=sys.argv[1:]; per=int(per); R=panne(fn); O=json.load(open('ocr.json'))
rows=[]
for n in ns:
    im,H,x0,x1=patra(n,R[n],O[n])
    for i,(y0,y1,W) in enumerate(H): rows.append((n if i==0 else '',im,y0,y1,x0,x1,W))
from playwright.sync_api import sync_playwright
f=base64.b64encode(open('f_fontsource-noto-serif-devanagari-6.0.0/package/files/noto-serif-devanagari-devanagari-500-normal.woff2','rb').read()).decode()
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':880,'height':300})
    for s in range(0,len(rows),per):
        out=['<style>'+CSS%f+'body{font-size:22px}</style>']
        for n,im,y0,y1,x0,x1,W in rows[s:s+per]:
            B=io.BytesIO(); im.crop((x0,y0,x1,y1)).save(B,'PNG'); e=0;sp=''
            for x,w,ok in W:
                X=(x-x0) if x is not None else e+6; e=X+12
                sp+=f'<span data-x={X} class={"a" if ok else "b"}>{w}</span>'
            if n: out.append(f'<h3>n{n}</h3>')
            out.append(f'<div class="r"><img src="data:image/png;base64,{base64.b64encode(B.getvalue()).decode()}"><div class=t>{sp}</div></div>')
        open('/tmp/m.html','w').write('<meta charset=utf-8>'+''.join(out)); g.goto('file:///tmp/m.html'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(200)
        g.evaluate('document.querySelectorAll(".t").forEach(t=>{let e=0;[...t.children].forEach(c=>{let x=Math.max(e,+c.dataset.x);c.style.left=x+"px";e=x+c.offsetWidth+7})})')
        hh=g.evaluate('document.body.scrollHeight'); g.set_viewport_size({'width':880,'height':hh}); q=f'{pre}{s//per+1:02d}.png'; g.screenshot(path=q); g.set_viewport_size({'width':880,'height':300})
        im2=Image.open(q).convert('L'); im2.save(q); print(q,im2.size,end=' ')
    b.close()
print(len(rows))
