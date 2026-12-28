# गाँव के नाम का मेल: कवि कोश ↔ गाँव निर्देशिका, थोड़े फ़र्क़ से
import json,re,sys,collections,unicodedata,difflib
sys.path.insert(0,'tools'); sys.argv=['x']
import khoj
nf=lambda s: unicodedata.normalize("NFC",s or "").strip()
src=open('tools/sangrah-nikalo/kavi_kosh_lao.py',encoding='utf-8').read()
ns={}
exec('BOLI = '+re.search(r'^BOLI = (.*)$',src,re.M)[1],ns); exec('RAJ = '+re.search(r'^RAJ = (\{.*?\n?.*?\})$',src,re.M|re.S)[1],ns)
BOLI,RAJ=ns['BOLI'],ns['RAJ']
one=lambda w: next(iter(khoj.shabd(w)),"")
O=json.load(open('data/kavi-kosh/kavi.json',encoding='utf-8'))['कवि']
G=[[nf(x) for x in g[:4]] for g in json.load(open('data/kosh/gaon.json',encoding='utf-8'))['गाँव']]
def ed(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,y in enumerate(b,1): q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
        p=q
    return p[-1]
S=re.compile('[ािीुूेैोौंँ्ृ़ः]')
seen=collections.OrderedDict()
for o in O:
    if o.get('गाँव') and not o.get('सूची'): seen.setdefault((o['गाँव'],o.get('राज',''),o.get('शाखा',''),o.get('लिखा','')),[]).append(o)
for (g,rj,sid,lik),L in seen.items():
    jl=RAJ.get(rj.replace(' राज्य',''),'').split(); jl=['सवाई माधोपुर'] if rj.startswith('सवाई') else jl
    b=BOLI.get(sid) or (lik if sid=='aur' else None) or {'kaviya':'कविया','ratnu':'रतनू','sandu':'सांदू','asiya':'आसिया','adha':'आढ़ा','khidiya':'खिड़िया','gadan':'गाडण','dadhwadiya':'दधवाड़िया|धड़वाड़िया|देवल','vansur':'वणसूर','mahiyariya':'महियारिया','detha':'देथा','bogsa':'बोगसा','dewal':'देवल|दधवाड़िया'}.get(sid,'~')
    a=S.sub('',g.replace(' ','')); C=[]
    for i,x in enumerate(G):
        for w in {re.split(r"[,(]",x[0])[0].strip(),*re.findall(r"\(([^)]*)\)",x[0])}:
            d=ed(a,S.sub('',w.replace(' ',''))); shm=bool(re.search(nf(b),x[3])); j=not jl or x[2] in jl
            if (shm and j and d<=1) or (shm and d==0) or (j and d==0): C.append((d,not shm,not j,x[0],x[1],x[2],x[3][:44]))
    C.sort()
    print(f"{g} | {L[0].get('पास','')} | {rj} | {sid} {lik} | {'; '.join(str(o['n'])+' '+o['नाम'] for o in L)[:90]}")
    for c in C[:5]: print('      ',c[0],'शाखा' if not c[1] else '-','राज' if not c[2] else '-',*c[3:],sep=' · ')
