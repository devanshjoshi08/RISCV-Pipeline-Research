#include <cassert>
#include <fstream>
#include <vector>
#include <iostream>
#include <string>
#include "predict.hpp"
struct Event { U pc,ordinal; B y; };
std::vector<Event> stream;
std::string workload;
U warm=0;
template<class P> void measure(P model,std::string name,U delay) {
  U errors=0, count=0,head=0;H h=0,old=0;
  for(auto r:stream) {
    while(head<stream.size()&&stream[head].ordinal+delay<r.ordinal){
      auto ev=stream[head++];
      model.train(ev.pc,old,ev.y);
      old=old*2+ev.y;
    }
    bool y=model.predict(r.pc,h);
    if(r.ordinal>warm){count++;errors+=y!=r.y;}
    h=h*2+r.y;
  }
  std::cout<<workload<<","<<name<<","<<delay<<","<<count<<","<<errors<<"\n";
}
int main(int argc,char **argv){
  assert(argc>2);
  warm=std::stoul(argv[1]);
  std::cout<<"program,model,delay,count,misses\n";
  for(int arg=2;arg<argc;arg++){
    workload=std::string(argv[arg]);workload=workload.substr(workload.rfind('/')+1);workload.resize(workload.size()-3);
    std::ifstream f(argv[arg],std::ios::binary);
    stream.clear();
    Event e{};
    while(f.read((char*)&e,9)){
      assert(!(e.pc&3)&&e.y<=1&&(stream.empty()||e.ordinal>stream.back().ordinal));
      stream.push_back(e);
    }
    assert(f.eof()&&!stream.empty()&&f.gcount()==0);
    for(U d:{0,16}){
      measure(Direct{},"pc",d);measure(Direct{1023},"gshare",d);
      measure(Hybrid{},"hybrid",d);measure(Tag10{},"tag10",d);measure(CompactTage{},"tag30",d);
      for(U m:{0,1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22})
        for(U p:{0,1,2,3,4,5,8,9})
          measure(Quorum{m,p},"q"+std::to_string(m)+"_"+std::to_string(p),d);
    }
  }
}
