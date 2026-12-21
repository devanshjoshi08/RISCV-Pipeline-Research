#include "events.hpp"
#include "VTop_Top.h"
#include "VTop_SoC.h"
#include "VTop_Core.h"
namespace observed {
template<class T> static U bits(const T& v,U lo,U n){
 uint64_t x=v[lo/32];
 if(lo%32+n>32)x|=uint64_t(v[lo/32+1])<<32;
 return U((x>>(lo%32))&((1ULL<<n)-1));
}
static Life life[128];
static U cutAt[128],rfTime[64],rfData[64],serial,selected,misses,slots,lost,total,registered,declined,kept;
static std::vector<Life> killed[128];
static FILE *out=fopen("life.bin","wb");
static bool younger(U s,U cut){return ((s-cut)&127)>0&&((s-cut)&127)<64;}
static void see(VTop_Core*c,U prev){
 bool redirect=c->branch[0]&1;
 U why=bits(c->branch,71,3),cut=bits(c->branch,21,7);
 for(U i=0;i<5;i++){
  auto r=c->resultUOps[i];
  if((r&1)&&!(r&256)){
    U tag=(r>>2)&63;
    rfTime[tag]=cycles;rfData[tag]=r>>9;
    if(i<3){
      U flags=c->flagUOps[i],s=(flags>>6)&127;
      if((flags&3)!=1)continue;
      auto&t=life[s];
      if(!t.rn||!scalar(t))continue;
      assert(((flags>>2)&15)<=1);assert((r&3)==1&&tag==(flags>>13)&&tag==t.dest);
      assert(t.ex+1==cycles&&t.lane==i&&!t.wb);
      t.wb=cycles;t.value=rfData[tag];registered++;
    }
  }
 }
 for(U i=0;i<5;i++){
   auto& u=c->LD_uop[i];
   if(!(u[0]&1))continue;
   U s=bits(u,26,7);if(redirect&&younger(s,cut))continue;
   auto &t=life[s];
   if(!t.rn)continue;
   U fu=bits(u,2,4);
   if(fu!=t.fu)continue;
   if(t.ex&&fu!=0&&fu!=1)continue;
   if((fu==0||fu==1)&&bits(u,33,7)!=t.dest){declined++;continue;}
   assert(!t.ex);
   t.ex=cycles;t.lane=i;t.a=bits(u,151,32);t.b=bits(u,119,32);
 }
 for(U i=0;i<4&&prev<at;i++){
   auto m=c->comUOps[i];if(!(m&1)||c->mispredFlush)continue;
   U s=(m>>4)&127;
   auto &t=life[s];auto &e=events[prev++];
   assert(t.rn&&t.pc==e.pc&&t.word==e.insn&&t.rd==e.rd&&t.dest==((m>>11)&127));
   if(t.rd){
      if(t.dest>=64){assert(!t.wb);t.wb=t.rn;}
      else{
       assert(rfTime[t.dest]>=t.rn&&rfData[t.dest]==e.value);
       if(scalar(t))assert(t.ex+1==t.wb&&t.wb==rfTime[t.dest]&&t.value==e.value);
       t.wb=rfTime[t.dest];
      }
      t.value=e.value;
   }
   if((t.word&127)==99){assert(t.ex);misses+=cutAt[s]!=0;}
   if(cutAt[s]){assert((t.word&127)==99&&cutAt[s]==t.ex+1);kept+=killed[s].size();}
   Retired r{t,cycles,cutAt[s],U(killed[s].size())};
   assert(out&&fwrite(&r,sizeof r,1,out)==1);
   if(r.count)assert(fwrite(killed[s].data(),sizeof(Life),r.count,out)==r.count);
   killed[s].clear();t={};cutAt[s]=0;
 }
 assert(prev==at);
 if(redirect){
   ++serial;
   bool cond=why==1||why==2;
   if(cond){
     assert(life[cut].rn&&life[cut].ex+1==cycles&&!cutAt[cut]);
     cutAt[cut]=cycles;selected++;
   }
   for(U j=1;j<64;j++){
     U s=(cut+j)&127;
     if(!life[s].rn)continue;
     if(cond){killed[cut].push_back(life[s]);slots++;}
     lost+=cutAt[s]!=0;
     killed[s].clear();life[s]={};cutAt[s]=0;
   }
 }else for(U i=0;i<4;i++){
   auto&r=c->RN_uop[i];
   if(!(r[0]&1))continue;
   U s=bits(r,53,7);
   auto& d=c->__PVT__tc_sq[s];
   auto& t=life[s];
   assert(!t.rn&&!cutAt[s]&&killed[s].empty());
   t={2*bits(d,47,31),bits(d,78,32),bits(r,41,5),bits(r,46,7),bits(r,77,7),
      bits(r,69,7),bits(r,9,4),cycles,0,0,0,0,0,0,serial};
   total++;
 }
}
static void finish(){
 assert(fclose(out)==0&&wrong==misses&&selected>=misses+lost);
 printf("JOIN %u %u %u %u %u %u %u %u %u\n",total,serial,selected,misses,lost,slots,kept,registered,declined);
}
}
