# वर्णिक छंद की जाँच: लघु-गुरु का साँचा। शिखरिणी = यमनसभलग
import re,sys
SV='अआइईउऊऋएऐओऔ'; GS='आईऊएऐओऔ'
CO='कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळड़ढ़ज़फ़'
def akshar(l):
    l=re.sub(r'[\s,;।॥\-\.\?!"“”‘’\u200c]','',l).replace('\u200d','')
    out=[];i=0;n=len(l)
    while i<n:
        c=l[i]
        if c in SV:
            g=2 if c in GS else 1; i+=1
        elif 'क'<=c<='ह' or c in 'ळ\u0958\u0959\u095a\u095b\u095c\u095d\u095e':
            j=i+1
            if j<n and l[j]=='़': j+=1
            if j<n and l[j]=='्':
                # संयुक्त: पिछला अक्षर गुरु
                if out: out[-1]=2
                i=j+1; continue
            g=1
            if j<n and l[j] in 'ािीुूृेैोौ':
                if l[j] in 'ाीूेैोौ': g=2
                j+=1
            i=j
        else: i+=1; continue
        while i<n and l[i] in 'ंःँऽ':
            if l[i] in 'ंः': g=2
            i+=1
        out.append(g)
    return out
S={'शिखरिणी':'12222211111221112'}
if __name__=='__main__':
    ch='शिखरिणी'
    for x in open(sys.argv[1],encoding='utf-8'):
        m=re.match(r'(\d+)\+?\|(.*)',x.strip())
        if x.startswith('~'): ch=x[1:].strip().split()[0]
        if m and ch in S:
            for p in m[2].split('|'):
                a=''.join(map(str,akshar(p)))
                if a!=S[ch]: print(m[1],len(a),a,p)
