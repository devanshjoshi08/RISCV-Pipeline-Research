from pathlib import Path
import re,json,os,hashlib,textwrap
root=Path().absolute()
shake=Path('../absorb/work/shake')
assert hashlib.sha256(shake.read_bytes()).hexdigest()=='86c4e6aa9db7c042ec79f339dcb96d42b0075e16b8fc2e86bf0ca57e2dc565ed'
samples={}
for i in range(32):
 samples['text',i]=shake.read_text()[i*32000:i*32000+2400]
files=['model.hh','paths.cc','verify.cc','mpp.hh','tree.cc','proj.hh','batch.cc','screen.cc','forward.cc','fixed.metal','target.metal','speed.cc','timing.cc','mpp.mm','budget.mm','device.mm','gpu.mm','reject.mm','residual.mm','target.mm']
cpp='\n'.join((Path('../select')/k).read_text()for k in files)
cpp=cpp.encode('ascii','replace').decode().replace('\t','    ')
assert len(cpp)>64000,len(cpp)
for i in range(32):
 samples['cpp',i]=cpp[i*1900:i*1900+1900]
 samples['json',i]='\n'.join(json.dumps(dict(id=j,category=['red','gold','pine','blue','purple'][j%5],delta=(i+j*37)%71,ready=j%4==0))for j in range(i*111,i*111+48))
os.chdir('../select')
for name,bos in [('smol',0),('qwen',151643)]:
 if name=='smol':
  s=Path('inputs.py').read_text();exec(textwrap.dedent(s[s.index(' m=json.load'):s.index(' for name,text')]))
  fn=tokens
 else:
  s=Path('qbuild.py').read_text();cache=Path('cache')
  exec(s[s.index('m=json.load'):s.index("with open('qcontexts")]);fn=encode
 with open(root/(name+'.txt'),'w')as f:
  for (tag,i),txt in sorted(samples.items()):
   ids=[bos]+fn(txt)[:191];assert len(ids)==192
   print(tag,i,len(ids),*ids,file=f)
