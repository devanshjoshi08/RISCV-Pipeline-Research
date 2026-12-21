"""Additional 2x2 controls. Keep the unmodified PIP source and executable."""
import sys,shutil,subprocess
from pathlib import Path
d=Path(sys.argv[1]).resolve()
def replace(p,a,b):
    data=p.read_text()
    assert data.count(a)==1,a
    p.write_text(data.replace(a,b))
for name in ['key','base','both']:
    out=d/name
    shutil.copytree(d/'pip',out)
    f=out/'my_cond_branch_predictor.h'
    h=out/'idioms/perceptron.h'
    if name!='base':
        replace(h,'std::deque<PendingUpdate> pendingUpdates;', 'std::unordered_map<uint64_t,PendingUpdate> pendingUpdates;')
        replace(h,'void onSpecBranch(uint64_t pc,','void onSpecBranch(uint64_t id,uint64_t pc,')
        replace(h,'pendingUpdates.push_back(std::move(u));',
                 'if (!pendingUpdates.emplace(id,std::move(u)).second) std::abort();')
        replace(h,'void onBranchCommit(bool disagreedWithTage,','void onBranchCommit(uint64_t id,uint64_t pc,bool disagreedWithTage,')
        replace(h,'PendingUpdate up = std::move(pendingUpdates.front());\n            pendingUpdates.pop_front();',
                '''auto it=pendingUpdates.find(id);
            if(it==pendingUpdates.end()||it->second.branchPC!=pc) std::abort();
            PendingUpdate up=std::move(it->second);
            pendingUpdates.erase(it);''')
        replace(f,'perceptron->onSpecBranch(PC,','perceptron->onSpecBranch(get_unique_inst_id(seq_no,piece),PC,')
        replace(f,'perceptron->onBranchCommit(tage_ok','perceptron->onBranchCommit(pred_hist_key,PC,tage_ok')
    with (out/'contest.log').open('wb') as log:
        subprocess.run(['c++','-O3','-std=c++17','-DNDEBUG',*(['-DNO_IDIOT'] if name!='key' else []),
                        'cond_branch_predictor_interface.cc',*sorted((out/'idioms').glob('[a-z]*.cc')),
                        'lib/libcbp.a','-lz','-o','test'],cwd=out,stdout=log,stderr=subprocess.STDOUT,check=True)
    print('Built',name,flush=True)
