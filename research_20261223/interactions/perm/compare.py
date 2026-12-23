import numpy as np
from pathlib import Path
d=Path(__file__).resolve().parents[2]/'scratch'/'order'
data=np.fromfile(d/'audit.ref',dtype='<f4')
ref=np.load(d/'probe.npz')
assert len(data)==2*6*(2*768+50258)
k=0
for name,n in [('h',768),('y',50258)]:
    a=data[k:k+12*n].reshape(2,6,n).astype('f8');b=ref[name].astype('f8');k+=12*n
    assert a.shape==b.shape
    print(name,'delta',abs(a-b).max(),'rms',np.mean((a-b)**2)**.5,'rel norm',np.linalg.norm(a-b)/np.linalg.norm(a))
    if name=='y':
        def p(x):
            t=x[:,:,:-1];v=np.exp(t-t.max(axis=-1,keepdims=True));return v/v.sum(axis=-1,keepdims=True)
        print('TV',np.abs(p(a)-p(b)).sum(axis=-1)*.5)
        print('agreed argmax',(p(a).argmax(-1)==p(b).argmax(-1)).sum(),'/12')
