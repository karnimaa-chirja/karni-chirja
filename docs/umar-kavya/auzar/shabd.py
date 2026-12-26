# शब्द-भंडार से जाँच: जो शब्द कहीं और नहीं मिलता, पर एक अक्षर बदलने पर बहुत जगह मिलता है, वह दिखाओ
import json,glob,re,sys,collections,unicodedata,pickle,os
R='/home/claude/karni-chirja/data/'; C='/home/claude/kaam/v78/shabd.pkl'
def W(s): return re.findall(r'[\u0900-\u0963\u0970-\u097f]+',unicodedata.normalize('NFC',s).replace('ल़','ळ').replace('अै','ऐ').replace('अे','ए'))
if not os.path.exists(C):
    N=collections.Counter()
    def ghumo(o):
        if isinstance(o,str): N.update(W(o))
        elif isinstance(o,list):
            for x in o: ghumo(x)
        elif isinstance(o,dict):
            for x in o.values(): ghumo(x)
    F=glob.glob(R+'sangrah/rachna/**/*.json',recursive=True)+glob.glob(R+'kosh/paath/*.json')+glob.glob(R+'sahitya/**/*.json',recursive=True)+glob.glob(R+'chirja.json')+glob.glob(R+'sangrah/arth/**/*.json',recursive=True)
    for f in F:
        try: ghumo(json.load(open(f,encoding='utf-8')))
        except Exception as e: print(f,e)
    pickle.dump(N,open(C,'wb'))
N=pickle.load(open(C,'rb'))
if __name__=='__main__':
    print('भंडार',len(N),'शब्द')
    P=[('म','स'),('स','म'),('ध','भ'),('भ','ध'),('घ','ध'),('ध','घ'),('ी','ो'),('ो','ी'),('त','ल'),('ल','त'),('ड','ढ'),('ढ','ड'),('न','त'),('त','न'),('प','फ'),('फ','प'),('प','य'),('य','प'),('ग','ण'),('र','ा'),('श','स'),('च','व'),('व','च'),('क','फ'),('ह','द'),('द','ह'),('झ','भ'),('भ','झ'),('र','स'),('ख','रव')]
    U=collections.Counter(); J=collections.defaultdict(list)
    files=sys.argv[1:]
    for f in files:
        ch=''
        for ln in open(f+'.txt',encoding='utf-8'):
            if ln[0]=='~': ch=ln[1:].strip()[:8]
            m=re.match(r'(\d+)\+?\|(.*)',ln)
            if not m: continue
            for p in m[2].split('|'):
                for w in W(re.sub(r'\{[^}]*\}','',p)): U[w]+=1; J[w].append((f,ch,m[1],p[:60]))
    out=[]
    for w,c in U.items():
        if N[w]+c-1>=2 or len(w)<3: continue
        b=[]
        for a,z in P:
            i=w.find(a)
            while i>=0:
                v=w[:i]+z+w[i+len(a):]; n=N[v]+U.get(v,0)
                if n>=3: b.append((n,v))
                i=w.find(a,i+1)
        if b: b.sort(reverse=True); out.append((b[0][0],w,b[:3]))
    out.sort(reverse=True)
    for n,w,b in out:
        f,ch,k,p=J[w][0]; print(f'{w} -> '+', '.join(f'{v}({n})' for n,v in b)+f'   [{f} {ch} {k}] {p}')
    print(len(out))
