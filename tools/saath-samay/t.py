import numpy as np, onnxruntime as ort, wave, subprocess
T=[l.rstrip('\n').rsplit(' ',1) for l in open('/tmp/asr/model/tokens.txt',encoding='utf8')];T={int(i):(t if t else ' ') for t,i in T}
so=ort.SessionOptions();so.intra_op_num_threads=2
s=ort.InferenceSession('/tmp/asr/model/model.int8.onnx',so);nm=s.get_inputs()[0].name
def dec(l):
    a=l.argmax(-1);o='';p=-1
    for k in a:
        if k!=p and k!=0:o+=T[k]
        p=k
    return o
def run(x):
    x=(x-x.mean())/(x.std()+1e-5);return s.run(None,{nm:x[None]})[0][0]
for name,af in (("raw","anull"),("slow.85","atempo=0.85"),("slow.7","atempo=0.7"),("hp","highpass=f=150,lowpass=f=5000,afftdn=nr=15")):
    subprocess.run(['ffmpeg','-v','error','-y','-ss','120','-t','40','-i','/tmp/asr/a.wav','-af',af,'/tmp/asr/s.wav'])
    w=wave.open('/tmp/asr/s.wav');x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
    r=len(x)/40/16000
    for win in (5,10,20,40):
        L=int(win*16000*r);print(name,win,'|',' / '.join(dec(run(x[i:i+L])) for i in range(0,len(x)-L//2,L)))
