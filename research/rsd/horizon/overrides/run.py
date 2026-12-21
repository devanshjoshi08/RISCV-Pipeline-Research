from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv,gzip,hashlib,os,subprocess,sys,tarfile
d=Path(__file__).resolve().parent
rsd=d.parents[1]
source,work,early,late=map(lambda x:Path(x).resolve(),sys.argv[1:])
work.mkdir()
with subprocess.Popen(['git','-C',source,'archive','607496629452740887dc1b90a46834cc90dda1e0'],stdout=subprocess.PIPE) as p:
    subprocess.run(['tar','xf','-'],cwd=work,stdin=p.stdout,check=True)
    assert p.wait()==0
path=work/'cbp2016_tage_sc_l.h'
s=path.read_text()
def add(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
add('#define LOGL 5',r"""#include <unordered_map>
#include <cassert>
#include <cstdlib>
struct Correction {
    int mode=std::atoi(std::getenv("POLICY"));
    unsigned skip=std::atoi(std::getenv("SKIP"));
    std::unordered_map<uint64_t,unsigned> flags;
    unsigned n=0,changed=0,fix=0,harm=0,wrong=0;
    unsigned eligible=0,stable=0,allow=0;
    bool persists=false,score=false;
} testSC;
#define LOGL 5""")
add('            return pred_taken;\n        }\n\n\n        void history_update',r"""            if(pred_time_predict) {
                auto &x=testSC;
                auto key=get_unique_inst_id(seq_no,piece);
                bool scored=++x.n>x.skip;
                bool changed=pred_taken!=pred_inter;
                x.changed+=scored&&changed;
                assert(x.flags.emplace(key, unsigned(pred_taken)+2*changed+4*scored).second);
            }
            return pred_taken;
        }


        void history_update""")
add('            // remove checkpointed hist',r"""            auto &x=testSC;
            const unsigned tag=x.flags.at(pred_hist_key);
            x.flags.erase(pred_hist_key);
            assert(predDir==bool(tag&1));
            x.persists=(tag&2)&&predDir==resolveDir;
            x.score=tag&4;
            // remove checkpointed hist""")
add("""            if (pred_taken == resolveDir)
                if ((MYRANDOM () & 31) != 0)
                    ALLOC = false;""",r"""            if (pred_taken == resolveDir) {
                const unsigned r=MYRANDOM()&31;
                bool keep=r==0;
                if (ALLOC && pred_taken!=pred_inter) {
                    auto &x=testSC;
                    if(x.mode==1 && x.persists) keep=true;
                    if(x.mode==2) keep=true;
                    if(x.mode==3 && !x.persists) keep=true;
                    if(x.mode==4) keep=r<16;
                    if(x.mode==5) keep=false;
                    x.eligible+=x.score;
                    x.stable+=x.score&&x.persists;
                    x.allow+=x.score&&keep;
                }
                if(!keep) ALLOC=false;
            }""")
add('            //HistoryUpdate (PC, brtype, taken, nextPC, active_hist.phist', """            const auto tag=testSC.flags.at(get_unique_inst_id(seq_no,piece));
            assert(pred_taken==bool(tag&1));
            if(tag&4) {
                testSC.fix+=(tag&2)&&pred_taken==taken;
                testSC.harm+=(tag&2)&&pred_taken!=taken;
                testSC.wrong+=pred_taken!=taken;
            }
            //HistoryUpdate (PC, brtype, taken, nextPC, active_hist.phist""")
add('void terminate()\n        {',r"""void terminate()
        {
            const auto &x=testSC;
            assert(x.flags.size()==pred_time_histories.size());
            std::cerr<<"SC "<<x.mode<<" "<<x.n-x.skip<<" "<<x.changed<<" "<<x.fix<<" "<<x.harm<<" "<<x.wrong<<" "<<x.eligible<<" "<<x.stable<<" "<<x.allow<<" "<<x.flags.size()<<"\n";""")
path.write_text(s)
with (work/'build.log').open('wb') as f:
    subprocess.run(['make','-C','lib','-j2'],cwd=work,stdout=f,stderr=subprocess.STDOUT,check=True)
    subprocess.run(['c++','-std=c++17','-O3','cond_branch_predictor_interface.cc','lib/libcbp.a','-lz','-o','test'],cwd=work,stdout=f,stderr=subprocess.STDOUT,check=True)
jobs=[]
for k,root,manifest in [('a',early,'external/reader.csv'),('b',late,'cbp-later/inputs.csv')]:
    for m in csv.DictReader((rsd/manifest).open()):
        g=m['group']
        if g.startswith("sample_"):continue
        path=root/(g+'.gz')
        ref=next(r for r in csv.DictReader((rsd/'cbp-time/windows.csv').open()) if r['group']==g) if k=='a' else m
        assert hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest()==ref['record_sha256']
        for mode in range(6):jobs.append((k,g,path,m['warmup_conditional'],str(mode)))
def run(job):
    k,g,path,skip,mode=job
    loc=work/(k+'_'+g+'_'+mode)
    loc.mkdir()
    with (loc/'sim.log').open('wb') as f:
        subprocess.run([work/'test','-E','400000',path],cwd=loc,env=dict(os.environ,SKIP=skip,POLICY=mode),stdout=f,stderr=subprocess.STDOUT,check=True)
    print(loc.name,flush=True)
with ThreadPoolExecutor(int(os.getenv('JOBS','3'))) as pool:list(pool.map(run,jobs))
