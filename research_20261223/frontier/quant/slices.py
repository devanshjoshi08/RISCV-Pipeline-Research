"""Deterministic public model byte-range samples. No PyTorch, tokenizer or model code execution."""
import subprocess,struct,json,hashlib,re,csv,sys
from pathlib import Path
SOURCES = {
 'q25': ('Qwen/Qwen2.5-1.5B-Instruct-AWQ','3ecffa0ceb27851800f45519bab9c457a04405e1'),
 'tiny': ('TheBloke/TinyLlama-1.1B-Chat-v1.0-AWQ','2e78382c2b2faaea451c75e11f8df72ddd2d1e39'),
 'mistral': ('TheBloke/Mistral-7B-Instruct-v0.2-AWQ','f970a2bb89d5c2f9d217dc337f39e24625d6462a'),
 'q3': ('Qwen/Qwen3-4B-AWQ','74d4bd2bd4bff9cafc9345221320bffb08b406a3'),
}
def readrange(key, model, first, nbytes):
 assert nbytes <= 2*1024**2
 dst=Path('cache') / key
 if not dst.exists():
  src, rev = SOURCES[model]
  url='https://huggingface.co/'+src+'/resolve/'+rev+'/model.safetensors'
  s=subprocess.run(['curl','--retry','3','--retry-delay','1','-fsSL','--range',f'{first}-{first+nbytes-1}','--max-time','30','--max-filesize',str(nbytes),url],capture_output=True,check=True)
  assert len(s.stdout)==nbytes
  dst.write_bytes(s.stdout)
 blob=dst.read_bytes()
 assert len(blob)==nbytes
 return blob,hashlib.sha256(blob).hexdigest()
def run(sel,out):
 Path('cache').mkdir(exist_ok=True)
 c=csv.writer(out,lineterminator='\n')
 c.writerow('model,layer,shape,ngroup,group_first,nout,tensor,dtype,offset,length,key,sha256'.split(','))
 for m in sel:
  head,sh=readrange(m+'.head',m,0,1<<18)
  length=struct.unpack('<Q',head[:8])[0]+8
  assert length<=len(head)
  d=json.loads(head[8:length])
  layers=1+max(int(k.split('.')[2]) for k in d if re.match(r'model\.layers\.\d+\.',k))
  for j,shape in enumerate(('mlp.down_proj','self_attn.q_proj','mlp.gate_proj','self_attn.o_proj','mlp.up_proj')):
   layer=round((layers-1)*(j+0.5)/5)
   prefix=f'model.layers.{layer}.{shape}.'
   ww,zz,ss=(d[prefix+s] for s in ('qweight','qzeros','scales'))
   k,n8=ww['shape']
   assert k%128==0 and ww['dtype']=='I32'
   assert zz['shape']==[k//128,n8] and zz['dtype']=='I32'
   assert ss['shape']==[k//128,n8*8] and ss['dtype'] in ('F16','BF16')
   g=max(1,min(k//128,524288//(n8*4*128)))
   g0=(k//128-g)//2
   print(m,layer,shape,g,g0,n8*8,file=sys.stderr,flush=True)
   for tensor,obj,unit in [('qweight',ww,n8*4*128),('qzeros',zz,n8*4),('scales',ss,n8*8*2)]:
    off=length+obj['data_offsets'][0]+g0*unit
    size=unit*g
    assert off+size<=length+obj['data_offsets'][1]
    key=f'{m}.{layer}.{shape}.{tensor}'
    data,sh=readrange(key,m,off,size)
    c.writerow((m,layer,shape,g,g0,n8*8,tensor,obj['dtype'],off,size,key,sh))
    out.flush()
if __name__=='__main__': run(sys.argv[1:] or list(SOURCES),sys.stdout)
