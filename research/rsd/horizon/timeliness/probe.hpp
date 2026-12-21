#include "VTop_Top.h"
#include "VTop_SoC.h"
#include "VTop_Core.h"
#include <cassert>
template<class T> static unsigned bit(const T& v,unsigned lo,unsigned n){
 uint64_t x=v[lo/32];
 if(lo%32+n>32)x|=uint64_t(v[lo/32+1])<<32;
 return (x>>(lo%32))&((1ULL<<n)-1);
}
struct Slot{unsigned rn,ag,addr,sel,wb,data,ex,err,pc,tag,availA,availB;};
static Slot slot[128];
static unsigned rfTick[64],rfData[64];
static FILE *out;
static void observe(VTop_Core *c,unsigned prior){
 for(unsigned i=0;i<5;i++){
  auto r=c->resultUOps[i];
  if((r&1)&&!(r&256)){
    unsigned tag=(r>>2)&63;
    rfTick[tag]=cycles;rfData[tag]=r>>9;
  }
 }
 for(unsigned i=0;i<2;i++){
  auto& a=c->__PVT__AGU_uop[i];
  if(bit(a,0,1)&&bit(a,41,1)&&!bit(a,2,1)){
   Slot& t=slot[bit(a,25,7)]; t.ag=cycles;t.addr=bit(a,50,32);
   t.tag=bit(a,32,7);
  }
  unsigned f=c->__Vcellout__lsu__OUT_flagsUOp[i];
  auto r=i?c->__PVT__lsu__DOT__loadResBuf__BRA__1__KET____DOT__resultUOp_c:c->__PVT__lsu__DOT__loadResBuf__BRA__0__KET____DOT__resultUOp_c;
  if((f&3)==1){
    Slot& t=slot[(f>>6)&127]; t.sel=cycles;t.data=r>>9;
    assert((r&3)==1 && ((r>>2)&127)==(f>>13));
  }
  auto& u=c->LD_uop[i];
  if((u[0]&61)==5 && bit(u,40,6)>=2 && bit(u,40,6)<=7){
   Slot& t=slot[bit(u,26,7)];t.ex=cycles;t.err=c->__PVT__branchProvs[i][0]&1;t.pc=bit(u,87,32)-2;
  }
 }
 for(unsigned i=0;i<4&&prior<at;i++){
   auto m=c->comUOps[i];if(!(m&1)||c->mispredFlush)continue;
   Slot& t=slot[(m>>4)&127];auto& e=events[prior++];
   unsigned dest=(m>>11)&127;
   if(e.rd){
    if(dest&64)t.wb=t.rn;
    else {
     t.wb=rfTick[dest];
     assert(t.wb>=t.rn&&rfData[dest]==e.value);
    }
   }
   if((e.insn&127)==3&&e.rd){
    assert(t.rn&&t.ag>t.rn&&t.sel>=t.ag&&t.data==e.value&&t.tag==((m>>11)&127));
    assert(t.wb==t.sel+1);
   }else if((e.insn&127)==99){
    assert(t.rn&&t.ex>t.rn&&t.pc==e.pc);
   }else if(!e.rd)continue;
   unsigned line[]={prior,t.rn,t.ag,t.addr,t.sel,t.wb,t.ex,t.err,cycles,t.availA,t.availB};
   assert(fwrite(line,sizeof(line),1,out)==1);
 }
 assert(prior==at);
 if(!(c->branch[0]&1))for(unsigned i=0;i<4;i++){
  auto& r=c->RN_uop[i];
  if(r[0]&1){Slot& t=slot[bit(r,53,7)];t={};t.rn=cycles;t.availA=bit(r,84,1);t.availB=bit(r,76,1);}
 }
}
