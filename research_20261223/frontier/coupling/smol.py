from pathlib import Path
import subprocess,struct,hashlib,json
out=Path('../../scratch/traces/frontier_select/smol360.safetensors');out.parent.mkdir(exist_ok=True,parents=True)
local=Path('work');local.mkdir(exist_ok=True)
base='https://huggingface.co/HuggingFaceTB/SmolLM2-360M/resolve/f8027fd0eaeea54caa13c31d31b9fdc459c38b49/'
for part,p,max_size,digest in [
 ('config.json',local/'360.json',1024,''),
 ('tokenizer.json',local/'360.bpe',2140000,'9ca9acddb6525a194ec8ac7a87f24fbba7232a9a15ffa1af0c1224fcd888e47c'),
 ('model.safetensors',out,723674912,'7aaff6661428bed033abba9522bec81938678642cca3181fe752b6ca9e1e540f')]:
 if not p.exists():
  tmp=p.with_suffix('.download')
  subprocess.run(['curl','-fsSL','--retry','2','--max-time','240','--max-filesize',str(max_size),base+part,'-o',str(tmp)],check=True)
  with tmp.open('rb')as f:s=hashlib.file_digest(f,'sha256').hexdigest()
  if digest:assert digest==s,(part,s)
  tmp.replace(p)
 with p.open('rb')as f:s=hashlib.file_digest(f,'sha256').hexdigest()
 if digest:assert s==digest
 print(part,s,flush=True)
c=json.loads((local/'360.json').read_text())
assert (c['hidden_size'],c['intermediate_size'],c['num_attention_heads'],c['num_key_value_heads'],c['vocab_size'],c['num_hidden_layers'],c['rms_norm_eps'],c['rope_theta'])==(960,2560,15,5,49152,32,1e-5,100000.)
with out.open('rb')as f:
 size=struct.unpack('<Q',f.read(8))[0]
 cfg=json.loads(f.read(size))
with open('work/360.tsv','w')as f:
 for k,v in cfg.items():
  if k.startswith('__'):continue
  assert v['dtype']=='BF16'
  a,b=v['data_offsets']
  print(k,a+8+size,(b-a)//2,file=f)
h=Path('../select/proj.hh').read_text()
for a,b in [('D=576, K=192, A=64, V=49152, M=1536','D=960, K=320, A=64, V=49152, M=2560'),('cache/model.safetensors',str(out)),('cache/weights.tsv','../coupling/work/360.tsv')]:
 assert a in h;h=h.replace(a,b)
Path('work/360').mkdir(exist_ok=True)
Path('work/360/proj.hh').write_text(h)
