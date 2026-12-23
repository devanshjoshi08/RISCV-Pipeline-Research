from pathlib import Path
import subprocess,os,sys
src=Path('.build/edge7.S').read_text()
a=src.replace('add x3,x3,#1','add x3,x9,#1')
assert a!=src
for key,p in [('unused',a),('unused4',a.replace('ldr x3,','ldr w3,')),('used4',src.replace('ldr x3,','ldr w3,'))]:
   path=Path('.build')/key
   path.with_suffix('.S').write_text(p)
   subprocess.run([os.getenv('CXX','c++'),'.build/edge.o',path.with_suffix('.S'),'-o',path],check=True)
   for seed in ['982134','7331']:
      name=Path(sys.argv[1])/f'm5_{key}_{seed}'
      with name.with_suffix('.csv').open('w') as f:subprocess.run([path,seed],stdout=f,check=True)
      with name.with_suffix('.txt').open('w') as f:subprocess.run([sys.executable,'-B','wait/check.py',name.with_suffix('.csv')],stdout=f,check=True)
