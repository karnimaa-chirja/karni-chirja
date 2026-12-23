import json, sys
# usage: mk_samay.py <timings.json: [[start,end,v,l],...]> <out>
D = json.load(open('/home/claude/karni-chirja/data/sahitya/isardas-ji/hariras/hariras.json', encoding='utf-8'))
TX = {}
for k in D['खंड']:
    for x in k['सामग्री']:
        if x.get('मूल_पाठ'):
            for li, l in enumerate(x['मूल_पाठ'], 1): TX[(x['संख्या'], li)] = ''.join(r['t'] for r in l)
rows = json.load(open(sys.argv[1]))
rows = sorted(rows, key=lambda r: r[0])
out = {"सूचना": "हरिरस पाठ का समय: [शुरू, अंत, पाठ] सेकंड में, रिकॉर्डिंग की घड़ी से (PLAN v59). पाठ सुधरे तो यहाँ कुछ न बदलें — build पंक्ति के पाठ से जोड़ता है.",
       "यूट्यूब": "_8Yv-DHo5QQ", "स्वर": "श्री देवल माता सेवा संस्थान", "लंबाई": 4281.31, "खिड़की": 1,
       "पंक्तियाँ": [[round(s, 2), round(e, 2), TX[(v, l)]] for s, e, v, l in rows]}
assert len(out["पंक्तियाँ"]) == len(TX), (len(out["पंक्तियाँ"]), len(TX))
txt = json.dumps(out, ensure_ascii=False, indent=1)
import re
txt = re.sub(r'\[\n\s+([\d.]+),\n\s+([\d.]+),\n\s+("[^"\n]*")\n\s+\]', r'[\1, \2, \3]', txt)
open(sys.argv[2], 'w', encoding='utf-8').write(txt + '\n'); print('wrote', sys.argv[2], len(out["पंक्तियाँ"]), 'lines')
