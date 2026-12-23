import mdlm as m
from mdlm import torch,np,mask,bos,home
ids=torch.tensor([[bos]+[mask]*127,[(7*j+31)%mask if j%4==1 else mask for j in range(128)]])
ix=[0,1,2,3,64,127]
probe=np.load(home/'probe.npz')
saved=np.fromfile(home/'audit.ref',dtype='<f4')
ref={'h':saved[:12*768].reshape(2,6,768),'y':saved[12*768:-12*768].reshape(2,6,-1)}
read=m.read
print('matmul',torch.get_float32_matmul_precision())
for mode in ('FP32','FP64'):
    if mode=='FP64':
        m.read=lambda:{k:t.double() for k,t in read().items()}
        torch.set_default_dtype(torch.float64)
    model=m.MDLM()
    xs=[]
    default=model.norm
    def tap(k,x,b,a):
        if k.endswith('norm1') or k.endswith('norm_final'):
            xs.append(x[:,ix].numpy().copy())
        return default(k,x,b,a)
    model.norm=tap
    h=model.hidden(ids)
    y=model.head(h[:,ix])
    for name,t in [('h',h[:,ix]),('y',y)]:
        for lab,r in [('torch',ref),('mlx',probe)]:
            d=t.numpy()-r[name]
            print(mode,name,lab,'max',np.abs(d).max(),'rms',np.mean(d*d)**.5)
    if mode=='FP32':f32=np.stack(xs)
    else:
        f64=np.stack(xs)
        for i,d in enumerate(f32-f64):
            print('block',i,'max',np.abs(d).max(),'rms',np.mean(d*d)**.5,'norm ratio',np.linalg.norm(d)/np.linalg.norm(f64[i]))
    del model,t,h,y,default
np.savez(__file__.replace('precision.py','trajectory.tmp.npz'),fp32=f32,fp64=f64)
