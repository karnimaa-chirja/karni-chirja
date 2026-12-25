"""पुराने कवियों का मूल पाठ संग्रह से निकालना: कवि का पाठ रखो, आज के लेखक का अर्थ/भूमिका छोड़ो, हर पंक्ति अक्षरशः मिलाओ."""
import json,re,sys,os,collections
sys.path.insert(0,'kaam');from aaj import aaj;from rjp import pages
O=json.load(open('kaam/poora.json'));D={int(d['क्रम']):d for d in O}
EMO=re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200d☆★]')
CH=r'(छंद|छन्द|दोहा|दोहो|दोहे|दूहा|दूहो|दुहो|दुहौ|दूहौ|गीत|छप्पय|छप्पै|छप्पयं|कवित्त|कवत्त|सोरठ|सौरठ|राग|कलस|कळश|कलश|कळस|सवैया|कुंड|भुजंग|त्रिभंगी|नाराच|रेणकी|रोमकंद|मोतीदाम|पद्धरी|पध्धरी|घनाक्षरी|मनहर|निसा|झूलणा|चर्चरी|हरिगीत|सारसी|गाथा|गाहा|अडल|अडिल्ल|टेर|काफी|શ્લોક|વચન|वचन|उवाच|वार्ता|अनुष्टुप|कूंडलिया|कुंडलिया|आरती|भजन|पद\b|चौपाई|चौपई|दुर्मिला|मंगलाचरण|इति|अथ|समाप्त|सम्पूर्ण|संपूर्ण|स्तुति|શાર્દૂલ|દોહો|છંદ|रसावळ|साखी|भुजङ्ग)'
ANK=re.compile(r'(।।|॥|[|]{2}|।|\.\.|…|-)\s*…?\s*[\(\[]?\s*([०-९0-9૦-૯oO]{1,4})\s*[\)\]]?\s*(।\s?।|॥|[|]{2}|।)?\s*$')
def saaf(l): return re.sub(r'[ \t\u00a0]+',' ',EMO.sub('',l)).strip()
VAKTA=re.compile(r'^\S.{0,34}(वचन|उवाच|उक्ति)$')
def sirsh(l):
    """शीर्षक जैसी पंक्ति (छंद का नाम, वक्ता): दोनों ओर ।।…।।, या बिना विराम छोटी पंक्ति जिसका पहला/आख़िरी शब्द छंद-नाम हो"""
    if re.search(r'[०-९0-9]\s*[।॥|]*$',l): return False
    x=l.strip('।॥| *-–—:.☆()[]').strip();w=re.findall(r'[^\s\-–—/,]+',x)
    if not x or len(x)>52 or len(w)>7: return False
    if re.match(r'^[।॥|]{2}.*[।॥|]{1,2}$',l) and len(w)<=6: return True
    if re.search(r'[,।॥?!;]\s*$',l): return False
    if VAKTA.match(x): return True
    w2=[y for y in w if y not in('अथ','इति','यथा','पुनः','पुन:','दुतीय','त्रतीय','श्री')] or w
    return any(re.fullmatch(CH+r'\S{0,2}',y) for y in (w2[0],w2[-1]))
def nikal(i,mode='sada',drop=(),keep=(),lo=0,hi=10**6,cut=None):
    """→ [पंक्ति-समूह]; हर समूह पंक्तियों की सूची"""
    G=[];C=[]  # C: छोड़ी गई पर कविता जैसी पंक्तियाँ (जाँच के लिए)
    P=D[i]['p'];src=[]
    if mode=='rjp':
        for p in pages(i):
            ch=[[]];ALL=p['A']+[('',''),]+p['B'] if p['B'] else p['A']
            A=list(p['A']);B=list(p['B'])
            tk=lambda t:sum(bool(re.search(r'[^\s\-]-[^\s\-]',l)) for l in t.split('\n'))/max(1,len(t.split('\n')))
            tika=False
            for s,t in B:
                if s=='TABLE': continue
                if re.match(r'^\s*([०-९\d]+\s*\.|\*|नोट|टिप)',t) or tk(t)>=.34: tika=True
                if tika: C.append(t[:90])
                else: A.append((s,t))
            for s,t in A: src.append((s,t))
    else: src=[(s,t) for k,(s,t) in enumerate(P) if 3<=k and lo<=k<hi]
    for s,t in src:
        L=[saaf(l) for l in t.split('\n')];L=[l for l in L if l]
        if not L: continue
        if s=='TABLE' and mode=='rjp': G.append(['\x01'+L[0]]);continue
        if any(re.search(r,t) for r in drop): continue
        kp=any(re.search(r,t) for r in keep)
        if s!='Kavya' and not kp:
            if mode=='rjp':
                if s=='Normal' and aaj(t)>.55 and len(t)>140: C.append('गद्य? '+t[:80]);continue
            elif mode=='uddh2' and s=='Uddharan': L=L[:2]
            elif s in('Heading1','Heading2','Heading3') and mode in('ank','ankh'): pass
            elif len(L)==1 and sirsh(L[0]) and not L[0].startswith('~~') and not L[0].startswith('['): pass
            else: continue
        if mode in('ank','ankh') and s=='Kavya':
            last=max([k for k,l in enumerate(L) if ANK.search(l) and (len(l)<100 or aaj(l)<.5)] or [-1])
            out=L[:last+1]
            for l in L[last+1:]:
                if (last<0 or aaj(l)<.2) and len(l)<95 and not re.search(r'(अर्थात|भावार्थ|शब्दार्थ)',l) and aaj(l)<.34: out.append(l)
                else: break
            # वार्ता: पहली पंक्ति कवि की, बाकी अनुवाद
            rest=L[len(out):]
            if not out and L and re.match(r'^\(?(वार्ता|वारता|वचनिका)',L[0]): out=[L[0]];rest=L[1:]
            for l in rest:
                if l is rest[-1] and out and aaj(l)<.22 and 34<len(l)<90 and re.search(r',.*।$',l): out.append(l)  # अनुवाद के बाद आई कवि की पंक्ति
                elif aaj(l)<.22 and len(l)<90: C.append(l[:90])
            # बीच में घुसी अनुवाद की पंक्तियाँ
            o2=[]
            for l in out:
                if len(l)>110 and aaj(l)>.3 and not ANK.search(l): C.append('बीच: '+l[:80]);continue
                o2.append(l)
            L=o2
        o3=[]
        for k,l in enumerate(L):
            if mode!='rjp' and len(l)>105 and aaj(l)>=.3 and not kp and not re.match(r'^\(?(वार्ता|वारता|वचनिका)',l): C.append('गद्य '+l[:70]);continue
            if mode=='ankh' and k<2 and len(L)>1 and not re.search(r'[,।॥?!;]\s*$',l) and not sirsh(l) and len(l)<75 and not re.search(r'[०-९]',l): C.append('शीर्षक '+l);continue
            o3.append(l)
        L=o3
        if cut: 
            q=[k for k,l in enumerate(L) if re.search(cut,l)]
            if q: L=L[:q[0]]
        if L: G.append(L)
    return G,C
def chhand(G,sirf_chhand=False):
    """समूह → टुकड़े: {'s':शीर्षक} · {'n':अंक,'l':[पंक्तियाँ]} · {'tb':[...]}"""
    out=[]
    for L in G:
        if L[0].startswith('\x01'):
            if out and 'tb' in out[-1]: out[-1]['tb'].append(L[0][1:].split(' | '))
            else: out.append({'tb':[L[0][1:].split(' | ')]})
            continue
        cur=[]
        for k,l in enumerate(L):
            if not cur and sirsh(l) and (k+1<len(L) or len(L)==1): out.append({'s':l});continue
            cur.append(l);m=ANK.search(l)
            if m: out.append({'n':m.group(2),'l':cur});cur=[]
        if cur: out.append({'l':cur})
    return out
def milao(i,out):
    """अक्षरशः: हर रखी पंक्ति संग्रह में इसी क्रम में है"""
    S='\n'.join(saaf(l) for s,t in D[i]['p'] for l in t.split('\n'));p=0;bad=0
    for b in out:
        for l in ([b['s']] if 's' in b else b.get('l') or [' | '.join(r) for r in b['tb']]):
            q=S.find(l,p)
            if q<0:
                q=S.find(l)
                if q<0: bad+=1;print('   ✗ नहीं मिला',i,l[:60])
            else: p=q
    return bad

def kram(out):
    """अंकों का क्रम: कहाँ टूटा"""
    T=str.maketrans('०१२३४५६७८९૦૧૨૩૪૫૬૭૮૯oO','0123456789012345678900');p=None;g=[]
    for b in out:
        if 'n' in b:
            n=int(b['n'].translate(T))
            if p is not None and n!=p+1 and n!=1: g.append((p,n))
            p=n
    return g
