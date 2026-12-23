import os,subprocess
from pathlib import Path
os.environ['VECLIB_MAXIMUM_THREADS']='1'
src=Path('work/codes.cc').read_text().split(' auto h=tr.norm(x,tr.final);')[0]+'return 0;\n}\n'
a=Path('codes.hh').read_text()
a=a[:a.index('struct Work {')]+Path('pairing.hh').read_text()+a[a.index('static F imul'):]
src=src.replace('#include "codes.hh"',a)
Path('work/pairing.cc').write_text(src)
for name,inc in [('smol','../select'),('qwen','../select/cache/qbuild')]:
 subprocess.run(['c++','-O3','-std=c++20','-ffp-contract=off','-I.','-I'+inc,'work/pairing.cc','-framework','Accelerate','-o','work/pairing'],check=True)
 with open(name+'_pair.csv','w')as f:
  print('dim,layer,op,variant,width,out,n,group,metric,direct,diff,best,mixed,uses',file=f,flush=True)
  subprocess.run(['../repeated/work/pairing','8','8'],stdout=f,cwd='../select',check=True)
