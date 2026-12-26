# हर चरण के अक्षर गिनो: python3 gino.py <फ़ाइल> <कितने> [छंद का नाम]
import sys,re; sys.path.insert(0,'/home/claude/kaam/v78')
from varna import akshar
f,n=sys.argv[1],int(sys.argv[2]); ch=''; want=sys.argv[3] if len(sys.argv)>3 else ''
for x in open(f,encoding='utf-8'):
    x=x.strip()
    if x.startswith('~'): ch=x[1:]
    m=re.match(r'(\d+)\+?\|(.*)',x)
    if m and (not want or ch.startswith(want)):
        for p in m[2].split('|'):
            for q in p.split(', '):
                a=akshar(q)
                if len(a)!=n: print(m[1],len(a),''.join(map(str,a)),q)
