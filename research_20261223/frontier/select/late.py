from pathlib import Path
import subprocess,os
os.environ['VECLIB_MAXIMUM_THREADS']='1'
s=Path('tree.cc').read_text().replace('EXIT=D==576?25:19','EXIT=NL-1').replace('(beam?"beam":"binary")','(beam?"latebeam":"latebinary")').replace('move(','std::move(')
for tag in ['smol','qwen']:
 src='cache/late.cc' if tag=='smol' else 'cache/qbuild/late.cc'
 Path(src).write_text(s)
 subprocess.run(['c++','-std=c++20','-O3','-ffp-contract=off','-I.',src,'-framework','Accelerate','-o','cache/late'],check=True)
 for kind in ('binary','beam'):
  with open(f'cache/{tag}.late{kind}.log','w')as f:subprocess.run(['cache/late',kind],stderr=f,check=True)
