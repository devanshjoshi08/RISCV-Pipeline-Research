"""Replicate the frozen SmolLM pilot in a separate Qwen transfer build."""
from inputs import samples
from pathlib import Path
import re,hashlib,struct,json,subprocess
cache=Path('cache'); dst=cache/'qbuild';dst.mkdir(exist_ok=True)
pref='https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/7ae557604adf67be50417f59c2c2f167def9a775/'
w=Path('../../scratch/traces/frontier_select/qwen.safetensors')
w.parent.mkdir(exist_ok=True,parents=True)
for name,file,n,digest in [
 ('model.safetensors',w,988097824,'fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe'),
 ('config.json',cache/'q.config.json',100000,'18e18afcaccafade98daf13a54092927904649e1dd4eba8299ab717d5d94ff45'),
 ('tokenizer.json',cache/'q.tokenizer.json',10000000,'c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539')]:
 if not file.exists():subprocess.run(['curl','-fsSL','--max-time','240','--max-filesize',str(n),pref+name,'-o',str(file)],check=True)
 with file.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest
with w.open('rb')as f:
 size=struct.unpack('<Q',f.read(8))[0]
 d=json.loads(f.read(size))
with open(cache/'q.weights.tsv','w')as f:
 for k,v in d.items():
  if k.startswith('__'):continue
  assert v['dtype']=='BF16'
  a,b=v['data_offsets']
  print(k,a+8+size,(b-a)//2,file=f)
m=json.load(open(cache/'q.tokenizer.json'))['model']
ranks={tuple(x.split(' ')):i for i,x in enumerate(m['merges'])}
pat=r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\nA-Za-z0-9]?[A-Za-z]+|[0-9]| ?[^\sA-Za-z0-9]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+"
def encode(text):
 out=[]
 assert text.isascii()
 for w in re.findall(pat,text):
  seq=list(w.replace(' ','Ġ').replace('\n','Ċ'))
  while len(seq)>1:
   r,pair=min((ranks.get(pair,10**8),pair)for pair in zip(seq,seq[1:]))
   if r==10**8:break
   q=[];i=0
   while i<len(seq):
    if tuple(seq[i:i+2])==pair:q.append(''.join(pair));i+=2
    else:q.append(seq[i]);i+=1
   seq=q
  out+=seq
 assert ''.join(out).replace('Ġ',' ').replace('Ċ','\n')==text
 return [m['vocab'][x]for x in out]
with open('qcontexts.txt','w')as f:
 for name,txt in samples.items():
  ids=[151643]+encode(txt)
  print(name,len(ids),*ids,file=f)
def patch(file,replacements):
 s=Path(file).read_text()
 for a,b in replacements:
  assert a in s
  s=s.replace(a,b)
 (dst/file).write_text(s)
patch('proj.hh',[
 ('D=576, K=192, A=64, V=49152, M=1536','D=896, K=128, A=64, V=151936, M=4864'),
 ('cache/model.safetensors',str(w)),('cache/weights.tsv','cache/q.weights.tsv'),('contexts.txt','qcontexts.txt'),
 ('directory.at(key+".weight")','directory.at(key.ends_with(".bias")?key:key+".weight")')])
patch('forward.cc',[
 ('1e-5f','1e-6f'),('100000.f','1000000.f'),('l<30','l<24'),('cache/hidden.f32','cache/q.hidden.f32'),
 ('return mul(a,m.read(tag+name,din*dout),n,din,dout);','''auto r=mul(a,m.read(tag+name,din*dout),n,din,dout);
            if(name=="self_attn.q_proj"||name=="self_attn.k_proj"||name=="self_attn.v_proj"){
                auto b=m.read(tag+name+".bias",dout);
                for(int j=0;j<n;j++)for(int k=0;k<dout;k++)r[j*dout+k]+=b[k];
            }
            return r;''')])
patch('screen.cc',[('cache/hidden.f32','cache/q.hidden.f32')])
patch('cert.hh',[]);patch('batch.cc',[])
