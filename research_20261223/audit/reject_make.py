"""Use the archived model code only for generating immutable sampled proposal trees."""
from pathlib import Path
import os,subprocess,tempfile,hashlib,csv,sys
here=Path(__file__).resolve().parent
src=(here.parent/'frontier/select').resolve()
os.environ['VECLIB_MAXIMUM_THREADS']='1'
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['model','exit','width','size','target_sha256','draft_sha256','source_sha256'])
w=int(sys.argv[1]) if len(sys.argv)>1 else 2
assert w in (2,4)
depth=5 if w==2 else 3
for model in ['smol','qwen']:
    root=src/'cache'
    build=root if model=='smol' else root/'qbuild'
    for late in [False,True]:
        tag='late' if late else 'early'
        name='reject_%s_%s_%d'%(model,tag,w)
        with tempfile.TemporaryDirectory(dir=here)as d:
            d=Path(d)
            original=(build/'late.cc' if late else (src if model=='smol'else build)/'tree.cc').read_text()
            code='#include "reject_rng.hh"\n'+original
            a=code.index('    vector<int> widths=');b=code.index('    for(int width:widths)',a)
            code=code[:a]+f'''    vector<int> widths{{{','.join(str(w**i) for i in range(1,depth+1))}}};
    vector<vector<uint64_t>> hashes(16, vector<uint64_t>({sum(w**i for i in range(depth+1))}));
'''+code[b:]
            a=code.index('        for(int sid=0;sid<ctx.size();sid++)')
            b=code.index('        partial();',a)
            code=code[:a]+'''        for(int sid=0;sid<ctx.size();sid++){
            vector<int> following;
            for(int u:wave[sid]){
                const float* a=logits.data()+p++*V;
                int parent=nodes[u].local;
                hashes[sid][parent]=rejection::digest(a,V);
                auto kids=rejection::sample(a,V,sid,parent,SIDE);
                for(int tok:kids)following.push_back(add(u,tok,sid,0,true));
            }
            assert(following.size()==width);
            wave[sid]=std::move(following);
        }
'''.replace('SIDE',str(w))+code[b:]
            a=code.index('    auto h=');code=code[:a]+'''    auto hpen=norm(mid,final);
'''+code[a:]
            key='    ofstream f(path,ios::binary);';assert code.count(key)==1
            code=code.replace(key,'''    ofstream f("target.tree",ios::binary);
    ofstream draft("pen.draft",ios::binary);assert(draft);
''')
            key='       for(int u:ids[i]){';assert code.count(key)==1
            code=code.replace(key,key+'''
          uint64_t hash=hashes[i][nodes[u].local];draft.write((char*)&hash,8);
          draft.write((char*)(hpen.data()+u*D),4*D);''')
            source=d/'sample.cc';source.write_text(code)
            subprocess.run(['c++','-O3','-std=c++20','-ffp-contract=off','-Wno-deprecated-declarations','-I'+str(here),'-I'+str(src if model=='smol' else build),source,'-framework','Accelerate','-o',d/'probe'],check=True,cwd=here)
            # Place only read-only input symlinks in the private work tree.
            cwd=d/'work'/'select';cwd.mkdir(parents=True)
            for k in ['cache','contexts.txt','qcontexts.txt']:(cwd/k).symlink_to(src/k)
            (d/'scratch').symlink_to(here.parent/'scratch')
            subprocess.run([d/'probe','binary'],check=True,cwd=cwd)
            tar=(cwd/'target.tree').read_bytes();draft=(cwd/'pen.draft').read_bytes()
            assert len(tar)==16+16*8+len(draft)
            (here/(name+'.tree')).write_bytes(tar);(here/(name+'.draft')).write_bytes(draft)
            out.writerow([model,tag,w,len(tar)+len(draft),hashlib.sha256(tar).hexdigest(),hashlib.sha256(draft).hexdigest(),hashlib.sha256(original.encode()).hexdigest()])
            sys.stdout.flush()
