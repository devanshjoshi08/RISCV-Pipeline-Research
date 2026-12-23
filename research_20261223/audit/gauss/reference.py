"""Independent unbatched FP64 NumPy reference. No checkpoint deserialization."""
import hashlib, math, numpy as np
from pathlib import Path
W={}
params=np.fromfile("cache/ema.f32",dtype="<f4")
for fields in Path("tensors.tsv").read_text().splitlines():
    name,offset,num,slot,shape,sha=fields.split()
    v=params[int(offset):int(offset)+int(num)].reshape(tuple(map(int,shape.split(","))))
    assert hashlib.sha256(v.tobytes()).hexdigest()==sha
    W[name]=v.astype(np.float64)
obs=np.fromfile("cache/obs.f32",dtype="<f4").astype(np.float64).reshape(-1,2,20)
def linear(x,key):
    return x@W[key+".weight"].T + W[key+".bias"]
def norm(x,key):
    return linear_norm(x,W[key+".weight"],W[key+".bias"])
def linear_norm(x,scale,bias):
    return (x-x.mean(-1,keepdims=True))/np.sqrt(x.var(-1,keepdims=True)+1e-5)*scale+bias
def attn(queries,memory,key):
    w=W[key+".in_proj_weight"].reshape(3,256,256)
    b=W[key+".in_proj_bias"].reshape(3,256)
    q,k,v=[(x@wi.T+bi).reshape(len(x),4,64).transpose(1,0,2)
        for x,wi,bi in zip([queries,memory,memory],w,b)]
    logits=q@np.swapaxes(k,-1,-2)/np.sqrt(k.shape[-1])
    n=len(memory)
    mask=np.triu(np.full((len(queries),n),-np.inf),k=1+(n==3))
    logits+=mask
    soft=np.exp(logits-logits.max(-1,keepdims=True))
    merged=(soft/soft.sum(-1,keepdims=True)@v).transpose(1,0,2).reshape(10,256)
    return linear(merged,key+".out_proj")
def evaluate(x,t,id):
    o=obs[id]*W["normalizer.params_dict.obs.scale"]+W["normalizer.params_dict.obs.offset"]
    freq=t*np.exp(np.linspace(0.,-math.log(1e4),128))
    cond=np.vstack((np.hstack((np.sin(freq),np.cos(freq))),linear(o,"model.cond_obs_emb")))+W["model.cond_pos_emb"][0]
    hidden=linear(cond,"model.encoder.0")
    mem=linear(hidden*np.tanh(np.logaddexp(hidden,0.)),"model.encoder.2")
    seq=linear(x.reshape(10,2),"model.input_emb")+W["model.pos_emb"][0]
    for layer in range(8):
        p=f"model.decoder.layers.{layer}."
        q=norm(seq,p+"norm1")
        seq+=attn(q,q,p+"self_attn")
        seq+=attn(norm(seq,p+"norm2"),mem,p+"multihead_attn")
        z=linear(norm(seq,p+"norm3"),p+"linear1")
        seq+=linear(z*0.5*(1+np.vectorize(math.erf)(z/math.sqrt(2))),p+"linear2")
    return linear(norm(seq,"model.ln_f"),"model.head").ravel()
print("id,t,max_abs,rmse,rel_l2")
for row in np.loadtxt("probe.csv",delimiter=","):
    id,t=map(int,row[:2])
    ref=evaluate(row[2:22],t,id)
    err=row[22:]-ref
    print(id,t,*[f"{v:.9g}" for v in (abs(err).max(),np.sqrt(np.mean(err**2)),np.linalg.norm(err)/np.linalg.norm(ref))],sep=",")
