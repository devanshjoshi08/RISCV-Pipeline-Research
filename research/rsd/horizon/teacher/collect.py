"""Collect compact per-conditional lifetimes from a pristine CBP source archive."""
from pathlib import Path
import hashlib,gzip,csv,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
source,work,early,late=map(lambda x:Path(x).resolve(),sys.argv[1:])
work.mkdir()
with subprocess.Popen(['git','-C',source,'archive','607496629452740887dc1b90a46834cc90dda1e0'],stdout=subprocess.PIPE) as p:
    subprocess.run(['tar','xf','-'],cwd=work,stdin=p.stdout,check=True)
    assert p.wait()==0
d=Path(__file__).resolve().parents[2]
i=work/'cond_branch_predictor_interface.cc'
s=i.read_text()
def add(a,b):
    global s
    assert s.count(a)==1
    s=s.replace(a,b)
add('#include <cassert>',r"""#include <cassert>
#include <cstdio>
#include <unordered_map>
#include <vector>
struct Label {uint64_t seq,pc,cycle,ex,slow,y;};
static std::vector<Label> labels;
static std::unordered_map<uint64_t,size_t> ids;""")
add('    return my_prediction;',r"""    assert(ids.emplace(seq_no,labels.size()).second);
    labels.push_back({seq_no,pc,pred_cycle,0,my_prediction,2});
    return my_prediction;""")
add('        cbp2016_tage_sc_l.history_update',r"""        auto &e=labels.at(ids.at(seq_no));
        assert(e.pc==pc && e.slow==pred_dir && e.y==2);
        e.y=resolve_dir;
        cbp2016_tage_sc_l.history_update""")
add('            cbp2016_tage_sc_l.update',r"""            auto &e=labels.at(ids.at(seq_no));
            assert(e.pc==pc && e.slow==pred_dir && e.y==_resolve_dir && !e.ex && execute_cycle>=e.cycle);
            e.ex=execute_cycle;
            cbp2016_tage_sc_l.update""")
add('    cbp2016_tage_sc_l.terminate();',r"""    FILE *f=fopen("labels.bin","wb"); assert(f);
    assert(fwrite(labels.data(),sizeof(Label),labels.size(),f)==labels.size());
    assert(!fclose(f));
    cbp2016_tage_sc_l.terminate();""")
i.write_text(s)
with (work/'build.log').open('wb') as f:
    subprocess.run(['make','-C','lib','-j2'],cwd=work,stdout=f,stderr=subprocess.STDOUT,check=True)
    subprocess.run(['c++','-std=c++17','-O3',i,'lib/libcbp.a','-lz','-o','test'],cwd=work,stdout=f,stderr=subprocess.STDOUT,check=True)
jobs=[]
for k,root,manifest in [('a',early,'cbp-time/windows.csv'),('b',late,'cbp-later/inputs.csv')]:
    for m in csv.DictReader((d/manifest).open()):
        g=m['group']
        path=root/(g+'.gz')
        assert hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest()==m['record_sha256']
        jobs.append((k+'_'+g,path))
def run(job):
    key,path=job
    dst=work/key
    dst.mkdir()
    with (dst/'sim.log').open('wb') as log:
        subprocess.run([work/'test','-E','400000',path],cwd=dst,stdout=log,stderr=subprocess.STDOUT,check=True)
    print(key,flush=True)
with ThreadPoolExecutor(int(os.getenv('JOBS','2'))) as pool:list(pool.map(run,jobs))
