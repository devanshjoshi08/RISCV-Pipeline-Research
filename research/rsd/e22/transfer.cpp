#include <cassert>
#include <fstream>
#include <vector>
#include <iostream>
#include <string>
#include "../e21/history.hpp"
#include "../e20/predict.hpp"
#include "../baselines/models.hpp"
#include "../compact/loop.hpp"
#include "smaller.hpp"
struct Event {U pc,ordinal;B y;};
struct Row {U pc,pos;B y;H h;};
std::string workload;
std::vector<Row> rows;
U warm;
template<class P> void measure(P model,const char *name,U delay,U m,bool loop=false) {
  unsigned errors=0,head=0,count=0,used=0,cost=0,save=0;LoopControl l;
  for(auto r:rows) {
    while(head<rows.size()&&rows[head].pos+delay<r.pos){
      auto q=rows[head++];model.train(q.pc,q.h,q.y);
    }
    bool pred=model.predict(r.pc,r.h);
    int overrideDir=loop?l.predict(r.pc):-1;
    if(r.pos>warm){
      count++;
      if(overrideDir>=0){
        used++;cost+=pred==r.y&&overrideDir!=r.y;save+=pred!=r.y&&overrideDir==r.y;
        pred=overrideDir;
      }
      errors+=pred!=r.y;
    }
    if(loop)l.train(r.pc,r.y);
  }
  std::cout<<workload<<","<<name<<","<<delay<<","<<m<<","<<count<<","<<errors<<","<<used<<","<<save<<","<<cost<<"\n";
}
int main(int argc,char **argv){
  assert(argc>2);warm=std::stoul(argv[1]);
  std::cout<<"program,model,delay,mode,count,misses,loop_predictions,saved,lost\n";
  for(int arg=2;arg<argc;arg++){
    workload=std::string(argv[arg]);workload=workload.substr(workload.rfind('/')+1);workload.resize(workload.size()-3);
    std::ifstream f(argv[arg],std::ios::binary);rows.clear();Event b{};
    while(f.read((char*)&b,9)){assert(!(b.pc&3)&&b.y<=1&&(rows.empty()||b.ordinal>rows.back().pos));rows.push_back({b.pc,b.ordinal,b.y,0});}
    assert(f.eof()&&!rows.empty()&&f.gcount()==0);
    for(U m:{0,5,30}){
      H h=0;
      for(auto &r:rows){r.h=h;h=m==30?(h*2+r.y)&0x3fffffffu:advance(h,r.y,4,m,0);}
      for(U delay:{0,16}){
        measure(CompactTage{},"ct",delay,m);
        measure(SmallerTage{},"cl",delay,m,true);
        measure(CompactTage{},"xl",delay,m,true);
        if(m==30)continue;
        measure(Hybrid{},"hybrid",delay,m);
        measure(Direct{1023},"g10",delay,m);
        measure(Gehl{},"gh",delay,m);
        measure(Yags{},"ya",delay,m);
      }
    }
  }
}
