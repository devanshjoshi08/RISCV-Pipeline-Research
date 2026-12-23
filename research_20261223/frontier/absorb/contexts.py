import re,os,json,textwrap,subprocess,hashlib
from pathlib import Path
work=Path('work');work.mkdir(exist_ok=True)
shake=work/'shake'
if not shake.exists():subprocess.run(['curl','-fsSL','--max-time','20','--max-filesize','1300000','https://raw.githubusercontent.com/karpathy/char-rnn/master/data/tinyshakespeare/input.txt','-o',str(shake)],check=True)
assert hashlib.sha256(shake.read_bytes()).hexdigest()=='86c4e6aa9db7c042ec79f339dcb96d42b0075e16b8fc2e86bf0ca57e2dc565ed'
samples={'dramatic':shake.read_text()[:7000],'cpp':(Path('../select/model.hh').read_text()+'\n')*3,'json':'\n'.join(json.dumps(dict(id=i,category=['blue','green','red'][i%3],lag=(37*i+5)%43))for i in range(512)), 'same':(' the'*4000)}
os.chdir('../select')
for name,bos in (('smol',0),('qwen',151643)):
 if name=='smol':
  s=Path('inputs.py').read_text();exec(textwrap.dedent(s[s.index(' m=json.load'):s.index(' for name,text')]))
  fn=tokens
 else:
  s=Path('qbuild.py').read_text();cache=Path('cache')
  exec(s[s.index('m=json.load'):s.index("with open('qcontexts")]);fn=encode
 with open('../absorb/'+name+'.txt','w') as f:
  for k,v in samples.items():
   ids=[bos]+fn(v.replace('\t','    '))[:1023];assert len(ids)==1024
   print(k,len(ids),*ids,file=f)
