# मिलान-पत्र: छपी पंक्ति के ठीक नीचे मेरा लिखा पाठ, शब्द के नीचे शब्द
import json,sys,re,base64,io,difflib,os
from PIL import Image
P='/home/claude/karni-chirja/docs/dingal-granth/path/'
def panne(fn):
    pg=None;R={}
    for l in open(P+fn,encoding='utf-8'):
        l=l.rstrip('\n')
        if not l: continue
        if l[0]=='@': pg=l[2:]; R.setdefault(pg,[]); continue
        if l[0]=='#': continue
        if l[0]=='=': R[pg].append(('h',l[1:])); continue
        if l[0]=='~': R[pg].append(('h',l[1:]+' —')); continue
        a=l.split('|'); 
        for i,x in enumerate(a[1:]): R[pg].append(('p',x))
        if a[0] not in '+&': R[pg].append(('n','॥'+a[0]+'॥'))
    return R
norm=lambda w: re.sub(r'[।॥|\[\]{}?()0-9०-९—\-.,;:"“”\'‘’]','',w).replace('ऄ','अ')
def sim(a,b):
    a,b=norm(a),norm(b)
    if not a or not b: return 0
    return difflib.SequenceMatcher(None,a,b,autojunk=False).ratio()
def align(T,O):
    n,m=len(T),len(O); g=-0.28
    S=[[0]*(m+1) for _ in range(n+1)]; B=[[0]*(m+1) for _ in range(n+1)]
    for i in range(1,n+1): S[i][0]=i*g; B[i][0]=1
    for j in range(1,m+1): S[0][j]=j*g*0.4; B[0][j]=2
    for i in range(1,n+1):
        for j in range(1,m+1):
            c=[S[i-1][j-1]+sim(T[i-1],O[j-1])*2-0.7,S[i-1][j]+g,S[i][j-1]+g*0.4]
            k=max(range(3),key=lambda q:c[q]); S[i][j]=c[k]; B[i][j]=k
    i,j=n,m; M=[None]*n
    while i or j:
        k=B[i][j]
        if i and j and k==0: M[i-1]=j-1; i-=1;j-=1
        elif i and (k==1 or j==0): i-=1
        else: j-=1
    return M
def patra(n,items,O):
    im=Image.open(f'panna/n{n}.jpg').convert('L')
    T=[w for t,x in items if t!='n' for w in x.split()]
    F=[(li,b) for li,L in enumerate(O) for b in L]
    M=align(T,[b[4] for _,b in F]); rows={}
    last=None
    for i,w in enumerate(T):
        if M[i] is not None: li,b=F[M[i]]; last=(li,b[0],b[2]); rows.setdefault(li,[]).append([b[0],w,1])
        elif last: rows.setdefault(last[0],[]).append([None,w,0])
        else:
            nx=next((F[M[k]] for k in range(i,len(T)) if M[k] is not None),None)
            rows.setdefault(nx[0] if nx else 0,[]).append([None,w,0])
    H=[]
    for li in sorted(rows):
        L=O[li]; y0=min(b[1] for b in L); y1=max(b[1]+b[3] for b in L)
        med=sorted(b[1]+b[3]/2 for b in L)[len(L)//2]; y0=max(int(med-26),y0-4); y1=min(int(med+27),y1+6)
        if y1-y0<30: y0,y1=int(med-22),int(med+24)
        H.append((y0,y1,rows[li]))
    x0=max(0,min((b[0] for li in rows for b in O[li]),default=0)-6); xs=sorted(b[0]+b[2] for li in rows for b in O[li]); x1=min(im.width,xs[-1]+8)
    return im,H,x0,x1
CSS='''@font-face{font-family:D;src:url(data:font/woff2;base64,%s);font-weight:500}body{margin:0;background:#fff;font:500 21px/29px D}.c{display:inline-block;vertical-align:top;margin-right:14px}.r{position:relative;border-bottom:1px solid #9bd}.r img{display:block}.t{position:relative;height:30px;color:#003a9e}.t span{position:absolute;white-space:nowrap;top:0}.b{color:#c00}h3{margin:0;font:bold 15px sans-serif;color:#a00}'''
def html(pages,col):
    f=base64.b64encode(open('f_fontsource-noto-serif-devanagari-6.0.0/package/files/noto-serif-devanagari-devanagari-500-normal.woff2','rb').read()).decode()
    out=['<style>'+CSS%f+'</style><script>function s(){document.querySelectorAll(".t").forEach(t=>{let e=0;[...t.children].forEach(c=>{let x=Math.max(e,+c.dataset.x);c.style.left=x+"px";e=x+c.offsetWidth+7})})}</script><body onload="s()">']
    for n,(im,H,x0,x1) in pages:
        k=(len(H)+col-1)//col
        for c in range(col):
            out.append('<div class=c>'+(f'<h3>n{n} ({c+1})</h3>'))
            for y0,y1,W in H[c*k:(c+1)*k]:
                b=io.BytesIO(); im.crop((x0,y0,x1,y1)).save(b,'PNG'); e=0;sp=''
                for x,w,ok in W:
                    X=(x-x0) if x is not None else e+6; e=X+12
                    sp+=f'<span data-x={X} class={"a" if ok else "b"}>{w}</span>'
                out.append(f'<div class=r style="width:{x1-x0}px"><img src="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"><div class=t>{sp}</div></div>')
            out.append('</div>')
        out.append('<br>')
    return ''.join(out)
if __name__=='__main__':
    fn,name,col,*ns=sys.argv[1:]; R=panne(fn); O=json.load(open('ocr.json'))
    h=html([(n,patra(n,R[n],O[n])) for n in ns],int(col)); open('/tmp/m.html','w').write(h)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(); g=b.new_page(viewport={'width':1500 if int(col)>1 else 920,'height':300}); g.goto('file:///tmp/m.html'); g.wait_for_timeout(300)
        w=g.evaluate('Math.max(...[...document.querySelectorAll(".c")].map(c=>c.getBoundingClientRect().right))'); hh=g.evaluate('document.body.scrollHeight')
        g.set_viewport_size({'width':int(w)+6,'height':hh}); g.screenshot(path=f'{name}.png'); b.close()
    im=Image.open(f'{name}.png').convert('L'); im.save(f'{name}.png'); print(name,im.size)
