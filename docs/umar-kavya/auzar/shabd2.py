# सिर्फ़ चुनी हुई जोड़ी: python3 shabd2.py म स फ़ाइल...   (शब्द कहीं और न मिले, बदला हुआ रूप मिले)
import sys,re,collections
from shabd import N,W
a,z=sys.argv[1],sys.argv[2]; S=set()
for f in sys.argv[3:]:
    ch=''
    for ln in open(f+'.txt',encoding='utf-8'):
        if ln[0]=='~': ch=ln[1:].strip()[:8]
        m=re.match(r'(\d+)\+?\|(.*)',ln)
        if not m: continue
        for p in m[2].split('|'):
            for w in W(re.sub(r'\{[^}]*\}','',p)):
                if N[w]>=2 or w in S or len(w)<3: continue
                i=w.find(a)
                while i>=0:
                    v=w[:i]+z+w[i+len(a):]
                    if N[v]>=1: S.add(w); print(f'{w}->{v}({N[v]}) [{f} {ch} {m[1]}] {p[:46]}'); break
                    i=w.find(a,i+1)
