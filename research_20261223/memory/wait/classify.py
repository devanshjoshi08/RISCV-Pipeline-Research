from pathlib import Path
import os,random,subprocess,sys
src=Path('.build/unused.S').read_text()
def build():
   for b in range(8):
      a=src.replace('    str x9,','    fmov d4,x9\n    str x9,').replace('    str x12,','    fmov d5,x12\n    str x12,')
      if b&1:a=a.replace('str x9,','str d4,')
      if b&2:a=a.replace('str x12,','str d5,')
      if b&4:a=a.replace('ldr x3,','ldr d3,').replace('mov x0,x3','fmov x0,d3')
      out=Path('.build')/f'simd{b}'
      out.with_suffix('.S').write_text(a)
      subprocess.run([os.getenv('CXX','c++'),'.build/edge.o',out.with_suffix('.S'),'-o',out],check=True)
def run(seed):
   modes=list(range(8));random.Random(seed).shuffle(modes)
   print(seed,modes)
   for b in modes:
      out=Path(sys.argv[1])/f'm5_class{b}_{seed}'
      with out.with_suffix('.csv').open('w')as f:subprocess.run([f'.build/simd{b}',str(seed)],stdout=f,check=True)
      with out.with_suffix('.txt').open('w')as f:subprocess.run([sys.executable,'-B','wait/check.py',out.with_suffix('.csv')],stdout=f,check=True)
if sys.argv[1]=='build':build()
else:
   for s in sys.argv[2:]:run(int(s))
