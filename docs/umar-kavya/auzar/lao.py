# ब्राउज़र से आए नए पन्ने (485x770 का टुकड़ा, 1.5 गुना) -> img/nN.jpg ; python3 lao.py 184 185 ...  (माँगने का क्रम वही)
# एक साथ सहेजे चित्रों का क्रम पक्का नहीं रहता, इसलिए पन्ना मशीन की पढ़त से भी मिलाते हैं
import sys,glob,os,shutil,subprocess,json,re,collections,itertools
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
D=glob.glob('/tmp/claude-tool-results/*/')[0]; B='/home/claude/kaam/v78/uk/'
done=set(json.load(open(B+'liye.json'))) if os.path.exists(B+'liye.json') else set()
F=[]
for f in glob.glob(D+'*.jpg'):
    b=os.path.basename(f)
    if b in done: continue
    if Image.open(f).size in ((728,1155),(727,1155),(728,1156)): F.append(f)
F.sort(key=lambda f:(os.stat(f).st_mtime_ns, int(re.search(r'blob-(\d+)',f)[1])))
P=[int(x) for x in sys.argv[1:]]
assert len(F)==len(P),(len(F),len(P),[os.path.basename(f) for f in F])
def ocr(f):
    k=re.search(r'blob-\d+-(\w+)-',f)[1]; o=f'/tmp/ocr_{k}'
    subprocess.run(['convert',f,'-colorspace','Gray','-resize','200%','-unsharp','0x1',o+'.png'])
    subprocess.run(['tesseract',o+'.png',o,'-l','hin','--psm','6','tsv'],stderr=subprocess.DEVNULL,env={**os.environ,'OMP_THREAD_LIMIT':'1'}); os.remove(o+'.png')
    return o+'.tsv'
T=collections.defaultdict(str)
for f in glob.glob(B+'*.txt'):
    pg=None
    for ln in open(f,encoding='utf-8'):
        if ln.startswith('@n'): pg=int(re.match(r'@n(\d+)',ln)[1]); continue
        if pg and ln[0] not in '#;=~': T[pg]+=ln
def gr(s):
    s=re.sub(r'[^\u0904-\u0939]','',s); return {s[i:i+4] for i in range(len(s)-3)}
G={p:gr(t) for p,t in T.items()}
with ThreadPoolExecutor(2) as ex: O=list(ex.map(ocr,F))
S=[]
for o in O:
    w=' '.join(l.split('\t')[11] for l in open(o,encoding='utf-8').read().split('\n')[1:] if l.count('\t')>=11 and l.split('\t')[0]=='5')
    g=gr(w); S.append({n:len(g&G.get(n,set()))+.5*len(g&G.get(n-1,set())) for n in P})
A=list(P)
# पड़ोसियों की अदला-बदली से मेल बढ़े तो बदलो
ch=True
while ch:
    ch=False
    for i,j in itertools.combinations(range(len(P)),2):
        if j-i<=3 and S[i][A[j]]+S[j][A[i]]>S[i][A[i]]+S[j][A[j]]+15: A[i],A[j]=A[j],A[i]; ch=True
for f,o,n,s in zip(F,O,A,S):
    shutil.copyfile(f,B+f'img/n{n}.jpg'); shutil.move(o,B+f'ocr/n{n}.tsv'); done.add(os.path.basename(f))
    b=max(s,key=s.get); print(n,'ठीक' if b==n else f'?? {b}',s[n],end=' | ')
print(); json.dump(sorted(done),open(B+'liye.json','w'))
