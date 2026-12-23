from pathlib import Path
import subprocess,os
os.environ['VECLIB_MAXIMUM_THREADS']='1'
src=Path('../select/tree.cc').read_text()
assert src.count('    auto h=move(mid);')==1
a,b=src.index('        for(int sid=0;sid<ctx.size();sid++)'),src.index('        partial();',src.index('        for(int sid=0;sid<ctx.size();sid++)'))
src=src[:a]+'''        for(int sid=0;sid<ctx.size();sid++){
            vector<int> following;
            for(int u:wave[sid]){
                auto ids=rejection::sample(logits.data()+p++*V,V,sid,nodes[u].local,2);
                for(int tok:ids)following.push_back(add(u,tok,sid,0,true));
            }
            assert(following.size()==width);
            wave[sid]=std::move(following);
        }
'''+src[b:]
a=src.index('    auto h=move(mid);')
src='#include "reject_rng.hh"\n#include <iomanip>\n'+src[:a]+Path('confidence.inc').read_text()
p=Path('work/confidence.cc');p.write_text(src)
for name,inc in [('smol','../select'),('qwen','../select/cache/qbuild')]:
 subprocess.run(['c++','-O3','-std=c++20','-ffp-contract=off','-Wno-deprecated-declarations','-I../../audit','-I'+inc,str(p),'-framework','Accelerate','-o','work/confidence'],check=True)
 with open(name+'_conf.tmp','w')as f:subprocess.run(['../routing/work/confidence'],check=True,cwd='../select',stdout=f)
 Path(name+'_conf.tmp').replace(name+'_conf.csv')
