"""छंदों में मिले शीर्षक अलग करना: पाठ नहीं बदलता, सिर्फ़ पंक्ति का काम ("s" = शीर्षक) बदलता है"""
import json,re,glob,sys
R='/home/claude/karni-chirja/data/sangrah/rachna/'
W=r'वारता|वार्ता|अरथ|दू[हू]ा|दूहौ|दूहो|दोहा|दोहौ|सोरठा|सोरठौ|सोरठो|छप्पय|छप्पै|कवित्त?|गाथा|गाहा|गाहौ|चौपई|चौपाई|चौपइ|पद्धरी|उदाहरण|श्लोक|सवैया|अन्य ?विध|अन्यमत|पुनः|यथा|उल्लाला|हरिगीत|छंद|गीत'
A=re.compile(r'^[।॥|\s]*(?:'+W+r')(?:\s+(?:'+W+r'))?[।॥|\s:–-]*$')
B=re.compile(r'^(?:अथ|इति)\s')
C=re.compile(r'(?:मयूख|पर्व|प्रकरण|लछण|लछणं|वरणण|स्वरूप|पत्र|विध|संपूरण|कथन|संख्या रूप|भेद|मात्रा|नांम जथा|प्रारंभ|उदाहरण)[।*\s]*$')
NUM=re.compile(r'[॥।|]{1,2}\s*[०-९\d]+\s*[॥।|]*\s*$')
X={'पिंगळ रघुवरजसप्रकास','लिख्यते','भेद आठमौ स्थांन विपरीत उदिस्ट कौ।','—कल्याण दास जाडावत कहै—'}
SIG=re.compile(r'^~~')
def sir(l,bada):
    t=l.strip()
    if NUM.search(t) or len(t)>95: return False
    if t in X or A.match(t): return True
    return bada and bool(B.match(t) or (C.search(t) and len(t)<=60 and t.count(',')==0))
tot=0
for f in sorted(glob.glob(R+'*/*.json')):
    J=json.load(open(f,encoding='utf-8')); bada=J['id'] in('raghuvar-jas-prakas','pandav-yashendu-chandrika'); ch=[]
    for k in J['खंड']:
        o=[]
        for x in k['p']:
            if 'l' not in x: o.append(x); continue
            L=[l for l in x['l'] if not SIG.match(l.strip())]
            if len(L)!=len(x['l']): ch.append(('हटा',[l for l in x['l'] if SIG.match(l.strip())]))
            while L and sir(L[0],bada) and (len(L)>1 or 'n' not in x):
                o.append({'s':L[0]}); ch.append(L[0]); L=L[1:]
            if L: o.append({**x,'l':L})
        k['p']=o
    if ch:
        J['पंक्तियाँ']=sum(len(x['l']) for k in J['खंड'] for x in k['p'] if 'l' in x); J['छंद']=sum('l' in x for k in J['खंड'] for x in k['p'])
        tot+=len(ch)
        if '-n' not in sys.argv: json.dump(J,open(f,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
        s=[c if isinstance(c,str) else str(c) for c in ch]; print(J['id'],len(ch),'छंद',J['छंद'],'|',sorted(set(s))[:70])
print('कुल',tot)
