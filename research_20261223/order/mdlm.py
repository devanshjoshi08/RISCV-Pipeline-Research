"""MDLM OWT inference with independent state gathering and selectable output projection."""
import mlx.core as mx
import numpy as np
from pathlib import Path
import math
from tokenizers import Tokenizer
work=Path(__file__).resolve().parents[1]/'scratch'/'order'
D,A,K,L,V,MASK,BOS=768,12,64,12,50258,50257,50256
class Denoiser:
    def __init__(self,half=False):
        w=mx.load(str(work/'model.safetensors'))
        self.dtype=mx.float16 if half else mx.float32
        def get(k):return w['backbone.'+k]
        def linear(k,x):return x@get(k+'.weight').T+get(k+'.bias')
        def cast(x):return x.astype(self.dtype)
        def silu(x):return x*mx.sigmoid(x)
        # Time-independent checkpoint always feeds time = zero.
        zero=mx.concatenate([mx.ones((1,128)),mx.zeros((1,128))],axis=-1)
        c=silu(linear('sigma_map.mlp.2',silu(linear('sigma_map.mlp.0',zero))))
        self.embed=cast(get('vocab_embed.embedding'))
        self.blocks=[]
        for i in range(L):
            s=f'blocks.{i}.'
            mod=tuple(mx.split(cast(linear(s+'adaLN_modulation',c)),6,axis=-1))
            def part(k):return cast(get(s+k))
            n1,n2=part('norm1.weight'),part('norm2.weight')
            mat=tuple(part(k+'.weight')for k in ('attn_qkv','attn_out','mlp.0','mlp.2'))
            self.blocks.append((n1,n2,mod,mat,part('mlp.0.bias'),part('mlp.2.bias')))
        self.last=(cast(get('output_layer.norm_final.weight')),*mx.split(cast(linear('output_layer.adaLN_modulation',c)),2,axis=-1))
        self.head=cast(get('output_layer.linear.weight'))
        self.bias=cast(get('output_layer.linear.bias'))
        angle=mx.arange(1024)[:,None]*get('rotary_emb.inv_freq')[None,:]
        self.co,self.si=cast(mx.cos(angle)),cast(mx.sin(angle))
        mx.eval(self.blocks,self.last,self.head,self.bias,self.co,self.si,self.embed)
    def __call__(self,ids,manual=0,track=None):
        b,n=ids.shape
        x=self.embed[ids]
        co,si=self.co[:n],self.si[:n]
        def rope(t):
            a,h=mx.split(t,2,axis=-1)
            return mx.concatenate([a*co-h*si,h*co+a*si],axis=-1)
        def norm(x,w,off,fac):
            if manual&2:
                d=x-mx.mean(x,axis=-1,keepdims=True)
                z=d*mx.rsqrt(mx.mean(d*d,axis=-1,keepdims=True)+1e-5)*w
            else:z=mx.fast.layer_norm(x,w,None,eps=1e-5)
            return z*(1+fac)+off
        for w1,w2,(s1,a1,g1,s2,a2,g2),(qkv,out,u,v),up,vb in self.blocks:
            y=norm(x,w1,s1,a1)@qkv.T
            q,k,h=mx.split(y.reshape(b,n,3,A,K).transpose(2,0,3,1,4),3,axis=0)
            if manual&1:
                a=mx.softmax((rope(q[0])@rope(k[0]).swapaxes(-1,-2))*.125,axis=-1,precise=True)@h[0]
            else:a=mx.fast.scaled_dot_product_attention(rope(q[0]),rope(k[0]),h[0],scale=.125)
            x=x+(a.transpose(0,2,1,3).reshape(b,n,D)@out.T)*g1
            z=mx.addmm(up,norm(x,w2,s2,a2),u.T)
            m=z*.5*(1+mx.tanh(.7978845608028654*(z+.044715*z*z*z)))
            x=x+mx.addmm(vb,m,v.T)*g2
            if track is not None:track.append(x)
        return norm(x,*self.last)
    def project(self,x):
        return mx.addmm(self.bias,x,self.head.T).astype(mx.float32)
    def scores(self,x):
        return self.project(x)[...,:MASK]
def cases():
    return np.array([[BOS]+[MASK]*127,[(7*j+31)%MASK if j%4==1 else MASK for j in range(128)]],dtype=np.int32)
def test():
    import sys
    m=Denoiser('--half'in sys.argv)
    ids=mx.array(cases())
    h=m(ids)
    y=m.project(h)
    mx.eval(y)
    pick=[0,1,2,3,64,127]
    z=h[:,mx.array(pick)]
    t=m.project(z)
    mx.eval(t)
    a=np.array(y)[:,pick]
    print(a.shape,a.max(),a.min(),'gather max abs',np.max(np.abs(a-np.array(t))),np.argmax(a[...,:MASK],axis=-1))
    np.savez(work/('probe16.npz'if '--half'in sys.argv else 'probe.npz'),h=np.array(z),y=a)
if __name__=='__main__':test()
