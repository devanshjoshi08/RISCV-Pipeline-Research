from pathlib import Path
import json,struct,hashlib,subprocess,csv
root=Path('work');root.mkdir(exist_ok=True)
cache=Path('../../scratch/traces/frontier_select/music');cache.mkdir(exist_ok=True,parents=True)
url='https://huggingface.co/facebook/musicgen-stereo-small/resolve/3a110c0092820d470372c880c5ea06ce21a78ddd/'
def fetch(file,lo=0,hi=0):
 p=root/file if not hi or lo==0 else cache/file
 if not p.exists():
  args=['curl','-fsSL','--retry','2','--max-time','70']
  tmp=p.with_suffix('.tmp')
  if hi:args.extend(['--range',f'{lo}-{hi-1}','--max-filesize',str(hi-lo)])
  args.extend([url+('model.safetensors'if hi else file),'-o',str(tmp)])
  subprocess.run(args,check=True)
  if hi:assert tmp.stat().st_size==hi-lo
  tmp.replace(p)
 return p
for k in ['config.json','generation_config.json']:fetch(k)
with fetch('header',0,262144).open('rb')as f:
 n,=struct.unpack('<Q',f.read(8));h=json.loads(f.read(n))
parts=[]
for k,x in h.items():
 if not k.startswith('decoder.')or '.encoder_attn' in k:continue
 assert x['dtype']=='F16'
 a,b=x['data_offsets'];a+=8+n;b+=8+n
 if not parts or parts[-1][1]!=a:parts.append([a,b,[]])
 parts[-1][1]=b;parts[-1][2].append((k,a,b))
print('ranges',len(parts),'bytes',sum(b-a for a,b,_ in parts),flush=True)
meta=Path('parts.csv');record=list(csv.reader(meta.open()))if meta.exists()else []
checks=[]
with (root/'weights.tsv').open('w')as o:
 for i,(a,b,entries)in enumerate(parts):
  path=fetch(f'decoder.{i:02}.bin',a,b)
  with path.open('rb')as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
  rec=list(map(str,(i,a,b,digest)))
  if record:assert rec==record[i]
  checks.append(rec);print(i,b-a,digest[:12],flush=True)
  for k,x,y in entries:print(k,str(path),x-a,(y-x)//2,file=o)
if not record:
 with meta.open('w')as f:csv.writer(f).writerows(checks)
