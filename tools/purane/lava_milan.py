# दो पढ़ाइयों का मिलान (लावारासा में बना): दोनों पाठ पंक्ति-दर-पंक्ति, सिर्फ़ फ़र्क़ दिखाओ
import re,sys,difflib,unicodedata
def padh(f):
    D={};pg=None;nm='';out=[]
    for l in open(f,encoding='utf-8'):
        l=l.rstrip('\n').strip()
        if not l: continue
        if l[0]=='@': pg=int(re.sub(r'\D','',l)); continue
        out.append((pg,l))
    return out
def saf(s):
    s=unicodedata.normalize('NFC',s).replace('||','॥').replace('।।','॥').replace('{?}','').replace("’","'").replace("‘","'")
    s=re.sub(r'[“”"]','"',s); s=re.sub(r'\s*([।॥,!?;:|])\s*',r'\1 ',s); return ' '.join(s.split())
A=padh('data/gherav/natija-dingal/path-lavarasa.txt')
B=padh('data/gherav/natija-duet-27/lavarasa/lavarasa-2-adhura.txt')+padh('data/gherav/natija-duet-27/lavarasa-n93-n112.txt')
import collections
PA=collections.defaultdict(list);PB=collections.defaultdict(list)
for p,l in A: PA[p].append(saf(l))
for p,l in B: PB[p].append(saf(l))
tot=0;kind=collections.Counter()
for p in sorted(x for x in PB if x):
    a=[w for l in PA[p] for w in (l+' ¶').split()]; b=[w for l in PB[p] for w in (l+' ¶').split()]
    d=[]
    for t,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if t=='equal': continue
        x=' '.join(a[i1:i2]);y=' '.join(b[j1:j2])
        n=lambda s:re.sub(r'[\s।॥,!?;:|¶"\'~#=\-–—0-9]','',s)
        if n(x)==n(y): kind['सिर्फ़ चिह्न']+=1; continue
        z=re.sub('[ंँ]','',n(x))==re.sub('[ंँ]','',n(y)); kind['बिंदी' if z else 'अक्षर']+=1
        d.append(('.' if z else '')+x+' → '+y+'  ('+' '.join(a[max(0,i1-2):i1])+')')
    tot+=len(d)
    print('@n%d'%p,len(d),' ; '.join(d))
print(tot,kind)
