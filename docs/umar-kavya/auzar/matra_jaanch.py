import sys,re
sys.path.insert(0,'/home/claude/kaam/v77')
from matra import matra
for f in sys.argv[1:]:
    ch='दोहा'
    for ln in open(f,encoding='utf-8'):
        ln=ln.rstrip('\n')
        if ln.startswith('#'): print('==',ln[1:]); continue
        if ln.startswith('~'): ch=ln[1:]; continue
        n,a,b=ln.split('|'); L=[]
        for x in (a,b):
            x=re.sub(r'[।॥]','',x); i=x.find(',')
            if i<0: i=x.find('?')
            L+=[matra(x[:i]),matra(x[i+1:])]
        ok=[13,11,13,11] if ch=='दोहा' and not(int(n) and L[0]==11 and L[1]==13) else [11,13,11,13] if ch!='बड़ा दोहा' else [11,13,13,11]
        if L!=ok: print(n,ch[:3],L,a,'/',b)
