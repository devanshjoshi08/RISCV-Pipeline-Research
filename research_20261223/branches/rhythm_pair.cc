#define RHYTHM_LIB
#include "rhythm.cc"
#include "timing.h"
int main(int argc,char**argv){
 assert(argc==6);
 runs::Predictor r(64,atoi(argv[3]));r.idtag=argv[4];
 bool pip=atoi(argv[2])==1;
 if(pip){
    stream(argv[1],[&](const Timed&e,int n,int seq){
      if(e.kind()!=3)return;
      Control c{e.pc,0,n,COND,e.taken()};
      r.at(c,{e.pred(),0,0});
    });
 }else{
    BranchInput in(argv[1],0,2400000);
    Reference bp(64);
    for(auto&e:in.ctrl){
      auto g=bp.at(e.unfold(),e.n);if(atoi(argv[5]))g.confidence=0;
      if(e.type==COND)r.at(e,g);
    }
 }
 r.report(argv[4]);
}
