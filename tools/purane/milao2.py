# मेरी उतारी हर पंक्ति ↔ पन्ने की पंक्ति (मशीन की पढ़त + उसी पंक्ति का चित्र)
import glob,re,sys,json,unicodedata,difflib,collections,os,pickle
B='/home/claude/kaam/v78/uk/'
def saaf(s):
    s=unicodedata.normalize('NFC',s); s=s.replace('\u200c','').replace('\u200d','')
    s=re.sub(r'\{[^}]*\}','',s)
    return re.sub(r'[^\u0900-\u0963\u0970-\u097f]','',s)
def dh(s):
    s=unicodedata.normalize('NFD',s); s=re.sub(r'[^\u0904-\u0939\u0958-\u0961]','',s)
    for a,b in(('ब','व'),('ष','प'),('ळ','ल'),('ख','रव')): s=s.replace(a,b)
    return s
def rows():
    R=[]
    for t in sorted(glob.glob(B+'ocr/n*.tsv'),key=lambda x:int(re.search(r'/n(\d+)\.tsv',x)[1])):
        img=os.path.basename(t)[:-4]; L=collections.OrderedDict()
        for ln in open(t,encoding='utf-8').read().split('\n')[1:]:
            c=ln.split('\t')
            if len(c)<12: continue
            k=(c[2],c[3],c[4]); x,y,w,h=map(int,c[6:10])
            if c[0]=='4': L[k]=[x,y,x+w,y+h,'']
            elif c[0]=='5' and k in L: L[k][4]+=(' ' if L[k][4] else '')+c[11]
        for i,(k,v) in enumerate(L.items()):
            d=dh(v[4])
            if len(d)>=4: R.append(dict(img=img,i=i,box=[z//2 for z in v[:4]],t=v[4],d=d))
    return R
def tukde(f):
    U=[];ch='';pg=''
    for ln in open(B+f+'.txt',encoding='utf-8'):
        ln=ln.rstrip('\n')
        if not ln or ln[0] in '#;=': continue
        if ln[0]=='~': ch=ln[1:]; continue
        if ln[0]=='@': pg=ln[1:]; continue
        n,*P=ln.split('|')
        for j,p in enumerate(P,1):
            if p.startswith('^') or not saaf(p): continue
            C=[c for c in re.split(r'(?<=[,;])\s*',p) if saaf(c)]
            # छोटे टुकड़े साथ जोड़ो
            D=[]
            for c in C:
                if D and (len(dh(c))<5 or len(dh(D[-1]))<5): D[-1]+=' '+c
                else: D.append(c)
            for k,c in enumerate(D): U.append(dict(f=f,ch=ch,n=n,j=j,k=k,pg=pg,t=c,d=dh(c)))
    return U
def milao(U,R,GI):
    prev=None
    for u in U:
        g=[u['d'][i:i+3] for i in range(len(u['d'])-2)] or [u['d']]
        cnt=collections.Counter()
        for x in g:
            for r in GI.get(x,()): cnt[r]+=1
        best=None
        q=re.match(r'n(\d+)',u['pg'] or ''); q=int(q[1]) if q else None
        for r,c in cnt.most_common(60):
            if q and not (q<=int(R[r]['img'][1:])<=q+2): continue
            m=difflib.SequenceMatcher(None,u['d'],R[r]['d'],autojunk=False)
            s=sum(b.size for b in m.get_matching_blocks() if b.size>1 or len(u['d'])<8)/max(1,len(u['d']))
            if prev is not None and R[r]['img']==R[prev]['img']:
                s+=.12+(.06 if 0<=R[r]['i']-R[prev]['i']<=2 else 0)
            if best is None or s>best[0]: best=(s,r)
        u['r'],u['s']=(best[1],best[0]) if best and best[0]>.42 else (None,0)
        if u['r'] is not None: prev=u['r']
    return U
if __name__=='__main__':
    R=rows(); GI=collections.defaultdict(set)
    for i,r in enumerate(R):
        for k in range(len(r['d'])-2): GI[r['d'][k:k+3]].add(i)
    print('पंक्तियाँ',len(R))
    A={}
    for f in sys.argv[1:]:
        U=milao(tukde(f),R,GI); A[f]=U
        # एक पन्ने-पंक्ति के सब टुकड़े साथ
        G=collections.OrderedDict()
        for u in U: G.setdefault((u['r'] if u['r'] is not None else ('x',id(u))),[]).append(u)
        ek=0
        for r,us in G.items():
            if isinstance(r,tuple): continue
            a=saaf(' '.join(u['t'] for u in us)); b=saaf(R[r]['t'])
            if a==b: ek+=1
        print(f,'टुकड़े',len(U),'पन्ने की पंक्तियाँ',len(G),'अक्षरशः एक',ek,'नहीं मिले',sum(u['r'] is None for u in U))
    pickle.dump((R,A),open(B+'milan.pkl','wb'))
