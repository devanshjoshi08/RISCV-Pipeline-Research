// Instrument the existing CBP variant in a disposable copy. No output streams
// other than a single row at exit, no timestamps from future trace records.
#include <queue>
#include <vector>
#include <algorithm>
#include <cstdlib>
#include <cinttypes>
namespace window_audit {
using U=uint64_t;
static U env(const char* key){auto p=std::getenv(key);return p?strtoull(p,nullptr,0):0;}
static const U cap=env("CHECKPOINTS"), site=env("TARGET");
static std::priority_queue<U,std::vector<U>,std::greater<U>> pending;
static U stall=0,peak=0,first=0,cond=0,wrong=0,wrong_wp=0,wrong_add=0;
static U loads=0,slower_mem=0,excess_mem=0,cost=0,add=0,miss=0,ak=0;
static U cases[2]={}, delay[2]={},longest=0,peak_pending=0,macros=0,hot_chain=0,chain_dram=0;
static std::vector<U> hot;
static void retire(U f){while(!pending.empty()&&pending.top()<=f)pending.pop();}
static void reserve(U& f,bool iscond){
  if(!iscond||!cap)return;
  retire(f);if(pending.size()<cap)return;
  stall+=pending.top()-f;f=pending.top();retire(f);
}
static void sample(U pc,U f,U t,U f_pre,U f_next,U issue,bool iscond,bool isload,bool taken,bool error,bool last){
  retire(f);
  if(iscond)pending.push(t);
  peak=std::max<U>(peak,pending.size());
  if(!first&&macros>=400000)first=f;
  if(macros>=400000){
    if(isload){
      loads++;
      if(t-issue>216){slower_mem++;excess_mem+=t-issue-216;}
      if(pc==0xaaaaab345220){hot_chain++;chain_dram+=(t-issue==216);}
    }
    if(iscond){
      cond++;
      if(error){wrong++;wrong_wp+=f_next-f;wrong_add+=f_next-f_pre;}
      if(pc==site){
        cases[taken]++;delay[taken]+=t-f;
        longest=std::max<U>(longest,t-f);
        hot.push_back(t-f);
        peak_pending=std::max<U>(peak_pending,pending.size());
        if(error){cost+=f_next-f;add+=f_next-f_pre;miss++;ak+=t-f;}
      }
    }
  }
  macros+=last;
}
static void report(U cycles){
  std::sort(hot.begin(),hot.end());
  auto q=[](unsigned p)->U{return hot.empty()?0:hot[(hot.size()-1)*p/100];};
  std::cout<<"WINDOW_AUDIT";
  for(U x:{macros,cycles,first,cycles-first,stall,peak,cond,wrong,wrong_wp,wrong_add,loads,slower_mem,excess_mem,cases[1],cases[0],delay[1],delay[0],miss,cost,add,ak,longest,q(50),q(95),peak_pending,hot_chain,chain_dram})std::cout<<" "<<x;
  std::cout<<std::endl;
}
}
