"""Run live on a_int, in a new scratch directory only."""
from pathlib import Path
import argparse, gzip, hashlib, shutil, subprocess
if not __debug__: raise RuntimeError("Run with assertions")
p=argparse.ArgumentParser(description=__doc__)
for name in ('retire_build','a_int_gz','scratch'):
    p.add_argument(name,type=lambda v: Path(v).resolve())
args=p.parse_args()
d=Path(__file__).resolve().parent
out=args.scratch
if out.exists(): raise FileExistsError(out)
def H(data): return hashlib.sha256(data).hexdigest()
assert H(gzip.decompress(args.a_int_gz.read_bytes()))=='1db048160d09e1c4e3a68701599b84a27fe1fdff4bb58711244aebd58bd69988'
for name,sha in [
    ('my_cond_branch_predictor.h','ebc03aaf414f1da62d55e827492f386f3a29149c34c721725c224e177b9ff67c'),
    ('idioms/perceptron.h','805a377e8fecfb738b798c7f2e1660924f2eb9e47ca6d1414d4a044f807d097c'),
    ('cond_branch_predictor_interface.cc','98c605eeed9db59ff7481a6d2e6925a1de4ce07eeac48a72f11b41daf62a56cd')]:
    assert H((args.retire_build/name).read_bytes())==sha,name
shutil.copytree(args.retire_build,out,ignore=shutil.ignore_patterns('test','*.log'))
shutil.copyfile(d/'replay.hpp',out/'idioms'/'replay.hpp')
def edit(name,pairs):
    f=out/name
    s=f.read_text()
    for a,b in pairs:
        assert s.count(a)==1,a
        s=s.replace(a,b)
    f.write_text(s)
edit('cond_branch_predictor_interface.cc',[
    ('matched(seq_no,piece,pc,pred_dir,true);',
     'matched(seq_no,piece,pc,pred_dir,true); replay_tick=commit_cycle; replay_seq=seq_no;')])
edit('my_cond_branch_predictor.h',[
    ('pred_infos.erase(pred_hist_key);','const bool oldTage=p.tagePred; pred_infos.erase(pred_hist_key);'),
    ('perceptron->onBranchCommit(tage_ok','perceptron->onBranchCommit(PC,oldTage,nextPC>PC,tage_ok')])
edit('idioms/perceptron.h',[
    ('#pragma once','#pragma once\n#include "replay.hpp"\nstatic uint64_t replay_tick, replay_seq;'),
    ('void onBranchCommit(bool','void onBranchCommit(uint64_t pc, bool oldTage, bool forward, bool'),
    ('pendingUpdates.pop_front();', '''pendingUpdates.pop_front();
            if (pc!=up.branchPC || forward!=up.isForward || up.featureIndices.size()!=11) std::abort();
            static OrderedHistory history;
            auto predicted=history.addresses(pc,taken,forward,oldTage);
            const int pos[4]={6,8,9,10};
            uint64_t record[8]={replay_seq,replay_tick,pc,
                              uint64_t(taken+2*forward+4*oldTage)};
            for (unsigned k=0;k<4;k++) {
                auto &idx=up.featureIndices[pos[k]];
                record[4+k]=idx; // original full hash, before any substitution
                if (predicted[k]!=idx) std::abort();
                idx=predicted[k] & (k<2 ? 8191 : 4095);
            }'''),
    ('if (prediction != taken || should_train) {','''record[3]|=uint64_t(prediction!=taken || should_train)<<3;
            static auto stream=std::fopen("audit.bin","wb");
            if (!stream || std::fwrite(record,sizeof(record),1,stream)!=1) std::abort();
            if (prediction != taken || should_train) {''')])
with (out/'build.log').open('wb') as f:
    subprocess.run(['c++','-O3','-std=c++17','-DNDEBUG','-DNO_IDIOT',
                    'cond_branch_predictor_interface.cc',*sorted((out/'idioms').glob('[a-z]*.cc')),
                    'lib/libcbp.a','-lz','-o','replay'],cwd=out,stdout=f,stderr=subprocess.STDOUT,check=True)
with (out/'sim.log').open('wb') as f:
    subprocess.run([out/'replay','-E','400000',args.a_int_gz],cwd=out,stdout=f,stderr=subprocess.STDOUT,check=True)
print('Live addresses matched. Audit in',out)
