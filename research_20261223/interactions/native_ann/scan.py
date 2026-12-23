import gzip,numpy as np,collections
x=np.fromfile('../memory/.build/ann/base.fvecs',dtype='f4').reshape(-1,129)[:65536,1:].astype('i')
with gzip.open('../memory/.build/ann/train.gz') as f:
    f.read(16);y=np.frombuffer(f.read(8192*784),dtype='u1').reshape(-1,784).astype('i')
for a in (x,y):
    mi,ma=a.min(0),a.max(0)
    width=(ma-mi)//16+1
    print(a.shape,'min',collections.Counter(mi),'width',collections.Counter(width))
    print(np.unique(ma,return_counts=True))
    print('norm',np.min((a*a).sum(1)),np.max((a*a).sum(1)))
    print('cross',np.min(((a>>4)*(a&15)).sum(1)),np.max(((a>>4)*(a&15)).sum(1)))
