"""Scale and expert holdout for frozen wire.csv. Byte ranges from immutable public model revisions."""
from pathlib import Path
import csv,json,hashlib,struct,subprocess,sys,re
SRC={
 's135':('HuggingFaceTB/SmolLM2-135M','93efa2f097d58c2a74874c7e644dbc9b0cee75a2'),
 'm7':('mistralai/Mistral-7B-Instruct-v0.3','c170c708c41dac9275d15a8fff4eca08d52bab71'),
 'q14':('Qwen/Qwen3-14B','40c069824f4251a91eefaf281ebe4c544efd3e18'),
 'o32':('allenai/Olmo-3-1125-32B','c2b61dae89a1ad10e4ad5653d0e46b590902607b'),
 'm46':('mistralai/Mixtral-8x7B-Instruct-v0.1','602298b38fe326f77cfaa480a57cd0494aaf3bfb'),
 'q72':('Qwen/Qwen2.5-72B-Instruct','495f39366efef23836d0cfae4fbe635880d2be31'),
}
def get(m,fname,cachekey,start=None,size=None):
 p=Path('cache',cachekey)
 if not p.exists():
  src,rev=SRC[m];url=f'https://huggingface.co/{src}/resolve/{rev}/{fname}'
  cmd=['curl','-fsSL','--max-time','30','--retry','2','--retry-delay','1','--max-filesize',str(size or (2<<20))]
  if start is not None:cmd+=['-r',f'{start}-{start+size-1}']
  p.write_bytes(subprocess.check_output(cmd+[url]))
 b=p.read_bytes()
 assert size is None or len(b)==size
 return b
def run(models):
 out=csv.writer(sys.stdout,lineterminator='\n');out.writerow('model,layer,tensor,shard,dtype,rows,cols,offset,length,key,sha256'.split(','))
 for m in models:
  h={}
  def header(shard):
   if shard not in h:
    b=get(m,shard,f'{m}.{shard}.h',0,131072)
    n=struct.unpack('<Q',b[:8])[0]+8
    if n>len(b):b=get(m,shard,f'{m}.{shard}.hx',0,n)
    h[shard]=n,json.loads(b[8:n])
   return h[shard]
  if m=='s135':
   d=header('model.safetensors')[1]; index={k:'model.safetensors' for k in d}
  else:index=json.loads(get(m,'model.safetensors.index.json',m+'.index.json'))['weight_map']
  layers=1+max(int(k.split('.')[2]) for k in index if re.match(r'model\.layers\.\d+\.',k))
  print(m,layers,list(index)[:5],file=sys.stderr,flush=True)
  ordinary=['mlp.down_proj','self_attn.q_proj','mlp.gate_proj','self_attn.o_proj','mlp.up_proj']
  if m=='m46':ordinary=['block_sparse_moe.experts.0.w2','self_attn.q_proj','block_sparse_moe.experts.3.w1','self_attn.o_proj','block_sparse_moe.experts.7.w3']
  for j,name in enumerate(ordinary):
    l=round((layers-1)*(j+0.5)/5)
    tensor=f'model.layers.{l}.{name}.weight';shard=index[tensor]
    hsize,d=header(shard)
    desc=d[tensor];assert desc['dtype']=='BF16'
    a,b=desc['data_offsets'];r,c=desc['shape'];assert b-a==2*r*c
    n=min(524288,(b-a)//1024*1024)
    key=f'{m}.{l}.{name}.bf16'
    # Stable off-center picks to sample locations distinct from discovery windows.
    blocks=(b-a-n)//1024+1
    start=hsize+a+int.from_bytes(hashlib.sha256(key.encode()).digest()[:8],'little')%blocks*1024
    print(m,key,shard,start,n,file=sys.stderr,flush=True)
    blob=get(m,shard,key,start,n)
    out.writerow([m,l,tensor,shard,desc['dtype'],r,c,start,n,key,hashlib.sha256(blob).hexdigest()]);sys.stdout.flush()
if __name__=='__main__':
 Path('cache').mkdir(exist_ok=True)
 run(sys.argv[1:] or list(SRC))
