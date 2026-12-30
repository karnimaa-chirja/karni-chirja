import numpy as np,json,os,glob,colorsys
from PIL import Image
from scipy import ndimage as nd
SIR={'n5':0,'n6':0}
KH=lambda t:t.split('|')
def bhar(bg):  # किनारे से जुड़ी पृष्ठभूमि
    L,n=nd.label(bg); b=np.unique(np.r_[L[0],L[-1],L[:,0],L[:,-1]]); return L,n,np.isin(L,b[b>0])
def narm(a,m,bgc):
    """किनारा मुलायम, और उस पर से पुरानी पृष्ठभूमि का रंग हटाना"""
    al=nd.gaussian_filter(nd.binary_erosion(m,iterations=1).astype(float),.75); al=np.clip(al*1.0,0,1); al[~m]=0
    inn=nd.binary_erosion(m,iterations=2); 
    if inn.any():
        i=nd.distance_transform_edt(~inn,return_distances=False,return_indices=True); b=m&~inn; a=a.copy(); a[b]=a[i[0][b],i[1][b]]
    return np.dstack([a,(al*255).astype(np.uint8)])
def taiyar(k):
    im=Image.open(f'src/{k}.png'); a=np.array(im.convert('RGB')); al=None
    if k in('n4','p1'): al=np.array(im)[:,:,3]; return a,al>60,al
    mn,mx=a.min(2).astype(int),a.max(2).astype(int)
    if k in('n1','n2'): bg=(mn>243)|((mx-mn<20)&(mn>120)); L,n,B=bhar(bg); return a,~B,None
    if k=='n3':
        bg=mn>241; L,n,B=bhar(bg); sz=np.bincount(L.ravel()); hol=np.isin(L,[i for i in range(1,n+1) if sz[i]>260 and i]); return a,~(B|hol),None
    c=np.array([250,240,220] if k!='p3' else np.median(a[410:418,20:1000].reshape(-1,3),0)); d=np.abs(a.astype(int)-c).max(2); bg=d<(25 if k=='p3' else 26); L,n,B=bhar(bg)
    B=~B
    if k=='p3': B[:137]=False
    return a,B,None
def khali(p):
    """अंदर की ख़ाली जगह (पाठ या तस्वीर के लिए), प्रतिशत में: बाएँ, ऊपर, चौड़ाई, ऊँचाई"""
    a=p[:,:,:3].astype(int); al=p[:,:,3]; h,w=al.shape; y,x=h//2,w//2; best=None
    for y in(h//2,int(h*.42),int(h*.58)):
        if al[y,x]<40: s=al<40
        else:
            c=np.median(a[max(0,y-3):y+4,max(0,x-3):x+4].reshape(-1,3),0); s=(np.abs(nd.uniform_filter(a.astype(float),(5,5,0))-c).max(2)<38)&(al>200)
        L,n=nd.label(s); i=L[y,x]
        if not i: continue
        r=L==i
        if al[y,x]<40 and (r[0].any() or r[:,0].any() or r[-1].any() or r[:,-1].any()): continue
        cs=np.pad(r.astype(int).cumsum(0).cumsum(1),((1,0),(1,0))); H=[y,x,y+1,x+1]; ok=True; f=lambda q:(cs[q[2],q[3]]-cs[q[0],q[3]]-cs[q[2],q[1]]+cs[q[0],q[1]])/((q[2]-q[0])*(q[3]-q[1]))
        while ok:
            ok=False
            for j,dd in((0,-1),(1,-1),(2,1),(3,1)):
                q=H[:];q[j]+=dd
                if 0<=q[0] and 0<=q[1] and q[2]<=h and q[3]<=w and f(q)>.965: H=q;ok=True
        t=(H[2]-H[0])*(H[3]-H[1])/(h*w)
        if t>.12 and (not best or t>best[0]): best=(t,[round(100*H[1]/w,1),round(100*H[0]/h,1),round(100*(H[3]-H[1])/w,1),round(100*(H[2]-H[0])/h,1)])
    return best[1] if best else None
def rang(p):
    q=p[p[:,:,3]>200][:,:3]
    if not len(q): return []
    i=Image.fromarray(q[None,:,:].astype(np.uint8)).quantize(4); P=i.getpalette(); return ['#%02X%02X%02X'%tuple(P[c*3:c*3+3]) for _,c in sorted(i.getcolors(),reverse=True)[:3]]
def rakho(O,k,kat,naam,a,m,al,box):
    y0,y1,x0,x1=box; ys,xs=np.where(m[y0:y1,x0:x1])
    if len(ys)<50: print('ख़ाली',k,naam); return
    Y0,Y1,X0,X1=y0+ys.min(),y0+ys.max()+1,x0+xs.min(),x0+xs.max()+1; pd=2
    Y0,X0=max(0,Y0-pd),max(0,X0-pd);Y1,X1=min(a.shape[0],Y1+pd),min(a.shape[1],X1+pd); s=np.s_[Y0:Y1,X0:X1]
    p=np.dstack([a[s],np.where(m[s],al[s],0)]) if al is not None else narm(a[s],m[s],None)
    N[kat]=N.get(kat,0)+1; i=f'{kat}-{N[kat]:02d}'; f=f'nikala/{i}.webp'; Image.fromarray(p.astype(np.uint8),'RGBA').save(f,'WEBP',quality=92,method=4)
    h,w=p.shape[:2]; O.append({'id':i,'naam':naam,'shreni':kat,'w':w,'h':h,'kb':round(os.path.getsize(f)/1024,1),'rang':rang(p),'khali':khali(p) if kat in('jharokha','ghera','patti','pothi','tamra','dwar','player','chitrkala','frame') else None,'chadar':k,'jagah':[int(X0),int(Y0),int(X1),int(Y1)]})
def baant(t):
    # जो चीज़ें छींटों से जुड़ गईं, उन्हें ख़ाली गली पर अलग करो
    if t.sum()<350: return []
    ys,xs=np.where(t); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    for ax in(0,1):
        v=t[y0:y1,x0:x1].sum(ax); o=x0 if ax==0 else y0
        g=[i for i in range(26,len(v)-26) if v[i]<=1 and v[:i].sum()>500 and v[i:].sum()>500]
        if g:
            c=o+g[len(g)//2]; a,b=t.copy(),t.copy()
            if ax==0: a[:,c:]=False;b[:,:c]=False
            else: a[c:]=False;b[:c]=False
            return baant(a)+baant(b)
    return [t]
N={}
HN=dict(pothi='ताड़पत्र और पोथी',tamra='ताम्रपत्र',jharokha='झरोखा',mandir='मंदिर स्थापत्य',darbar='राजदरबार',bavdi='बावड़ी और कुआँ',chhatri='छतरी',chitrkala='चित्रकला की चौखट',dhvaj='ध्वज और प्रतीक',muhar='मुहर और दस्तावेज',aabhushan='आभूषण',hastshilp='हस्तशिल्प',puja='पूजा का सामान',vastra='वस्त्र और छपाई',vadya='वाद्य',drishya='धोरा, गढ़, पेड़',mandana='मांडणा',frame='चौखट और पट्टी')
if __name__=='__main__':
    os.makedirs('nikala',exist_ok=True); [os.remove(f) for f in glob.glob('nikala/*')]; O=[]; T={}
    for l in open('talika.txt',encoding='utf-8'):
        if l[0]=='#' or not l.strip(): continue
        k,kat,y0,y1,X,nm=l.strip().split('|'); y0,y1=int(y0),int(y1); X=[int(x) for x in X.split(',')]; nm=nm.split(';'); assert len(nm)==len(X)-1,(k,y0,len(nm),len(X)-1)
        if k not in T: a,m,al=taiyar(k); L,n=nd.label(m,np.ones((3,3))); T[k]=(a,m,al,L,nd.find_objects(L),nd.center_of_mass(m,L,range(1,n+1)),np.bincount(L.ravel()))
        a,m,al,L,F,C,Z=T[k]
        for x0,x1,naam in zip(X,X[1:],nm):
            if k=='p3' and kat in('drishya',) or k=='p3' and y0==1495 or k=='n3' and y0==936: mm=np.zeros_like(m);mm[y0:y1,x0:x1]=True; rakho(O,k,kat,naam,a,mm,al,(y0,y1,x0,x1)); continue
            mm=np.zeros_like(m)
            for i,(f,c) in enumerate(zip(F,C),1):
                if Z[i]<12: continue
                W=f[1].stop-f[1].start; H=f[0].stop-f[0].start
                if W>1.12*(x1-x0) or H>1.12*(y1-y0): mm[y0:y1,x0:x1]|=(L[y0:y1,x0:x1]==i)
                elif y0<=c[0]<y1 and x0<=c[1]<x1: mm[f]|=(L[f]==i)
            if k=='n3' and kat in('mandana','pothi','tamra','patti','ghera','dhvaj','vadya'): mm=nd.binary_fill_holes(mm)
            if kat=='drishya' and k!='p3': q,_=nd.label(mm,np.ones((3,3)));z=np.bincount(q.ravel());z[0]=0;mm&=(z>=.03*z.max())[q]
            if kat!='drishya' and mm.any():  # पड़ोसी के टुकड़े और छींटे हटाओ
                q,z=nd.label(mm,np.ones((3,3))); sz=np.bincount(q.ravel());sz[0]=0; b=int(sz.argmax()); fb=nd.find_objects(q)
                for i,f_ in enumerate(fb,1):
                    cy=(f_[0].start+f_[0].stop)/2; cx=(f_[1].start+f_[1].stop)/2; yb=fb[b-1][0].start<=cy<=fb[b-1][0].stop; xb=fb[b-1][1].start<=cx<=fb[b-1][1].stop
                    if i!=b and (not yb and sz[i]<.15*sz[b] or not(yb and xb) and sz[i]<.006*sz[b]): mm[f_]&=~(q[f_]==i)
            rakho(O,k,kat,naam,a,mm,al,(0,a.shape[0],0,a.shape[1]))
    SR=['pothi','tamra','jharokha','mandir','darbar','bavdi','chhatri','chitrkala','dhvaj','muhar','aabhushan','hastshilp','puja','vastra','vadya','drishya','mandana','frame']
    for k,YY,XX in(('n5',[(108,229),(274,392),(438,544),(586,701),(744,835),(878,1012)],[(9,508),(522,1016),(1030,1528)]),('n6',[(44,194),(246,352),(406,508),(558,671),(722,804),(858,1012)],[(8,504),(520,1016),(1032,1530)])):
        A_=np.array(Image.open(f'src/{k}.png').convert('RGB'))
        for r,(y0,y1) in enumerate(YY):
            for c,(x0,x1) in enumerate(XX):
                a=A_[y0:y1,x0:x1]; bgc=np.median(a[a.min(2)>215].reshape(-1,3),0); d=np.abs(a.astype(int)-bgc).max(2); L,n,B=bhar(d<(13 if r*3+c in(9,17,7) else 20)); m=~B; m=nd.binary_opening(m,iterations=1); L,n=nd.label(nd.binary_dilation(m,iterations=2),np.ones((3,3))); kat=SR[r*3+c]; G=[]
                for i,f_ in enumerate(nd.find_objects(L),1):
                    t=m&(L==i)
                    for t in baant(t):
                     f_=nd.find_objects(t.astype(int))[0] if t.any() else f_
                     if t.sum()>350 and min(f_[0].stop-f_[0].start,f_[1].stop-f_[1].start)>13: G.append((f_[0].start+f_[0].stop>(y1-y0)*1.05,f_[1].start,t))
                for j,(_,_,t) in enumerate(sorted(G,key=lambda g:g[:2]),1): rakho(O,k,kat,f'{HN[kat]}, छोटा {j}'+(' (दूसरी चादर)' if k=='n6' else ''),a,t,None,(0,a.shape[0],0,a.shape[1])); O[-1]['jagah']=[O[-1]['jagah'][0]+x0,O[-1]['jagah'][1]+y0,O[-1]['jagah'][2]+x0,O[-1]['jagah'][3]+y0]
    json.dump(O,open('saamagri.json','w'),ensure_ascii=False); print(len(O),sum(o['kb'] for o in O)//1,'KB',N)
    # देखने की चादर
    from PIL import ImageDraw,ImageFont
    f=ImageFont.load_default(17)
    for s in range(0,len(O),88):
        S=Image.new('RGB',(11*180,8*150),(120,200,255));d=ImageDraw.Draw(S)
        for j,o in enumerate(O[s:s+88]):
            i=Image.open(f"nikala/{o['id']}.webp");i.thumbnail((172,126));x,y=j%11*180,j//11*150;S.paste(i,(x+4,y+20),i);d.text((x+3,y+1),o['id'],fill='black',font=f)
            if o['khali']: q=o['khali'];d.rectangle([x+4+i.width*q[0]/100,y+20+i.height*q[1]/100,x+4+i.width*(q[0]+q[2])/100,y+20+i.height*(q[1]+q[3])/100],outline='blue')
        S.save(f'dekh{s//88}.jpg',quality=85)
