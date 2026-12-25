import json,urllib.parse,os,sys,re,collections
sys.path.insert(0,'kaam');from padho import txt
B='a/CHARANS_ORG_COMPLETE_ARCHIVE/13_INDEXES_AND_CATALOGUES/'
R=json.load(open('kaam/sab.json'));O=[];miss=0
for d in R:
    f=urllib.parse.unquote(d['फ़ाइल']) if d['फ़ाइल'] else ''
    p=os.path.normpath(B+f) if f else ''
    if not p or not os.path.exists(p): miss+=1;d['p']=[];O.append(d);continue
    d['path']=p.split('ARCHIVE/')[1];P=txt(p);i=max([k for k,(a,b) in enumerate(P) if b.strip()=='स्रोत की जानकारी'] or [len(P)])
    d['p']=P[:i];d['src']={b.split(' | ')[0]:' | '.join(b.split(' | ')[1:]) for a,b in P[i:] if a=='TABLE'};O.append(d)
json.dump(O,open('kaam/poora.json','w'),ensure_ascii=False)
print(len(O),'बिना फ़ाइल',miss)
print(collections.Counter(d.get('src',{}).get('अधिकार','—')[:140] for d in O).most_common(12))
print(collections.Counter(a for d in O for a,b in d['p']).most_common(40))
print(collections.Counter(k for d in O for k in d.get('src',{})).most_common(30))
