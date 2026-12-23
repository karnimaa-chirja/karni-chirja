import numpy as np, onnxruntime as ort
from scipy.io import wavfile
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
    x=(x-x.mean())/(x.std()+1e-5);return s.run(None,{nm:x[None].astype(np.float32)})[0][0]
sr, X = wavfile.read('/tmp/hra/a16.wav'); X = X.astype(np.float32)
