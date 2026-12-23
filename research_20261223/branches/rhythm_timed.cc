#define RHYTHM_LIB
#include "rhythm.cc"
#include "timing.h"
int main(int argc,char**argv){
 assert(argc==5);
 array<runs::Predictor,3> pred{runs::Predictor(64,atoi(argv[2])),runs::Predictor(64,atoi(argv[2])),runs::Predictor(64,atoi(argv[2]))};
 array<string,3> names;
 for(int j=0;j<3;j++){
   auto&r=pred[j];names[j]=string(argv[3])+"."+to_string(j);
   r.idtag=names[j].c_str();r.timed=true;r.extended=true;r.source_policy=j;
 }
 int lag=atoi(argv[4]);
 stream(argv[1],[&](const Timed&e,int n,int seq){
   if(e.kind()!=3)return;
   Control c{e.pc,0,n,COND,e.taken()};
   for(auto&r:pred)r.at(c,{e.pred(),0,0},e.f(),u64(e.x())+lag);
 });
 for(auto&r:pred)r.report(r.idtag);
}
