"""Pinned model ranges for testing exact BF16 exponent layouts."""
from slices import *
SOURCES.update({
 'bq25': ('Qwen/Qwen2.5-1.5B-Instruct','989aa7980e4cf806f80c7fef2b1adb7bc71aa306'),
 'btiny': ('TinyLlama/TinyLlama-1.1B-Chat-v1.0','fe8a4ea1ffedaf415f4da2f062534de366a451e6'),
 'bsmol': ('HuggingFaceTB/SmolLM2-1.7B-Instruct','31b70e2e869a7173562077fd711b654946d38674'),
 'bolmo': ('allenai/OLMo-2-0425-1B-Instruct','48d788eca847d4d7548f375ad03d3c9312f6139e'),
 'bfalcon': ('tiiuae/Falcon3-1B-Instruct','28ba2251970a01dd1edc7ba7dad2eb71216ccfdf'),
})
def bf(sel,out):
 Path('cache').mkdir(exist_ok=True)
 c=csv.writer(out,lineterminator='\n')
 c.writerow('model,layer,shape,nrow,ncol,dtype,offset,length,key,sha256'.split(','))
 for m in sel:
  head,sh=readrange(m+'.head',m,0,1<<18)
  length=struct.unpack('<Q',head[:8])[0]+8
  assert length<=len(head)
  d=json.loads(head[8:length])
  layers=1+max(int(k.split('.')[2]) for k in d if re.match(r'model\.layers\.\d+\.',k))
  for j,shape in enumerate(('mlp.down_proj','self_attn.q_proj','mlp.gate_proj','self_attn.o_proj','mlp.up_proj')):
   layer=round((layers-1)*(j+0.5)/5)
   k=f'model.layers.{layer}.{shape}.weight'
   obj=d[k]
   print(m,k,obj,file=sys.stderr,flush=True)
   assert obj['dtype']=='BF16'
   nrow,ncol=obj['shape']
   size=1<<19
   start=obj['data_offsets'][0]
   assert obj['data_offsets'][1]-start==nrow*ncol*2>=size
   off=length+start+((nrow*ncol-size//2)//2//128)*256
   key=f'{m}.{layer}.{shape}.bf16'
   data,sh=readrange(key,m,off,size)
   c.writerow((m,layer,shape,nrow,ncol,obj['dtype'],off,size,key,sh))
   out.flush()
def inspect(file):
 for d in csv.DictReader(open(file)):
  assert hashlib.sha256(Path('cache',d['key']).read_bytes()).hexdigest()==d['sha256']
  print(d['key'],int(d['length'])//2)
if __name__=='__main__':
 if sys.argv[1:] and sys.argv[1]=='panel': inspect(sys.argv[2] if len(sys.argv)>2 else 'bf16.csv')
 else: bf(sys.argv[1:] or [k for k in SOURCES if k.startswith('b')],sys.stdout)
