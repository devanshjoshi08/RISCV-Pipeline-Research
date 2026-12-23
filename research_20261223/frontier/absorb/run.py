import subprocess,os
from pathlib import Path
os.environ['VECLIB_MAXIMUM_THREADS']='1'
src=Path('../select/tree.cc').read_text().split(' void partial()')[0]+'};\n'
for a,b in [
 ('struct Node {','#include "observe.hh"\nvoid roundBF(F& f){for(float& x:f)x=narrow(x);}\nstruct Node {'),
 ('    auto q=project','    roundBF(z);\n    auto q=project'),
 ('    rotate(q,base,D);rotate(k,base,K);','''    rotate(q,base,D);rotate(k,base,K);
    roundBF(q);roundBF(k);roundBF(v);'''),
 ('         }\n      }\n    }\n    auto o=project','''         }
         measure(nodes[i+base].owner,h,chain,score,norm,vs[l],&out[i*D+h*A]);
      }
    }
    roundBF(out);
    auto o=project'''),
 ('    auto g=project','    roundBF(z);\n    auto g=project'),
 ('    auto down=project','    roundBF(g);\n    auto down=project')]:
 assert src.count(a)==1;src=src.replace(a,b)
d=Path('work');d.mkdir(exist_ok=True)
(d/'replay.cc').write_text(src+Path('run.cc').read_text())
for name,inc in [('smol','../select'),('qwen','../select/cache/qbuild')]:
 subprocess.run(['c++','-O3','-std=c++20','-ffp-contract=off','-I.','-I'+inc,'work/replay.cc','-framework','Accelerate','-o','work/replay'],check=True)
 with open(name+'.tmp','w')as f:subprocess.run(['../absorb/work/replay'],check=True,stdout=f,cwd='../select')
 Path(name+'.tmp').replace(name+'.csv')
