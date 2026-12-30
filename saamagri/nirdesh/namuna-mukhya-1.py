import re
from collections import deque
from PIL import Image, ImageDraw
R="/home/claude/karni-chirja/"
S=R+"saamagri/chitr/"
# झरोखा: भीतर पारदर्शी, घंटियाँ हटाई
im=Image.open(S+"jharokha-21.webp").convert("RGBA");W,H=im.size;px=im.load()
q=deque([(W//2,H//2)]);seen=set(q);
while q:
    x,y=q.popleft();r,g,b,a=px[x,y]
    if not(r>205 and g>180 and b>135): continue
    px[x,y]=(0,0,0,0)
    for n in((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
        if 0<=n[0]<W and 0<=n[1]<H and n not in seen: seen.add(n);q.append(n)
xs=[p for p in range(W) if px[p,H//2][3]==0 and W*.2<p<W*.8]
for y in range(int(H*.30),int(H*.80)):
    for x in range(W):
        e=.15 if H*.52<y<H*.72 else .125
        if x<W*e or x>W*(1-e): px[x,y]=(0,0,0,0)
m=Image.new("L",(W,H),0)
for a,b in seen:
    if px[a,b][3]==0: m.putpixel((a,b),255)
from PIL import ImageFilter,ImageChops
m=m.filter(ImageFilter.MaxFilter(7)); k=Image.new("RGBA",(W,H));k.putalpha(m);k.save("mk.png")
im.save("jh.png");print(W,H,min(xs),max(xs))
h=open(R+"public/index.html",encoding="utf-8").read()
SP=re.search(r'<svg[^>]*>(?:(?!</svg>).)*<symbol.*?</svg>',h,re.S);SP=SP[0] if SP else ""
ids=set(re.findall(r'id="i-([\w-]+)"',SP));print(sorted(ids))
ic=lambda n:f'<svg class="ic"><use href="#i-{n}"/></svg>'
SW='<svg class="ic" viewBox="0 0 24 24"><path d="M4 3l14 14M20 3L6 17M3 15l6 6M21 15l-6 6M4 20l2-2M20 20l-2-2"/></svg>'
C="file://"+S;P="file://"+R
maa=lambda f,n,c,v:f'<div class="maa"><div class="jh"><i class="pm"><img class="ph" src="{P}assets/img/darshan/{f}"></i><img class="fr" src="jh.png"><b>{n}</b></div><small>{c} चिरजाएँ · {v} वीडियो</small></div>'
sir=lambda t,l="":f'<div class="sir"><i class="bl"></i><h2{(' style="font-size:17px;line-height:25px"' if len(t)>16 else '')}>{t}</h2><i class="bl r"></i></div>'+(f'<a class="sab">{l} ›</a>' if l else "")
dw=lambda n,t,s:f'<div class="dw"><img src="{C}dwar-0{n}.webp"><span>{(SW if s=="sword" else ic(s))}<b>{t}</b></span></div>'
gh=lambda s,t:f'<div class="gh"><span>{ic(s)}</span><b>{t}</b></div>'
vd=lambda n,k,c:f'<div class="vd"><span class="th">{ic("play")}</span><div><b>चिरजा {n}</b><em>{k}</em><small>{ic("mic")} {c} लाख+ बार सुनी</small></div></div>'
po=lambda t,k:f'<div class="po"><b>{t}</b><small>{k}</small></div>'
MN=[("diya","चिरजाएँ","165 Chirja Lyrics"),("temple","देवियाँ","Goddesses"),("mic","गायक","Singers and Videos"),("book","डिंगल साहित्य","Dingal Literature"),("pen","कवि कोश","Poets Directory"),("books","ज्ञान-कोश","Songs, Verses, Articles"),("group","पुरखों की तस्वीरें","22 Rare Old Photos"),("heart","मेरी पसंद","My Playlist")]
html=f'''<!DOCTYPE html><meta charset="utf-8"><style>
@font-face{{font-family:Y;src:url({P}public/fonts/yatra.woff2)}}
*{{box-sizing:border-box;margin:0}}body{{width:390px;background:#f3e2bd;font:15px/1.4 "Noto Sans Devanagari",sans-serif;color:#4a0d12;overflow-x:hidden}}
.ic{{width:1.4em;height:1.4em;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}}
b,h2{{font-family:Y;font-weight:400}}
.hd{{background:#6b0f16 radial-gradient(#8a1a20,#5c0b12);display:flex;align-items:center;padding:9px 10px 5px;color:#ffe6ad}}
.hd span{{flex:0 0 46px;text-align:center;font-size:11px;line-height:1.2}}.hd span .ic{{width:23px;height:23px;display:block;margin:0 auto 2px}}.hd p{{flex:1;text-align:center;font-size:12.5px;line-height:1.45;color:#ffd98a}}
.lp{{display:inline-flex;border:1px solid #e0ac45;border-radius:20px;overflow:hidden;font-size:12px;margin-top:4px}}.lp u{{text-decoration:none;padding:1px 11px;color:#ffe6ad}}.lp u.o{{background:#f0c25c;color:#5c0b12}}
.nm{{background:#5c0b12;text-align:center;color:#ffe0a0;font:28px/1.2 Y;padding:2px 0 8px}}
.dr{{display:block;width:100%;height:84px;object-fit:cover;margin-bottom:-1px}}
.pn{{position:relative;margin:0;padding:20px 12px 20px;background:radial-gradient(120% 90% at 50% 40%,#fff6e0 0,#fbeccb 55%,#efd5a0 100%);border-top:2px solid #c98f2b;box-shadow:inset 0 3px 0 #fbeccb,inset 0 4px 0 #dcae5a}}
.pn::before,.pn::after{{content:"";position:absolute;top:8px;width:34px;height:34px;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 34 34' fill='none' stroke='%23b67a1c' stroke-width='1.4'%3E%3Cpath d='M2 33V8Q2 2 8 2H33M6 26V13Q6 6 13 6H26M10 10q9-1 9 5t-6 4q-3-1-1-4M10 10q-1 9 5 9'/%3E%3C/svg%3E")}}.pn::before{{left:6px}}.pn::after{{right:6px;transform:scaleX(-1)}}
.sir{{display:flex;justify-content:center;align-items:center;gap:4px}}.sir h2{{font-size:20px;line-height:1.25;color:#ffe9b8;padding:9px 46px;white-space:nowrap;background:url({C}patti-16.webp) center/100% 100%;min-width:210px;text-align:center;text-shadow:0 1px 2px #0008}}
.bl{{width:44px;height:26px;background:url({C}rekha-16.webp) left/118px auto no-repeat}}.bl.r{{transform:scaleX(-1)}}
.sab{{display:block;text-align:right;color:#8a1a20;font-size:13.5px;font-weight:700;margin:5px 4px 0}}
.row{{display:flex;gap:10px;margin-top:10px;overflow:hidden}}
.maa{{flex:0 0 212px;text-align:center}}.jh{{position:relative;width:212px;height:152px;margin-top:4px}}.jh .fr{{position:absolute;inset:0;width:100%;height:100%}}.ph{{position:absolute;left:21%;top:17%;width:58%;height:70%;object-fit:cover;object-position:50% 20%}}.pm{{position:absolute;inset:0;-webkit-mask:url(data:image/png;base64,MKB) center/100% 100%;mask:url(data:image/png;base64,MKB) center/100% 100%}}.jh b{{position:absolute;left:25%;right:25%;bottom:1.5%;color:#ffe9b8;font-size:14px;line-height:18px;white-space:nowrap}}.maa small{{font-size:12.5px;color:#6a3a14}}
.hero{{display:block;margin:12px auto 0}}.hero .jh{{width:350px;height:251px;margin:auto}}.hero .jh b{{font-size:21px;line-height:30px}}.hero{{width:350px}}.hero small{{font-size:14px}}
.sc{{position:relative;margin:0;padding:18px 0;background:url({C}drishya-01.webp) bottom/170% auto no-repeat,linear-gradient(#8d3a4c,#e08a50 60%,#c4662f)}}.sk{{position:relative;width:374px;margin:0 auto;padding:58px 68px 48px}}.sk::after{{content:"";position:absolute;inset:40px 0 34px;background:url({P}assets/img/patra/menu-m.webp) top/100% auto repeat-y}}.sk::before{{content:"";position:absolute;inset:0;z-index:1;background:url({P}assets/img/patra/menu-u.webp) top/100% auto no-repeat,url({P}assets/img/patra/menu-n.webp) bottom/100% auto no-repeat}}
.sk div{{position:relative;z-index:2;display:flex;align-items:center;gap:14px;border-bottom:1px solid #8a5a1c66;padding:5px 0}}.sk div:last-child{{border:0}}.sk b{{font-size:20px;line-height:1.25;display:block}}.sk small{{font-size:12px;font-weight:600;color:#6b4413}}
.g3{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:10px}}.dw{{position:relative}}.dw img{{width:100%;display:block}}.dw span{{position:absolute;left:14%;right:14%;top:27%;text-align:center}}.dw .ic{{width:25px;height:25px;color:#7a1218}}.dw b{{display:block;font-size:16px;line-height:1.15}}
.g4{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px 6px;margin-top:14px;text-align:center}}.gh span{{display:grid;place-items:center;width:72px;height:72px;margin:auto;border-radius:50%;background:radial-gradient(#8a1a20,#5c0b12);color:#ffdf95;border:3px solid #d9a441;box-shadow:0 0 0 2px #8a5a14,0 0 0 4px #f0cd7c,0 4px 8px #0004}}.gh .ic{{width:34px;height:34px}}.gh b{{display:block;font-size:15px;line-height:1.2;margin-top:8px}}
.vd{{flex:0 0 312px;display:flex;gap:12px;padding:11px;border-radius:14px;color:#ffe9b8;background:radial-gradient(#8a1a20,#560a10);border:3px solid #d9a441;box-shadow:inset 0 0 0 1px #5c0b12,inset 0 0 0 2px #e8bd62,0 3px 8px #0004}}.th{{flex:0 0 142px;height:84px;border-radius:7px;border:2px solid #e8bd62;background:url({C}drishya-04.webp) center/auto 150px;display:grid;place-items:center}}.th .ic{{width:34px;height:34px;padding:7px;border-radius:50%;background:#4a0d12cc}}.vd b{{font-size:20px}}.vd em{{display:block;font-style:normal;font-size:14px;line-height:1.3}}.vd small{{font-size:12.5px;color:#ffcf73}}
.po{{flex:0 0 168px;height:128px;background:url({C}pothi-47.webp) center/100% 100%;text-align:center;padding:36px 27px 0 32px}}.po b{{display:block;font-size:17px;line-height:1.15}}.po small{{font-size:11.5px;line-height:1.25;display:block;margin-top:3px}}
.ft{{background:linear-gradient(#6b0f16,#4a080d);color:#ffe0a0;text-align:center;padding:14px 10px 0;font-size:14px;border-top:3px solid #d9a441}}.ft h2{{display:inline-block;font-size:21px;padding:7px 40px;background:url({C}patti-16.webp) center/100% 100%;margin:6px}}.ft img{{width:calc(100% + 20px);margin:8px -10px 0;display:block}}
</style>{SP}
<div class="hd"><span>{ic("user")}खाता</span><span>{ic("save")}ऐप सेव</span><p>जय माँ हिंगलाज<br>जय माँ करणी · जय माँ आवड़<br><i class="lp"><u class="o">हिंदी</u><u>ગુજરાતી</u></i></p><span>{ic("search")}खोजें</span><span><font style="font:22px/23px Y;display:block;margin-bottom:2px">अ±</font>अक्षर</span></div>
<div class="nm">करणी माँ की चिरजाएँ</div>
<img class="dr" src="{C}drishya-04.webp" style="object-position:50% 0">
<section class="pn">{sir("माँ का गुणगान","सभी 15")}<div class="hero maa">{maa("karni-1.jpg","श्री करणी माँ",107,"7,095")[17:]}
<div class="row">{maa("aavad-1.jpg","श्री आवड़ माँ",11,883)}{maa("hinglaj-1.jpg","श्री हिंगलाज माँ",2,408)}</div></section>
<section class="sc"><div class="sk">{"".join(f'<div>{ic(i)}<span><b>{t}</b><small>{e}</small></span></div>' for i,t,e in MN)}</div></section>
<section class="pn">{sir("साहित्य के दरवाज़े","सभी विषय")}<div class="g3">{dw(1,"माँ की<br>स्तुतियाँ","diya")}{dw(2,"वीर रस","sword")}{dw(3,"किसान<br>और गाँव","flower")}</div></section>
<section class="pn">{sir("सबसे ज़्यादा सुनी गई","कलाकार")}<div class="row">{vd(9,"कल्याण सिंह पलावत जी","12.2")}{vd(64,"कल्याण सिंह पलावत जी","10.7")}</div></section>
<section class="pn">{sir("आरती, चालीसा और वाणी","सब")}<div class="row">{po("नमस्ते भवानी","महाकवि चंद बरदाई")}{po("शक्ति गुण शतक","सोहनदान जी सिंहढायच")}{po("चालीसा","सोहनदान जी")}</div></section>
<div class="ft">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़<br>संकलन एवं सेवा<br><h2>विक्रम चारण</h2><br>बाड़मेर (राजस्थान)<img src="{C}drishya-01.webp"></div>'''
import base64
html=html.replace("MKB",base64.b64encode(open("mk.png","rb").read()).decode())
open("n.html","w",encoding="utf-8").write(html)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2);g.goto("file:///home/claude/kaam/namuna4/n.html");g.wait_for_timeout(500)
    g.screenshot(path="n.png",full_page=True);b.close()
