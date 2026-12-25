import sys,docx
from docx.document import Document
def txt(p):
    d=docx.Document(p);o=[]
    for b in d.element.body.iterchildren():
        t=b.tag.split('}')[1]
        if t=='p':
            s=''.join((x.text or '') if x.tag.endswith('}t') else ('\n' if x.tag.endswith('}br') else '\t' if x.tag.endswith('}tab') else '') for x in b.iter() if x.tag.endswith(('}t','}br','}tab')))
            st=b.find('.//{*}pStyle');o.append((st.get(st.keys()[0]) if st is not None else '',s))
        elif t=='tbl':
            for r in b.iter('{%s}tr'%b.nsmap['w']): o.append(('TABLE',' | '.join(''.join(x.text or '' for x in c.iter() if x.tag.endswith('}t')) for c in r.iter('{%s}tc'%b.nsmap['w']))))
    return o
if __name__=='__main__':
    for p in sys.argv[2:]:
        print('=====',p.split('/')[-1]);s='\n'.join(f'[{a}] {b}' if a else b for a,b in txt(p));print(s[:int(sys.argv[1])])
