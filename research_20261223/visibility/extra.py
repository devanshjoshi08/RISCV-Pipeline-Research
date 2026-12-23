"""Reproduce measured extensions from the baseline source and avoid changing old binaries."""
from pathlib import Path
import os,subprocess,hashlib
from build import D,W,root,build
def extend():
    if not (W/'ref.h').exists(): build()
    code=(D/'probe.cc').read_text()
    ref=(W/'ref.h').read_text()
    folder=W/'ext';folder.mkdir(exist_ok=True)
    def edit(old,new):
        nonlocal code
        assert code.count(old)==1,old
        code=code.replace(old,new)
    edit('RAW,HIT_RAW,COUNT','''RAW,HIT_RAW,
    PC_HIDDEN,PC_BOTH,PC_HITS,PC_SAMPLE,PC_SAT,PC_SELECT,
    LATE_ALL,LATE_SPLIT,LATE_TAG,CHANNEL,IGNORE_SC_GATE,ALL_IGNORE_GATE,
    BASE_HIDDEN,PC_WEAK,COUNT''')
    edit('int mode,delay,pack;','''int mode,delay,pack;
 bool pc_only()const {
     return (mode>=PC_HIDDEN&&mode<=PC_SELECT)||mode==BASE_HIDDEN||mode==PC_WEAK;
 }
 bool query_late()const {return mode==LATE_ALL||mode==LATE_SPLIT||mode==LATE_TAG;}
 bool train_uncovered()const{return pc_only()||query_late()||mode==ALL_IGNORE_GATE;}
 bool observe_both()const{return mode==PC_BOTH||mode==LATE_ALL||mode==ALL_IGNORE_GATE;}
 bool sample(const Edge& e)const{
    if(mode==PC_SAMPLE)return !(scramble(e.n)&15);
    if(mode==PC_SELECT)return (scramble(e.pc)&3)==0;
    return true;
 }''')
    edit('learn_sc=o.hit||mode==BOTH||mode==ALLOC||mode==ALL||mode==PLAIN;', '''bool unseen=!o.hit&&!e.tk;
       learn_sc=o.hit||mode==BOTH||mode==ALLOC||mode==ALL||mode==PLAIN||observe_both()||(unseen&&mode==LATE_SPLIT);''')
    edit('alloc_tage=(recover&&','alloc_tage=mode==IGNORE_SC_GATE||mode==ALL_IGNORE_GATE||mode==CHANNEL||(recover&&')
    edit('if(recover && mode==BASE){','''if((recover && (mode==BASE||mode==BASE_HIDDEN))||(unseen&&pc_only())){''')
    edit('bp.getbim();bp.baseupdate(true);continue;', '''bp.getbim();
         if(unseen&&mode==PC_SAT&&!btable[bp.BI].pred)continue;
         if(unseen&&mode==PC_WEAK&&BIM!=1&&BIM!=2)continue;
         bp.baseupdate(e.tk);continue;''')
    edit('if(recover&&mode!=ALL){','if((recover&&mode!=ALL)||(unseen&&(query_late()||mode==ALL_IGNORE_GATE))){')
    edit('may_train=!neg||mode==ALL;', 'may_train=!neg||mode==ALL||(train_uncovered()&&sample(e));')
    edit('mode==HIT_RAW||mode==FLAG)', 'mode==HIT_RAW||mode==FLAG||(mode==PC_HITS&&e.tk)||mode==CHANNEL)')
    edit('base_train+=may_train&&!o.hit&&e.tk&&mode==BASE;', 'base_train+=may_train&&!o.hit&&((e.tk&&(mode==BASE||mode==BASE_HIDDEN))||(neg&&pc_only()));')
    # Avoid a second copy in the tracked tree. Rebuild the extension in scratch.
    code=code.replace('../memory/cbp.h','memory/cbp.h').replace('../branches/refbp.h','branches/refbp.h')
    edit('vis::bp.setup();Seed=seed_key;', '''vis::bp.setup();Seed=seed_key;
 assert(btable[0].hyst==int(!getenv("STRONG_NT")));
 for(int k=1;k<=NHIST;k++)if(NOSKIP[k])assert(gtable[k][0].tag==(getenv("INIT_INVALID") ? ~0u : 0u));''')
    (folder/'probe.cc').write_text(code)
    # Optional poison of empty tags. This is a sensitivity check, not a hardware claim.
    assert ref.count('            tag = 0;')==1
    ref=ref.replace('            tag = 0;', '            static const uint empty=std::getenv("INIT_INVALID") ? ~0u : 0; tag = empty;')
    assert ref.count('            hyst = 1;')==1
    ref=ref.replace('            hyst = 1;', '            static const int init=std::getenv("STRONG_NT") ? 0 : 1; hyst = init;')
    assert ref.count('btable[i].hyst = 1;')==1
    ref=ref.replace('btable[i].hyst = 1;', 'static const int initial=std::getenv("STRONG_NT") ? 0 : 1; btable[i].hyst = initial;')
    (folder/'ref.h').write_text(ref)
    home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    cmd=[os.getenv('CXX','c++'),'-std=c++20','-fwrapv','-O3','-Deval_reference','-DTRACK_RANDOM','-I'+str(folder),'-I'+str(root),'-I'+str(root/'stability'),'-I'+home+'/include',folder/'probe.cc','-L'+home+'/lib','-lz','-o',folder/'probe']
    subprocess.run(cmd,check=True)
    print(*(hashlib.sha256(p.read_bytes()).hexdigest()for p in (folder/'ref.h',folder/'probe.cc',folder/'probe')))
if __name__=='__main__':extend()
