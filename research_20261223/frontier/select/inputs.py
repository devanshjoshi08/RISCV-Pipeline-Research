"""Deterministic synthetic contexts, pinned public SmolLM2 byte BPE and safetensors indices."""
import hashlib,struct,json,re,subprocess
from pathlib import Path
src='https://huggingface.co/HuggingFaceTB/SmolLM2-135M/resolve/93efa2f097d58c2a74874c7e644dbc9b0cee75a2/'
manifest={'config.json':'1d556eab73b69c7f11f64c557a2f9c6f440bd4c6b89bb2584a6b498c92603843','model.safetensors':'80521b40281d6ce74e35c9282c22539e75aa0ac8578892b2a59955ef78d55da1','tokenizer.json':'9ca9acddb6525a194ec8ac7a87f24fbba7232a9a15ffa1af0c1224fcd888e47c'}
samples={
 'prose':"A pair of small birds landed near the patio just before sunset. The older bird followed the edge of the stone wall, while the younger one searched the yellow grass.",
 'science':"The speed of sound in air depends on temperature and humidity. When the temperature increases, the average speed of the gas molecules increases and the sound wave travels",
 'code':"def median(values):\n    data = sorted(values)\n    n = len(data)\n    if n % 2 == 1:\n        return data[n // 2]\n    return",
 'arithmetic':"The first six odd numbers are 1, 3, 5, 7, 9 and 11. The sum of the first six odd numbers is 36. The sum of the first seven odd numbers is",
 'repeat':"blue green red yellow blue green red yellow blue green red yellow blue green red yellow blue green red yellow blue green red yellow blue green red yellow blue green red yellow",
 'dialog':"Hi there, do you remember what time the train leaves tomorrow? I packed my suitcase last night, but the tickets are still in the",
 'data':"year,region,units\n2019,north,14\n2020,south,15\n2021,north,18\n2022,south,27\n2023,north,",
 'noisy':"v7_MkPR/TX//12h ti88.2 algebrz k lm! $807. 9xyzQ e#1!!ifp 4lxi^",
}
def prepare():
 Path('cache').mkdir(exist_ok=True)
 for name,digest in manifest.items():
  p=Path('cache',name)
  if not p.exists():subprocess.run(['curl','-fsSL','--retry','2','--max-time','120','--max-filesize','269060552',src+name,'-o',str(p)],check=True)
  with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest
 with open('cache/model.safetensors','rb')as f:
  size=struct.unpack('<Q',f.read(8))[0]
  d=json.loads(f.read(size))
 with open('cache/weights.tsv','w')as f:
  for k,v in d.items():
   if k.startswith('__'):continue
   assert v['dtype']=='BF16'
   a,b=v['data_offsets']
   print(k,a+8+size,(b-a)//2,file=f)
 m=json.load(open('cache/tokenizer.json'))['model']
 ranks={tuple(x.split(' ')):i for i,x in enumerate(m['merges'])}
 def split(text):
  assert text.isascii()
  for part in re.findall(r'[0-9]|[^0-9]+',text):
   if part.isdigit():yield part;continue
   yield from re.findall(r"'s|'t|'re|'ve|'m|'ll|'d| ?[a-zA-Z]+| ?[^\sa-zA-Z0-9]+|\s+(?!\S)|\s+",part)
 def tokens(text):
  out=[]
  assert ''.join(split(text))==text
  for w in split(text):
   seq=list(w.replace(' ','Ġ').replace('\n','Ċ'))
   while len(seq)>1:
    r,pair=min((ranks.get(pair,10**8),pair) for pair in zip(seq,seq[1:]))
    if r==10**8:break
    q=[];i=0
    while i<len(seq):
     if tuple(seq[i:i+2])==pair:q.append(''.join(pair));i+=2
     else:q.append(seq[i]);i+=1
    seq=q
   out+=seq
  assert ''.join(out).replace('Ġ',' ').replace('Ċ','\n')==text
  return [m['vocab'][x]for x in out]
 for name,text in samples.items():
  ids=[0]+tokens(text)
  print(name,len(ids),*ids)
if __name__=='__main__':prepare()
