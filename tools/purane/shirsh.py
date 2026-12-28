# हर पेज के शीर्षक, विवरण और h1 एक नज़र में (Google की पहुँच वाले काम के लिए)
import re,collections,pathlib
R=pathlib.Path('public')
for p in ('','chirja','c/1','c/70','c/111','mata/karni','mata/aavad','kalakar','kalakar/kalyansinghpalawat','sahitya/suryamal-mishran/veer-satsai','sahitya/isardas-ji/deviyaan','sahitya/opa-adha','sahitya','kosh/r/8248'):
    f=R/p/'index.html'
    if not f.exists(): print('नहीं',p); continue
    s=f.read_text(); print(p,'|',re.search('<title>([^<]*)',s)[1],'\n    og:',re.search('og:title" content="([^"]*)',s)[1])
print(re.search('name="description" content="([^"]*)',(R/'c/1/index.html').read_text())[1])
c=collections.Counter(re.search('<title>([^<]*)',f.read_text())[1] for f in R.rglob('index.html')); print('दोहरे',sum(v for v in c.values() if v>1))
