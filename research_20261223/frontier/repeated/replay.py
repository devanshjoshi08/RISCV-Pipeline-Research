from pathlib import Path
import subprocess,os
os.environ['VECLIB_MAXIMUM_THREADS']='1'
src=Path('../select/tree.cc').read_text().split(' void partial()')[0]+'};\n'
for a,b in [
 ('struct Node {','#include "compare.hh"\nstruct Node {'),
 ('    auto q=project','    roundBF(z);observe(l,"qkv",z,D);\n    auto q=project'),
 ('    rotate(q,base,D);rotate(k,base,K);','''    observe(l,"rawkey",k,K);
    rotate(q,base,D);rotate(k,base,K);
    roundBF(q);roundBF(k);roundBF(v);
    observe(l,"key",k,K);observe(l,"value",v,K);'''),
 ('    auto o=project','    roundBF(out);observe(l,"o",out,D);\n    auto o=project'),
 ('    auto g=project','    roundBF(z);observe(l,"up",z,D);\n    auto g=project'),
 ('    auto down=project','    roundBF(g);observe(l,"down",g,M);\n    auto down=project')]:
 assert a in src;src=src.replace(a,b)
d=Path('work');d.mkdir(exist_ok=True)
(d/'coincidence.cc').write_text(src+Path('driver.cc').read_text())
for name,inc in [('smol','../select'),('qwen','../select/cache/qbuild')]:
 subprocess.run(['c++','-O3','-std=c++20','-ffp-contract=off','-I.','-I'+inc,'work/coincidence.cc','-framework','Accelerate','-o','work/coincidence'],check=True)
 with open(name+'.tmp','w')as f:subprocess.run(['../repeated/work/coincidence'],check=True,stdout=f,cwd='../select')
 Path(name+'.tmp').replace(name+'.csv')
