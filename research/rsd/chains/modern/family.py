"""Isolate the perceptron in an auxiliary smaller diagnostic."""
from pathlib import Path
import sys,shutil,subprocess
build=Path(sys.argv[1]).resolve()
out=build/'mpp'
shutil.copytree(build/'both',out)
def sub(p,a,b):
    s=p.read_text()
    assert s.count(a)==1,a
    p.write_text(s.replace(a,b))
h=out/'idioms/perceptron.h'
sub(h,'size_t mask = ~(1 << idx);','uint64_t mask = ~(uint64_t(1) << idx);')
sub(h,'mask = (taken << idx);','mask = (uint64_t(taken) << idx);')
f=out/'cond_branch_predictor_interface.cc'
s=f.read_text()
s=s.replace('cbp2016_tage_sc_l.predict(seq_no, piece, pc);','{false,0};')
s='\n'.join(line for line in s.splitlines() if 'cbp2016_tage_sc_l.' not in line or '#include' in line)+'\n'
assert 'cbp2016_tage_sc_l.' not in s.replace('cbp2016_tage_sc_l.h','')
f.write_text(s)
p=out/'my_cond_branch_predictor.h'
s=p.read_text()
start=s.index('            bool percPred = score')
end=s.index('        void history_update',start)
s=s[:start]+'''            bool answer = score >= 1;
            pred_infos.emplace(get_unique_inst_id(seq_no,piece), PredInfo{answer,answer,score,0});
            return answer;
        }

'''+s[end:]
p.write_text(s)
sub(p,'perceptron->onBranchCommit(pred_hist_key,PC,tage_ok ^ perc_ok, resolveDir);',
    'perceptron->onBranchCommit(pred_hist_key,PC,false, resolveDir);')
with (out/'contest.log').open('wb') as log:
    subprocess.run(['c++','-O3','-std=c++17','-DNDEBUG','-DNO_IDIOT',
                    'cond_branch_predictor_interface.cc',*sorted((out/'idioms').glob('[a-z]*.cc')),
                    'lib/libcbp.a','-lz','-o','test'],cwd=out,stdout=log,stderr=subprocess.STDOUT,check=True)
