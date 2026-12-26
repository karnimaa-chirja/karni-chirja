# जाँच के पन्ने: ऊपर छपी पंक्ति का चित्र, नीचे मेरा उतारा; जो अक्षर मशीन की किसी पढ़त से पक्के नहीं हुए, वे लाल
import sys,os,json,pickle,html,base64,io
sys.path.insert(0,'/home/claude/kaam/v78/uk')
from milao2 import *
from PIL import Image
D='/tmp/claude-tool-results/ac53458b-19b9-5a9e-ac18-79a146e008be/'; O='/home/claude/kaam/v78/uk/patti/'; os.makedirs(O,exist_ok=True)
nm=lambda s: saaf(s.replace('ल़','ळ'))
_c={}
def p2(img):
    if img not in _c:
        f=B+'ocr/'+img+'.p2.json'; _c[img]=json.load(open(f)) if os.path.exists(f) else {}
    return _c[img]
def chinh(T,P):
    """हर अक्षर पक्का है या नहीं; बीच में छूटा हुआ अक्षर दिखे तो उसकी जगह"""
    t=nm(T); ok=[False]*len(t); ins=collections.defaultdict(collections.Counter)
    seema=set(); k=0
    for w in T.split():
        k+=len(nm(w)); seema.add(k)
    for p in P:
        if 'ः' not in t: p=p.replace('ः','')
        m=difflib.SequenceMatcher(None,t,p,autojunk=False)
        for x,y,z in m.get_matching_blocks():
            for i in range(x,x+z): ok[i]=True
        for op,i,j,k,l in m.get_opcodes():
            if op=='insert' and 0<i: ins[i][p[k:l]]+=1
    I=set()
    for i,c in ins.items():
        for q,n in c.items():
            nas='ं' in q or 'ँ' in q
            if n>=2 and (nas or i not in seema): I.add(i)
    return ok,I
def banao(files,kam=0):
    R,A=pickle.load(open(B+'milan.pkl','rb')); S=[]; tot=0
    for f in files:
        G=collections.OrderedDict()
        for u in A[f]: G.setdefault((u['r'] if u['r'] is not None else 'x'+str(id(u))),[]).append(u)
        for r,us in G.items():
            tot+=1; T=' '.join(u['t'] for u in us)
            if isinstance(r,str): S.append((f,us,None,T,None,None)); continue
            t=nm(T); P=[nm(R[r]['t'])]+[nm(x) for x in p2(R[r]['img']).get(str(R[r]['i']),{}).values()]
            ok,ins=chinh(T,P)
            if all(ok) and not ins and '{' not in T: continue
            S.append((f,us,r,T,ok,ins))
    return R,S,tot
def rang(T,ok,ins):
    # T के हर उस अक्षर को जो saaf में बचता है, ok की कड़ी से मिलाओ
    out='';k=0;TT=unicodedata.normalize('NFC',T); i=0; cl=[]
    # अक्षर-समूह (व्यंजन+मात्रा) को साथ रँगो ताकि बनावट न टूटे
    for g in re.findall(r'[^\u0900-\u097f]|(?:[\u0904-\u0939\u0958-\u0961\u0972-\u097f]\u093c?(?:\u094d\u200c?[\u0904-\u0939]\u093c?)*\u094d?[\u093e-\u094c\u0900-\u0903\u0962\u0963]*)|[\u0900-\u097f]',TT):
        n=len(nm(g)); bad=any(not x for x in ok[k:k+n]) if n else False
        car=any((k+z) in ins for z in range(n)) if n else False
        out+=('<i>‸</i>' if car else '')+(f'<b>{html.escape(g)}</b>' if bad else html.escape(g)); k+=n
    return out
def pej(R,S,no,cols=2,per=34):
    H=['<meta charset=utf-8><style>*{margin:0;padding:0;box-sizing:border-box}body{width:1240px;background:#fff;font-family:"Noto Sans Devanagari","Lohit Devanagari",sans-serif;display:flex;gap:8px}.c{width:616px;border-right:1px solid #999}'
       '.r{break-inside:avoid;border-bottom:1px solid #bbb;padding:1px 0 2px;position:relative}.r img{display:block;max-width:612px}.r p{font-size:21px;line-height:27px;white-space:nowrap;overflow:hidden}.r p b{color:#d00000;font-weight:400}.r p i{color:#0033ff;font-style:normal}.r s{position:absolute;right:0;bottom:2px;font:10px sans-serif;color:#06c;text-decoration:none;background:#fff}</style>']
    H.append('<div class=c>')
    for z,(f,us,r,T,ok,ins) in enumerate(S):
        if z==(len(S)+1)//2: H.append('</div><div class=c>')
        lab=f"{us[0]['n']}.{us[0]['j']}"
        if r is None: H.append(f'<div class=r><p>{html.escape(T)}</p><s>{f} {lab} चित्र नहीं</s></div>'); continue
        x0,y0,x1,y1=R[r]['box']; I=_im(R[r]['img'])
        c=I.crop((max(0,x0-6),max(0,y0-5),min(I.width,x1+8),min(I.height,y1+5)))
        b=io.BytesIO(); c.save(b,'JPEG',quality=88); w=min(612,int(c.width*.86))
        H.append(f'<div class=r><img width={w} src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}"><p>{rang(T,ok,ins)}</p><s>{lab}</s></div>')
    p=f'{O}{no}.html'; open(p,'w',encoding='utf-8').write('\n'.join(H)); return p
_i={}
def _im(n):
    if n not in _i:
        if len(_i)>60: _i.clear()
        _i[n]=Image.open(D+n+'.jpg').convert('L')
    return _i[n]
if __name__=='__main__':
    a=sys.argv[1:]; ginti='-n' in a; a=[x for x in a if x!='-n']
    if ginti:
        s=0;tt=0
        for f in a:
            R,S,tot=banao([f]); print(f,'पंक्तियाँ',tot,'देखनी',len(S)); s+=len(S);tt+=tot
        print('कुल',tt,'देखनी',s); sys.exit()
    per=36
    for f in a:
        R,S,tot=banao([f]); P=[pej(R,S[i:i+per],f'{f}-{n:02d}') for n,i in enumerate(range(0,len(S),per),1)]
        print(f,tot,len(S),len(P))
