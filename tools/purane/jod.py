# हर पेज पर कितने दूसरे पेजों से दरवाज़ा है
import re,pathlib,collections,json
R=pathlib.Path('public'); inn=collections.defaultdict(set); pages=set()
for f in R.rglob('index.html'):
    u='/'+str(f.parent.relative_to(R)).replace('.','',1)+'/' if f.parent!=R else '/'
    pages.add(u); s=f.read_text(encoding='utf-8')
    for h in set(re.findall(r'href="(/[^"#?]*)',s)):
        if h!=u: inn[h if h.endswith('/') else h+'/'].add(u)
orph=[p for p in pages if not inn[p]]
print('पेज',len(pages),'बिना दरवाज़े',len(orph)); print(orph[:40])
c=collections.Counter('/'.join(p.split('/')[:3]) for p in orph); print(c.most_common(12))
dead=[h for h in inn if h not in pages and not (R/h.strip('/')).exists()]; print('टूटे',len(dead),dead[:10])
S=[]
for f in pathlib.Path('data/sangrah/rachna').glob('*/*.json'):
    d=json.loads(f.read_text()); u=f'/sahitya/{f.parent.name}/{f.stem}/'; k=inn[u]
    S.append((len(k),u,sorted({x.split('/')[1]+('/'+x.split('/')[2] if x.count('/')>2 else '') for x in k})[:7],len(d.get('विषय',[])),len(d.get('लेख',[]))))
S.sort()
print(len(S)); [print(*x) for x in S if x[0]<=3]
print('--- नई'); [print(*x) for x in S if re.search('charan-vani|dhaniyan|jawansingh|chabuk|rajputani-tab|kshatriya-ch|vidhi-v|krishnasingh|man-ko-up|digdarshan|jaitsi|nammala',x[1])]
json.dump({k:sorted(v) for k,v in inn.items()},open('/tmp/inn.json','w'))
