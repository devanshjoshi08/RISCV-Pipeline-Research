from mdlm import *
def probs(y):
    v=y[...,:MASK].astype(float)
    a=np.exp(v-v.max(-1,keepdims=True))
    return a/a.sum(-1,keepdims=True)
def check():
    with (work/'audit.ref').open('rb')as f:
        h,y,r=[np.fromfile(f,np.float32,12*k).reshape(2,6,k)for k in [D,V,D]]
        assert not f.read(1)
    p=probs(y)
    for low in [False,True]:
        model=Denoiser(low)
        for flags in [0,1,2,3]:
            if low and flags:continue
            rows=[]
            j=mx.array([0,1,2,3,64,127])
            a=model(mx.array(cases()),manual=flags,track=rows)[:,j]
            b=model.project(a);mx.eval(b)
            vals=np.array(b);q=probs(vals)
            tv=.5*np.sum(np.abs(p-q),axis=-1)
            print('fp',16 if low else 32,'manual',flags,'max_abs',np.max(np.abs(np.array(a)-h)),np.max(np.abs(vals-y)),'max_mean_TV',tv.max(),tv.mean(),'flips',np.sum(p.argmax(-1)!=q.argmax(-1)),flush=True)
            if not low:np.stack([np.array(z)for z in rows]).tofile(work/f'mlx{flags}.bin')
if __name__=='__main__':check()
