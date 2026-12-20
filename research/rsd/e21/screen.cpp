#include <cassert>
#include <fstream>
#include <vector>
#include <iostream>
#include <string>
#include "history.hpp"
#include "../e20/predict.hpp"
#include "../baselines/models.hpp"
struct Event {U pc,ordinal;B y;};
struct Row {U pc,pos;B y;H h;};
std::string workload;
std::vector<Row> rows;
template<class P> void measure(P model,const char *name,U delay,U k,U mode,U motif) {
  unsigned errors=0,head=0;
  for(auto r:rows) {
    while(head<rows.size()&&rows[head].pos+delay<r.pos){
      auto q=rows[head++]; model.train(q.pc,q.h,q.y);
    }
    errors+=model.predict(r.pc,r.h)!=r.y;
  }
  std::cout<<workload<<","<<name<<","<<delay<<","<<k<<","<<mode<<","<<motif<<","<<rows.size()<<","<<errors<<"\n";
}
int main(int argc,char **argv){
  std::cout<<"program,model,delay,k,mode,motif,count,misses\n";
  for(int arg=1;arg<argc;arg++){
    workload=std::string(argv[arg]);workload=workload.substr(workload.rfind('/')+1);workload.resize(workload.size()-3);
    std::ifstream f(argv[arg],std::ios::binary);rows.clear();Event b{};
    while(f.read((char*)&b,9)){assert(!(b.pc&3)&&b.y<=1&&(rows.empty()||b.ordinal>rows.back().pos));rows.push_back({b.pc,b.ordinal,b.y,0});}
    assert(f.eof()&&!rows.empty()&&f.gcount()==0);
    for(U m:{0,1,2,3,4,5,7,30})for(U k:{3,4,5,6,7})for(U motif:{0,1}){
      if(((m==0||m==30||m==7)&&k!=3)||((m==0||m==30||m==7||m==4)&&motif))continue;
      H h=0;
      for(auto &r:rows){r.h=h;h=m==30?(h*2+r.y)&0x3fffffffu:advance(h,r.y,k,m,motif);}
      for(U delay:{0,16}){
        measure(CompactTage{},"tage",delay,k,m,motif);
        if(m==30)continue;
        measure(Hybrid{},"hybrid",delay,k,m,motif);
        measure(Direct{1023},"gshare",delay,k,m,motif);
        measure(Gehl{},"gehl",delay,k,m,motif);
        measure(Yags{},"yags",delay,k,m,motif);
      }
    }
  }
}
