# पंक्ति की जगह पन्ने पर: python3 jagah.py file "शब्द" ...
import sys,json,pickle
sys.path.insert(0,'/home/claude/kaam/v78/uk')
from milao2 import *
P=json.load(open(B+'panna.json')); R,A=pickle.load(open(B+'milan.pkl','rb')); f=sys.argv[1]
for q in sys.argv[2:]:
    for u in A[f]:
        if q in u['t'] and u['r'] is not None:
            r=R[u['r']]; x0,y0,x1,y1=[40+z/1.4 for z in r['box']]
            print(P.get(r['img'].split('-')[5]),[round(x0-5),round(y0-6),round(x1+7),round(y1+7)],u['n'],u['t'])
