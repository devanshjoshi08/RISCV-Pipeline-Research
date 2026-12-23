import subprocess,os
from pathlib import Path
os.environ['VECLIB_MAXIMUM_THREADS']='1'
src=Path('../select/tree.cc').read_text().split(' void partial()')[0]+'};\n'
src=src.replace('struct Node {','void roundBF(F& f){for(float& x:f)x=narrow(x);}\nstruct Node {')
for a,b in [('auto q=project','roundBF(z);auto q=project'),('rotate(k,base,K);','rotate(k,base,K);roundBF(q);roundBF(k);roundBF(v);'),('auto o=project','roundBF(out);auto o=project'),('auto g=project','roundBF(z);auto g=project'),('auto down=project','roundBF(g);auto down=project')]:
 assert src.count(a)==1;src=src.replace(a,b)
work=Path('work');work.mkdir(exist_ok=True)
p=work/'family.cc';p.write_text(src+Path('family.inc').read_text())
for model,inc in [('smol','../select'),('qwen','../select/cache/qbuild')]:
 subprocess.run(['c++','-std=c++20','-O3','-ffp-contract=off','-I'+inc,str(p),'-framework','Accelerate','-o','work/family'],check=True)
 with open(model+'.tmp','w')as f:subprocess.run(['../reserve/work/family'],cwd='../select',stdout=f,check=True)
 Path(model+'.tmp').replace(model+'.csv')
