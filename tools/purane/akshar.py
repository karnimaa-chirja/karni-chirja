# कवित्त: हर आधी पंक्ति के अक्षर गिनो (16 / 15). python3 akshar.py फ़ाइल [छंद का टुकड़ा] 16,15
import re,sys
def ak(s):
    s=re.sub(r'[^\u0900-\u097f]','',re.sub(r'[।॥०-९]','',s.replace('\u200c','').replace('\u200d','')))
    s=re.sub(r'[\u0900-\u0903\u093c\u093e-\u094c\u0962\u0963\u093d]','',s)   # मात्रा हटाओ
    s=re.sub(r'.्','',s)                                                   # आधे अक्षर
    return len(s)
if __name__=='__main__':
    f,want,pat=sys.argv[1],sys.argv[2],[int(x) for x in sys.argv[3].split(',')]; ch=''
    for ln in open(f,encoding='utf-8'):
        ln=ln.rstrip('\n')
        if ln.startswith('~'): ch=ln[1:]
        m=re.match(r'(\d+)\+?\|(.*)',ln)
        if not m or (want!='-' and want not in ch): continue
        P=[p for p in m[2].split('|') if ak(p)]
        for k,p in enumerate(P):
            n=ak(p); t=pat[k%len(pat)]
            if n!=t: print(m[1],k+1,n,'चाहिए',t,p)
