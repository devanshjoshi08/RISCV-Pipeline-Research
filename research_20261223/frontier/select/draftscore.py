"""Recover exactly the original drafts' cumulative log probabilities."""
from pathlib import Path
import os,subprocess,hashlib
os.environ['VECLIB_MAXIMUM_THREADS']='1'
source=Path('tree.cc').read_text().replace('EXIT=D==576?25:19','EXIT=NL-1').replace('(beam?"beam":"binary")','(beam?"latebeam":"latebinary")').replace('move(','std::move(')
source=source.replace('ofstream f(path,ios::binary);','ofstream f(path+".replay",ios::binary);ofstream score(path+".score",ios::binary);')
source=source.replace('int p=nodes[u].parent;put','score.write((char*)&nodes[u].draft,sizeof(double));int p=nodes[u].parent;put')
assert 'score.write' in source
for tag in ('smol','qwen'):
 fn=Path('cache' if tag=='smol' else 'cache/qbuild','cumulative.cc')
 fn.write_text(source)
 subprocess.run(['c++','-std=c++20','-O3','-ffp-contract=off','-I.',str(fn),'-framework','Accelerate','-o','cache/cumulative'],check=True)
 for shape in ('beam','binary'):
  file=Path(f'cache/{tag}.late{shape}.tree')
  with open(str(file)+'.score.log','w')as f:
   subprocess.run(['cache/cumulative',shape],stderr=f,check=True)
  assert file.read_bytes()==Path(str(file)+'.replay').read_bytes()
  fp=Path(str(file)+'.score')
  print(hashlib.sha256(fp.read_bytes()).hexdigest(),fp)
