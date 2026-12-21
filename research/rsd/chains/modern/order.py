"""Compare keyed execution with correctly ordered FIFO retirement for the non-idiom controls."""
import sys,shutil,subprocess
from pathlib import Path
build=Path(sys.argv[1]).resolve()
for mode,src in [('retire','base'),('execute','both')]:
    out=build/mode
    shutil.copytree(build/src,out)
    f=out/'cond_branch_predictor_interface.cc'
    s=f.read_text()
    def sub(a,b):
        global s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    sub('#include <cassert>',r'''#include <cassert>
#include <map>
#include <utility>
static std::map<uint64_t,std::pair<uint64_t,bool>> saved;
static unsigned peak=0, issued=0, trained=0;
static void matched(uint64_t seq_no,uint8_t piece,uint64_t pc,bool pred,bool fifo){
    auto it=saved.find((seq_no<<8)|piece);
    if(it==saved.end()||it->second.first!=pc||it->second.second!=pred||
       (fifo&&it!=saved.begin()))std::abort();
    saved.erase(it);
    trained++;
}''')
    sub('    return my_prediction;',r'''    if(!saved.emplace((seq_no<<8)|piece,std::make_pair(pc,my_prediction)).second)std::abort();
    peak=std::max(peak,unsigned(saved.size()));issued++;
    return my_prediction;''')
    call='            cond_predictor_impl.update(seq_no, piece, pc, _resolve_dir, my_prediction, _next_pc);'
    if mode=='retire':
        sub(call,'')
        marker='    const auto info = uop_tracker.notify_commit(seq_no, piece, _exec_info);'
        sub(marker,r'''    if(is_cond_br(_exec_info.dec_info.insn_class)){
        matched(seq_no,piece,pc,pred_dir,true);
        cond_predictor_impl.update(seq_no,piece,pc,_exec_info.taken.value(),pred_dir,_exec_info.next_pc);
    }
'''+marker)
    else:sub(call,'            matched(seq_no,piece,pc,pred_dir,false);\n'+call)
    sub('    cond_predictor_impl.terminate();',r'''    cond_predictor_impl.terminate();
    if(issued-trained!=saved.size())std::abort();
    auto *stats=fopen("identity.txt","w");
    if(!stats)std::abort();
    fprintf(stats,"%u %u %u %u\n",issued,trained,unsigned(saved.size()),peak);
    fclose(stats);''')
    f.write_text(s)
    with (out/'contest.log').open('wb') as log:
        subprocess.run(['c++','-O3','-std=c++17','-DNDEBUG','-DNO_IDIOT',
                        'cond_branch_predictor_interface.cc',*sorted((out/'idioms').glob('[a-z]*.cc')),
                        'lib/libcbp.a','-lz','-o','test'],cwd=out,stdout=log,stderr=subprocess.STDOUT,check=True)
    print('Built',mode,flush=True)
