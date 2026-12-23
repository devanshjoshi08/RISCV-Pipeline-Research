"""Independent dense teacher forcing for public Tiny model, numeric codes only.
No imported model code, synthesis, decoding or audio output.
"""
from pathlib import Path
import sys, math, json, ast, struct, hashlib
import torch
import torch.nn.functional as f
import numpy as np
from safetensors import safe_open
from tokenizers import Tokenizer
torch.set_num_threads(1);torch.set_grad_enabled(False)
torch.set_float32_matmul_precision('highest')
root=Path('../../scratch/parler')
cfg=json.loads((root/'config.json').read_bytes());d=cfg['decoder'];text=cfg['text_encoder']
assert not cfg['prompt_cross_attention'] and not d['rope_embeddings'] and d['activation_function']=='gelu'
assert (d['num_codebooks'],d['hidden_size'],d['num_attention_heads'],d['vocab_size'],d['num_hidden_layers'])==(9,1024,16,1088,14)
w={}
with safe_open(root/'model.safetensors',framework='pt')as source:
 for name in source.keys():
  if not name.startswith('audio_encoder.'):w[name]=source.get_tensor(name)
tok=Tokenizer.from_file(str(root/'tokenizer.json'))
def assigned(name):
 tree=ast.parse(Path('../../transfer/inputs.py').read_text())
 return next(ast.literal_eval(line.value) for line in tree.body if isinstance(line,ast.Assign) and line.targets[0].id==name)
prompts,styles=assigned('prompts'),assigned('styles')
def tokens(s):
 ids=tok.encode(s).ids
 assert ids[-1]==1 and ids.count(1)==1
 return torch.tensor(ids)
def project(x,k):return f.linear(x,w[k+'.weight'],w.get(k+'.bias'))
def style_hidden(s):
 s=tokens(s);x=w['text_encoder.shared.weight'][s];n=len(s)
 def split(t):return t.reshape(n,6,64).transpose(0,1)
 def scale(x,k):
  return x*torch.rsqrt(x.square().mean(-1,keepdim=True)+1.e-6)*w[k+'.weight']
 # T5 bidirectional relative bucket. Memory index minus query index.
 delta=torch.arange(n)[None,:]-torch.arange(n)[:,None]
 a=delta.abs()
 hi=torch.floor(torch.log(a.clamp(min=8).float()/8)/math.log(16)*8).long()+8
 bucket=16*(delta>0).long()+torch.where(a<8,a,hi.clamp(max=15))
 base='text_encoder.encoder.'
 posbias=w[base+'block.0.layer.0.SelfAttention.relative_attention_bias.weight'][bucket].permute(2,0,1)
 for i in range(text['num_layers']):
  pre=base+f'block.{i}.layer.'
  z=scale(x,pre+'0.layer_norm')
  q,k,v=[split(project(z,pre+'0.SelfAttention.'+key)) for key in 'qkv']
  attn=(q@k.transpose(-1,-2)+posbias).softmax(-1)@v
  x=x+project(attn.transpose(0,1).reshape(n,-1),pre+'0.SelfAttention.o')
  z=scale(x,pre+'1.layer_norm');key=pre+'1.DenseReluDense.'
  gated=f.gelu(project(z,key+'wi_0'),approximate='tanh')*project(z,key+'wi_1')
  x=x+project(gated,key+'wo')
 return project(scale(x,base+'final_layer_norm'),'enc_to_dec_proj')
def conditioning():
 with (root/'cond.bin').open('rb') as stream:
  n,=struct.unpack('<i',stream.read(4));assert n==len(prompts)==24
  seen={};diff=[]
  for i,prompt in enumerate(prompts):
   na,nb=struct.unpack('<ii',stream.read(8))
   given_a=torch.from_numpy(np.fromfile(stream,dtype='<f4',count=na*1024)).view(na,-1)
   given_b=torch.from_numpy(np.fromfile(stream,dtype='<f4',count=nb*1024)).view(nb,-1)
   a=w['embed_prompts.weight'][tokens(prompt)]
   if (idx:=i%len(styles)) not in seen:seen[idx]=style_hidden(styles[idx])
   b=seen[idx]
   assert a.shape==given_a.shape and b.shape==given_b.shape and torch.equal(a,given_a)
   err=float((b-given_b).abs().max());diff.append(err)
   yield a,b,given_b
  assert not stream.read(1)
  print('condition',n,'prompt_exact',True,'max_voice_abs',max(diff),flush=True)
def attend(x,m,p,causal):
 def heads(a):return a.reshape(len(a),16,64).transpose(0,1)
 q,k,v=(heads(project(u,p+'.'+name+'_proj')) for u,name in [(x,'q'),(m,'k'),(m,'v')])
 scores=(q/8)@k.transpose(-1,-2)
 if causal:scores=scores.masked_fill(torch.ones_like(scores,dtype=torch.bool).triu(1),-torch.inf)
 h=(scores.softmax(-1)@v).transpose(0,1).reshape(len(x),-1)
 return project(h,p+'.out_proj')
def norm(x,p):return f.layer_norm(x,(1024,),w[p+'.weight'],w[p+'.bias'],1.e-5)
def forward(prompt,voice,ids,shift=0):
 prefix='decoder.model.decoder.'
 embedded=sum(w[prefix+f'embed_tokens.{i}.weight'][ids[:,i]] for i in range(9))
 x=torch.cat((prompt,embedded))
 n=len(x)
 x=x+w[prefix+'embed_positions.weights'][shift:shift+n]
 for i in range(14):
  p=prefix+f'layers.{i}.'
  z=norm(x,p+'self_attn_layer_norm')
  x=x+attend(z,z,p+'self_attn',True)
  z=norm(x,p+'encoder_attn_layer_norm')
  x=x+attend(z,voice,p+'encoder_attn',False)
  z=norm(x,p+'final_layer_norm')
  x=x+project(f.gelu(project(z,p+'fc1')),p+'fc2')
 y=norm(x,prefix+'layer_norm')[len(prompt):]
 return torch.stack([project(y,'decoder.lm_heads.'+str(h)) for h in range(9)],dim=1)
def report(path,cond,nmax):
 with path.open('rb')as fbin:
  n,T,H,V=struct.unpack('<4i',fbin.read(16));print('shape',n,T,H,V,flush=True)
  assert H==9 and V==1024
  count=n*H
  dt=np.dtype([('input','<i4',(n,H)),('logits','<f4',(n,H,V))])
  data=np.fromfile(fbin,dtype=dt,count=T)
  assert len(data)==T and not fbin.read(1)
 xx=torch.tensor(data['input'].copy(),dtype=torch.long);yy=torch.tensor(data['logits'].copy())
 bos=torch.arange(T)[:,None,None]<=torch.arange(H)[None,None,:]
 assert torch.equal(xx==1025,bos.expand_as(xx))
 assert torch.all((xx==1025)|((xx>=0)&(xx<V)))
 print('mask_bos_match',n*T*H)
 for i in range(min(n,nmax)):
  for check in ['given','manual'] if i==0 else ['given']:
   a,b,c=cond[i]
   logits=forward(a,b if check=='manual' else c,xx[:,i])
   reference=yy[:,i];pred=logits[:,:,:V]
   diff=(pred-reference).abs()
   tv=.5*(pred.double().softmax(-1)-reference.double().softmax(-1)).abs().sum(-1)
   rem=logits.double().softmax(-1)[...,V:].sum(-1)
   eos=logits.double().softmax(-1)[...,V]
   coin=logits.topk(50,dim=-1).indices>=V
   future=xx[:,i].clone()
   if i==0 and check=='given':
    future[T//2:]=(future[T//2:]+17)%V
    prior=forward(a,c,future)
    print('future_perturb',float((prior[:T//2]-logits[:T//2]).abs().max()),'suffix_changes',int((prior[T//2:]!=logits[T//2:]).sum()))
    print('wrong_pos_shift1',float((forward(a,c,xx[:,i],1)[:,:,:V]-reference).abs().mean()))
   print('case',i,check,'abs_max',float(diff.max()),'abs_mean',float(diff.mean()),'top1flips',int((reference.argmax(-1)!=pred.argmax(-1)).sum()),'tv_max',float(tv.max()),'tv_mean',float(tv.mean()),'extra_mass_max',float(rem.max()),'eos_max',float(eos.max()),'extra_top50',int(coin.sum()),flush=True)
condition=list(conditioning())
for name in sys.argv[1:]:report(root/name,condition,4)
