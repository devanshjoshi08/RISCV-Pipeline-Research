"""Independent CPU reference on MDLM FP32 tensors. Never imports remote code."""
import json,sys,mmap,hashlib
from pathlib import Path
import torch
from torch.nn import functional as F
import numpy as np
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.set_grad_enabled(False)
home=Path(__file__).resolve().parents[2]/'scratch'/'order'
mask=50257;bos=50256
def read():
    with open(home/'model.safetensors','rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()=='47149e73f7552f39ea9776dbe74d925d25237bcf2ed2e2ec03cdff9d51c82aa4'
        m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_COPY)
    h=int.from_bytes(m[:8],'little')
    keys=json.loads(m[8:8+h])
    w={}
    for k,r in keys.items():
        if k=='__metadata__':continue
        assert k.startswith('backbone.') and r['dtype']=='F32'
        lo,hi=r['data_offsets']
        w[k[9:]]=torch.frombuffer(m,dtype=torch.float32,offset=8+h+lo,count=(hi-lo)//4).view(r['shape'])
    assert len(w)==131
    return w
class MDLM:
    def __init__(self):
        self.w=read()
        cfg=json.loads((home/'config.json').read_bytes())
        assert not cfg['time_conditioning'] and cfg['hidden_dim']==768 and cfg['n_heads']==cfg['n_blocks']==12
        u=torch.cat([torch.ones(128),torch.zeros(128)])[None]
        c=F.silu(self.linear('sigma_map.mlp.2',F.silu(self.linear('sigma_map.mlp.0',u))))
        self.mod=[self.linear(f'blocks.{i}.adaLN_modulation',c).chunk(6,-1) for i in range(12)]
        self.post=self.linear('output_layer.adaLN_modulation',c).chunk(2,-1)
    def linear(self,k,x):return F.linear(x,self.w[k+'.weight'],self.w.get(k+'.bias'))
    def norm(self,k,x,b,a):return (F.layer_norm(x,(768,),eps=1e-5)*self.w[k+'.weight'])*(1+a)+b
    def hidden(self,ids,return_raw=False):
        w=self.w;B,T=ids.shape
        x=w['vocab_embed.embedding'][ids]
        phi=torch.arange(T,dtype=x.dtype).outer(w['rotary_emb.inv_freq'])
        co=phi.cos()[None,None];si=phi.sin()[None,None]
        def rope(v):
            a,b=v.chunk(2,-1)
            return torch.cat([a*co-b*si,b*co+a*si],dim=-1)
        for i,(ab,aa,ag,mb,ma,mg) in enumerate(self.mod):
            b=f'blocks.{i}.'
            z=self.norm(b+'norm1',x,ab,aa)
            q,k,v=self.linear(b+'attn_qkv',z).view(B,T,3,12,64).permute(2,0,3,1,4)
            a=(rope(q)@rope(k).transpose(-1,-2))*.125
            z=(a.softmax(-1)@v).transpose(1,2).reshape(B,T,768)
            x=x+self.linear(b+'attn_out',z)*ag
            z=self.norm(b+'norm2',x,mb,ma)
            z=self.linear(b+'mlp.2',F.gelu(self.linear(b+'mlp.0',z),approximate='tanh'))
            x=x+mg*z
        y=self.norm('output_layer.norm_final',x,*self.post)
        return (x,y) if return_raw else y
    def head(self,h):return self.linear('output_layer.linear',h)
def reference():
    model=MDLM()
    ids=torch.tensor([[bos]+[mask]*127,[(7*j+31)%mask if j%4==1 else mask for j in range(128)]])
    indices=[0,1,2,3,64,127]
    raw,h=model.hidden(ids,True)
    logits=model.head(h)
    assert all(torch.isfinite(t).all() for t in (raw,h,logits))
    with open(home/'audit.ref','wb') as f:
        for t in (h,logits,raw):
            t=t[:,indices].contiguous()
            f.write(t.numpy().tobytes())
            print(t.shape,float(t.sum()),float(t.abs().max()),t[0,0,:4])
    print(torch.__version__,sys.version,hashlib.sha256((home/'audit.ref').read_bytes()).hexdigest())
if __name__=='__main__':reference()
