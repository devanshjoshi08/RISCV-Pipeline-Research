#include "VTop_Top.h"
#include "VTop_SoC.h"
#include "VTop_Core.h"
#include "VTop_IFetch.h"
#include <cassert>
template<class T> static unsigned f(const T& v,unsigned lo,unsigned n){
 uint64_t x=v[lo/32];
 if(lo%32+n>32)x|=uint64_t(v[lo/32+1])<<32;
 return (x>>(lo%32))&((1ULL<<n)-1);
}
namespace cue {
struct Hold{unsigned birth,pc,ex,miss,hit,owner;};
struct Trigger{unsigned when,young,cause,pending,first,pc,birth,gap,ex,miss,ret,n,commit,killed,why,stop,front,replay,rename;};
static Hold slot[128];
static std::vector<Trigger> log(1);
static unsigned retired,errors,selector,overlap,active;
static bool older(unsigned x,unsigned y){return ((y-x)&127)>0&&((y-x)&127)<64;}
static void observe(VTop_Core* c,unsigned n){
 const bool redirect=c->branch[0]&1;
 const unsigned cause=f(c->branch,71,3),cut=f(c->branch,21,7);
 if(active){
   auto& q=log[active];
   if(redirect){q.stop=cycles;active=0;}
   else{
     q.front+=c->ifetch->ifetchEn;
     q.replay+=c->mispredFlush;
     for(unsigned i=0;i<4;i++)q.rename+=bool(c->RN_uop[i][0]&1);
   }
 }
 for(unsigned i=0;i<2;i++){
  auto& u=c->LD_uop[i];
  if((u[0]&61)==5 && f(u,40,6)>=2 && f(u,40,6)<=7){
   unsigned s=f(u,26,7);
   if(redirect&&older(cut,s))continue;
   auto& t=slot[s];assert(t.birth&&t.pc+2==f(u,87,32)&&!t.ex);
   t.ex=cycles;t.miss=c->__PVT__branchProvs[i][0]&1;
   if(t.hit){auto& q=log[t.hit];q.ex=t.ex;q.miss=t.miss;}
  }
 }
 if((c->__PVT__branchProvs[0][0]&1)&&(c->__PVT__branchProvs[1][0]&1))overlap++;
 for(unsigned i=0;i<4&&n<at;i++){
   auto m=c->comUOps[i];if(!(m&1)||c->mispredFlush)continue;
   auto& t=slot[(m>>4)&127];auto& e=events[n++];
   if((e.insn&127)==99){
    assert(t.birth&&t.ex&&t.pc==e.pc);retired++;errors+=t.miss;
    assert(bool(t.owner)==bool(t.miss));
    if(t.owner)log[t.owner].commit=cycles;
    if(t.miss)printf("D %u %u %u\n",n-1,t.pc,cycles);
    if(t.hit){auto& q=log[t.hit];q.ret=cycles;q.n=n;}
   }
   t={};
 }
 assert(n==at);
 if(redirect){
    selector++;
    if(cause==1||cause==2){
      auto& y=slot[cut];
      assert(y.birth&&y.ex+1==cycles&&y.miss);
      unsigned count=0,s=0;
      for(unsigned j=1;j<64;j++){
       unsigned x=(cut-j)&127;
       if(slot[x].birth&&!slot[x].ex){count++;s=x;}
      }
      Trigger q{cycles,y.pc,cause,count};
      if(count==1){
        auto& t=slot[s];
        q.pc=t.pc;q.birth=t.birth;q.gap=(cut-s)&127;
        if(!t.hit){q.first=1;t.hit=log.size();}
      }
      assert(!y.owner);
      y.owner=active=log.size();
      log.push_back(q);
    }
    for(unsigned j=1;j<64;j++){
       auto& dead=slot[(cut+j)&127];
       if(dead.owner){auto& q=log[dead.owner];q.killed=cycles;q.why=cause;}
       dead={};
    }
 }else for(unsigned i=0;i<4;i++){
  auto& r=c->RN_uop[i];
  if(!(r[0]&1))continue;
  unsigned s=f(r,53,7);auto& t=slot[s];
  assert(!t.birth);
  if(f(r,9,4)==1&&f(r,35,6)>=2&&f(r,35,6)<=7){
    auto& d=c->__PVT__tc_sq[s];assert(f(d,78,7)==99);
    t={cycles,2*f(d,47,31)};
  }
 }
}
static void finish(){
 assert(retired==cond&&errors==wrong);
 if(active)log[active].stop=cycles+1;
 printf("TOTAL %u %u %zu\n",selector,overlap,log.size()-1);
 for(unsigned i=1;i<log.size();i++){
  auto& t=log[i];
  printf("W %u %u %u %u %u %u %u\n",t.commit,t.killed,t.why,t.stop,t.front,t.replay,t.rename);
  printf("E %u %u %u %u %u %u %u %u %u %u %u %u\n",t.when,t.young,t.cause,t.pending,t.first,t.pc,t.birth,t.gap,t.ex,t.miss,t.ret,t.n);
 }
}
}
