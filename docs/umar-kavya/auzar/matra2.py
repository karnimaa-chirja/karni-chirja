# मात्रा गिनना: सामान्य गिनती और ढील वाला दायरा (ए/ओ छोटा भी, संयुक्त से पहले वाला छोटा भी)
import re
LV='अइउऋऌ'; GV='आईऊएऐओऔऍऑ'; LM='िुृॢ'; GM='ाीूेैोौॅॉॄ'
def saaf(s):
    s=s.replace('\u200c','').replace('\u200d','').replace('{?}','')
    return re.sub(r'[^\u0900-\u097f ]','',re.sub(r'[।॥०-९]','',s))
def gino(s):
    s=s.replace('अै','ऐ').replace('अे','ए').replace('अो','ओ').replace('अौ','औ')
    """(सामान्य, सबसे कम, सबसे ज़्यादा)"""
    s=saaf(s); U=[]  # हर अक्षर: [भार, कम, ज़्यादा, शब्द]
    i=0; w=0; n=len(s)
    while i<n:
        c=s[i]
        if c==' ': w+=1; i+=1; continue
        if c in LV+GV:
            U.append([2 if c in GV else 1]*3+[w]); 
            if c in 'एओ': U[-1][1]=1
            i+=1
        elif 'क'<=c<='ह' or 'क़'<=c<='य़' or c in 'ळऴॸॹॺॻॼॽॾॿ':
            j=i+1
            if j<n and s[j]=='़': j+=1
            if j<n and s[j]=='्':
                nx=s[j+1] if j+1<n and s[j+1]!=' ' else ''
                if U:
                    same=U[-1][3]==w
                    halka=(c in 'नमल' and nx=='ह') or (c=='र' and nx=='य') or (nx in 'य')
                    if same:
                        if not (c in 'नमल' and nx=='ह') : U[-1][0]=2
                        U[-1][2]=2
                        # ढील: कम वाला वही रहे
                    else: U[-1][2]=2
                i=j+1; continue
            if j<n and s[j] in LM+GM:
                g=2 if s[j] in GM else 1
                U.append([g,1 if s[j] in 'ेो' else g,g,w]); j+=1
            else: U.append([1,1,1,w])
            i=j
        else: i+=1; continue
        while i<n and s[i] in 'ंँः़ऽ':
            if s[i] in 'ंः': U[-1][0]=2; U[-1][2]=2
            i+=1
    return sum(u[0] for u in U),sum(u[1] for u in U),sum(u[2] for u in U)
if __name__=='__main__':
    import sys
    # python3 matra2.py फ़ाइल [छंद-नाम का टुकड़ा] ढाँचा ; ढाँचा जैसे 13,11/13,11 या 16/16/16/16
    f=sys.argv[1]; want=sys.argv[2]; pat=[[int(z) for z in x.split(',')] for x in sys.argv[3].split('/')]
    ch=''; bad=0; tot=0
    for ln in open(f,encoding='utf-8'):
        ln=ln.rstrip('\n')
        if ln.startswith('~'): ch=ln[1:]
        m=re.match(r'(\d+)\+?\|(.*)',ln)
        if not m or (want!='-' and want not in ch): continue
        P=[p for p in m[2].split('|') if not p.startswith('^')]
        for k,p in enumerate(P):
            t=pat[k%len(pat)]; C=[c for c in re.split(r'[,;]\s*',p) if saaf(c).strip()] if len(t)>1 else [p]
            tot+=1
            if len(C)!=len(t): print(m[1],k+1,'टुकड़े',len(C),p); bad+=1; continue
            for c,x in zip(C,t):
                a,b,d=gino(c)
                if a!=x: print(m[1],k+1,f'{a} चाहिए {x}','' if b<=x<=d else '!!',c); bad+=1
    print(f,'पंक्तियाँ',tot,'अलग',bad)
