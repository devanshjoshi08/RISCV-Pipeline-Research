#pragma once
#include <array>
#include <queue>
#include <unordered_map>
#include <cstdio>
namespace indexed {
constexpr uint64_t A=0x55555555c4e6ULL,B=0x55555555c4edULL;
struct Request{uint64_t ready,id,addr;};
struct Datum {uint64_t id,pc,addr,t,ret;};
struct State {
  std::queue<Request> fifo;
  std::array<uint64_t,32> lines{};
  std::unordered_map<uint64_t,uint64_t> data;
  std::unordered_map<uint64_t,Datum> timing;
  unsigned dropped=0,rejected=0,sent=0,mode=0,missing=0,highmark=0;
  FILE *f=nullptr;
  State(){
    f=fopen("timings","wb");assert(f);
    mode=std::stoul(getenv("PF_ARM"));
    if(mode){
      auto *g=fopen("indexed","rb");assert(g);uint64_t vals[2];
      while(fread(vals,sizeof(vals),1,g)){assert(!data.count(vals[0])||data[vals[0]]==vals[1]);data[vals[0]]=vals[1];}
      fclose(g);
    }
  }
  void begin(uint64_t id,uint64_t pc,uint64_t v,uint64_t t){
    if(pc!=A&&pc!=B)return;
    assert(!timing.count(id));timing[id]=Datum{id,pc,v,t,0};
  }
  void end(uint64_t id,uint64_t pc,uint64_t v,uint64_t t){
    if((pc!=A&&pc!=B)||!timing.count(id))return;
    auto& e=timing[id];assert(e.pc==pc&&e.addr==v&&t>=e.t);e.ret=t;
    auto wrote=fwrite(&e,sizeof(e),1,f);assert(wrote);timing.erase(id);
    if(pc==B||mode==0)return;
    auto send=[&](uint64_t a){
      auto hit=data.find(a);
      if(hit==data.end()){++missing;return;}
      if(fifo.size()>=64){++dropped;return;}
      fifo.push(Request{t+2,id,hit->second});highmark=std::max(highmark,unsigned(fifo.size()));
    };
    if(mode==1){send(v);return;}
    const auto l=v>>6;
    if(lines[l%32]==l)return;
    lines[l%32]=l;
    for(auto i=l<<6;i<((l+1)<<6);i+=4)send(i);
  }
  ~State(){
    fclose(f);
    fprintf(stderr,"PFGATE %u %u %u %u %u %u\n",mode,sent,rejected,dropped,missing,highmark);
  }
};
inline State& state(){static State s;return s;}
}
