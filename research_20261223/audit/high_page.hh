#pragma once
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <array>
#include <set>
#include <string>
namespace high {
using U=uint64_t;
struct Monitor {
  bool seen=false;std::set<U> mapped;
  U pfn=0;
  enum Stat{l1d_look,l1d_hit,l1d_fwd,l2_look,l2_hit,l2_fwd,l2self_look,l2self_hit,l2self_fwd,child_try,child_sent,child_cross,llc_look,llc_hit,llc_fwd,llc_child,llc_child_fwd,nonpf,N};
  std::array<U,N> stat[2]{};
  bool match(U pa)const{return seen&&mapped.count(pa>>12);}
  void lookup(const std::string&name,bool fast,U pa,U va,bool pf,bool hit,U time){
    bool odd=va>>63;
    if(name=="cpu0_L1D"&&odd){
      assert((va>>12)==((U(1)<<52)-1));
      if(!seen)pfn=pa>>12;
      seen=true;
      if(mapped.insert(pa>>12).second)fprintf(stderr,"HITPFN %llu %llx %llx %u %u %u\n",time,va,pa,unsigned(fast),unsigned(pf),unsigned(hit));
    }
    if(!match(pa))return;
    auto &r=stat[fast];
    if(!pf){++r[nonpf];return;}
    if(name=="cpu0_L1D"){r[l1d_look]++;r[l1d_hit]+=hit;}
    if(name=="cpu0_L2C"){if(odd){r[l2_look]++;r[l2_hit]+=hit;}else{r[l2self_look]++;r[l2self_hit]+=hit;}}
    if(name=="LLC"){r[llc_look]++;r[llc_hit]+=hit;r[llc_child]+=!odd;}
  }
  void forwarded(const std::string&name,bool fast,U pa,U va,bool pf){
    if(!match(pa)||!pf)return;
    bool odd=va>>63;
    auto &r=stat[fast];
    if(name=="cpu0_L1D")r[l1d_fwd]++;
    if(name=="cpu0_L2C"){if(odd)r[l2_fwd]++;else r[l2self_fwd]++;}
    if(name=="LLC"){r[llc_fwd]++;r[llc_child_fwd]+=!odd;}
  }
  void generated(bool fast,U va,U pf,bool accepted){
    if(!(va>>63))return;
    assert(seen);
    auto &r=stat[fast];++r[child_try];r[child_sent]+=accepted;r[child_cross]+=!match(pf);
  }
  ~Monitor(){
    auto*f=fopen("page","w");assert(f);
    for(int fast=0;fast<2;fast++){
      fprintf(f,"%u,%llu",unsigned(fast),pfn);
      for(auto n:stat[fast])fprintf(f,",%llu",n);
      fputc('\n',f);
    }
    fclose(f);
  }
};
inline Monitor pages;
}
