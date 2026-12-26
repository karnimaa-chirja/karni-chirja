# python3 badlo.py फ़ाइल < "पुराना => नया" पंक्तियाँ ; हर पुराना ठीक एक बार मिलना चाहिए
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read(); n=0
for l in sys.stdin:
    l=l.rstrip('\n')
    if not l.strip(): continue
    a,b=l.split(' => ')
    c=s.count(a); assert c==1,(p,a,c)
    s=s.replace(a,b); n+=1
open(p,'w',encoding='utf-8').write(s); print(p,n,'सुधार; {?} बाकी',s.count('{?}'))
