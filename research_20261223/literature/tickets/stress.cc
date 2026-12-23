// Both predictors run in one program, with isolated state and equal inputs.
// No calls to branch pilots or their trace harness.
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include <inttypes.h>
#include <math.h>
#include <stdio.h>
#include <unordered_map>
#include <vector>
#include <array>
#include <iostream>
#include <deque>
#include <random>
#include <string>
#include <algorithm>
using namespace std;
using u64=uint64_t;
static inline u64 scramble(u64 x) {
  x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
  x=(x^(x>>27))*0x94d049bb133111ebULL;
  return x^(x>>31);
}
namespace a {
#include "stock.hh"
}
#undef _TAGE_PREDICTOR_H_
namespace b {
#include "fast.hh"
}
static a::CBP2025 gold;
static b::CBP2025 fast;
static string mode,mut;
static int updates=0,nctrl=0,miss=0,maxQ=0,checks=0,swaps=0,probes=0;
static void report(const char *field){
 namespace t=b::tickets;
 printf("%s,%s,%d,%d,%d,%lu,%lu,%lu,%lu,%lu,%lu,%lu,%d,%d,%d,%d,%s\n",
  mode.c_str(),mut.c_str(),nctrl,updates,miss,t::stale,t::ambiguous,t::late,t::none,t::solo,t::hit2,t::tagwrites,swaps,probes,maxQ,checks,field);
 exit(0);
}
#define SAME(n) do {if(a::n!=b::n)report(#n);}while(0)
#define FIELDS(n) do{if(memcmp(&a::n,&b::n,sizeof(a::n)))report(#n);}while(0)
static void quick(){
 SAME(HitBank);SAME(AltBank);SAME(HCpredBank);
 SAME(HitAssoc);SAME(AltAssoc);SAME(HCpredAssoc);
 SAME(BANK1);SAME(BI);SAME(BIM);SAME(TAGECONF);SAME(ALTCONF);SAME(HCCONF);
 SAME(LongestMatchPred);SAME(alttaken);SAME(HCpred);SAME(pred_taken);SAME(predSC);SAME(tage_pred);SAME(predTSC);
 SAME(SUMSC);SAME(SUMGHIST);SAME(SUMFULL);
 SAME(Seed);SAME(GTAG[4]);SAME(TICK);SAME(TICKH);SAME(updatethreshold);SAME(CountMiss11);
 if(gold.LSUM!=fast.LSUM)report("LSUM_member");
}
static void full(){
 checks++;
 quick();
 FIELDS(BiasGEN);FIELDS(BiasAP);FIELDS(BiasLM);FIELDS(BiasLMAP);FIELDS(BiasPC);FIELDS(BiasPCLMAP);
 FIELDS(IBIAS);FIELDS(IIBIAS);FIELDS(ISBIAS);FIELDS(IISBIAS);FIELDS(BiasAlt);FIELDS(BiasBIM);FIELDS(BiasLMHCALT);
 FIELDS(LGEHLA);FIELDS(SGEHLA);FIELDS(TGEHLA);FIELDS(QGEHLA);FIELDS(PGEHLA);FIELDS(GGEHLA);FIELDS(AGEHLA);FIELDS(BGEHLA);FIELDS(FGEHLA);
 FIELDS(Pupdatethreshold);FIELDS(Supdatethreshold);FIELDS(WL);FIELDS(WL0);FIELDS(WI);FIELDS(WI0);
 FIELDS(ghist);FIELDS(COUNT50);FIELDS(COUNT16_31);FIELDS(COUNT8_15);FIELDS(Count50);FIELDS(Count16_31);FIELDS(Count8_15);
 // Compare fields, not padding in gentry or folded_history.
 for(unsigned i=0;i<NBANK*(1u<<LOGT);i++){
  SAME(gtable[1][i].ctr);SAME(gtable[1][i].tag);SAME(gtable[1][i].u);
 }
 for(unsigned i=0;i<(1u<<LOGB);i++){SAME(btable[i].pred);SAME(btable[i].hyst);}
 auto &x=gold.active_hist;auto &y=fast.active_hist;
 #define HIST(n) do{if(x.n!=y.n)report(#n);}while(0)
 HIST(phist);HIST(ptghist);HIST(L_shist);HIST(S_slhist);HIST(T_slhist);HIST(Q_slhist);
 HIST(GH);HIST(LastBack);HIST(LastBackPC);HIST(SLastBack);HIST(SLastBackPC);HIST(PCBLOCK);
 HIST(TaIMLI);HIST(BrIMLI);HIST(F_TaIMLI);HIST(F_BrIMLI);HIST(TaSIMLI);HIST(BrSIMLI);HIST(F_TaSIMLI);HIST(F_BrSIMLI);
 HIST(BHIST);HIST(FHIST);HIST(PHIST);HIST(PrevRegion);
 for(int i=1;i<=NHIST;i++){HIST(ch_i[i].comp);HIST(ch_t[0][i].comp);HIST(ch_t[1][i].comp);}
}
// Independent ordered-only method to recover RNG tag4 and banking from a short
// retirement history. Pairs or rotated path bits are never taken from ticket.
struct Retire{
 u64 bits=0;
 unsigned path=0;
 void push(u64 pc,u64 target,bool taken){
    auto c=pc>>2;
    path=((path<<5)^c^(c>>2)^(target>>3))&((1u<<27)-1);
    unsigned u=(c^(c>>2)^(c>>4)^(target>>1)^taken)&31;
    for(int i=0;i<5;i++)bits=(bits<<1)|((u>>i)&1);
    bits&=(1ULL<<45)-1;
 }
 unsigned fold(int n){
    u64 x=bits;unsigned u=0;while(x){u^=x&((1u<<n)-1);x>>=n;}return u;
 }
 unsigned tag4(u64 pc){
    auto rol=[](unsigned u){return ((u<<4)&1023)^(u>>6);};
    unsigned h=rol((path&1023)^rol(path>>10));
    unsigned c=pc>>2;
    int t=int(c^(c>>2));
    t=(t>>1)^((t&1)<<10)^h^fold(13)^(fold(14)<<1);
    t^=t>>14;t^=t>>12;
    return t&16383;
 }
 unsigned base(u64 pc){auto c=pc>>2;return (c^(c>>4)^(path&32767))%28;}
};
struct Event{u64 id,pc,dst;bool taken,pred,cond;};
static deque<Event> events;
static Retire retire_hist;
static int dirty=0;
static void drain(){
 assert(!events.empty());
 auto e=events.front();events.pop_front();
 if(e.cond){
    namespace t=b::tickets;
    assert(!t::q.empty()&&t::q.front().dirty==(dirty>0));dirty-=dirty>0;
    ++updates;
    auto before=t::epoch;
    t::begin(e.pred!=e.taken,true);
    if(mut=="forgot_dirty")t::ticket.dirty=false;
    if(mut=="lost_rng")t::ticket.tag4^=1;
    if(mut=="active_path")fast.pred_time_histories.at(fast.get_unique_inst_id(e.id,0)).phist=fast.active_hist.phist;
    gold.update(e.id,0,e.pc,e.taken,e.pred,e.dst);
    fast.update(e.id,0,e.pc,e.taken,e.pred,e.dst);
    t::finish();
    if(a::GTAG[4]!=retire_hist.tag4(e.pc)||a::BANK1!=int(retire_hist.base(e.pc)))report("retirement_reconstruction");
    if(t::epoch!=before)dirty=t::q.size();
    quick();
    if(updates%509==0)full();
 }
 retire_hist.push(e.pc,e.dst,e.taken);
}
static void drain_all(){while(!events.empty())drain();}
static void append(u64 pc,u64 dst,bool taken,int type){
   ++nctrl;
   bool p=false;
   if(type==1){
       p=gold.predict(nctrl,0,pc);bool q=fast.predict(nctrl,0,pc);
       if(p!=q)report("direction");
       miss+=p!=taken;
       quick();
       b::tickets::capture();
       gold.history_update(nctrl,0,pc,1,taken,dst);
       fast.history_update(nctrl,0,pc,1,taken,dst);
   }else{
       gold.TrackOtherInst(pc,type,taken,dst);fast.TrackOtherInst(pc,type,taken,dst);
   }
   maxQ=max(maxQ,int(b::tickets::q.size()));
   events.push_back({u64(nctrl),pc,dst,taken,p,type==1});
}
static void alter(unsigned addr,unsigned tag,int ctr,unsigned u){
   auto &x=a::gtable[1][addr];auto &y=b::gtable[1][addr];
   x.tag=y.tag=tag;x.ctr=y.ctr=ctr;x.u=y.u=u;
}
static void forge(mt19937_64& rng,int count){
 for(int i=0;i<count;i++){
    drain_all();
    // No pending tickets during tag setup. Fabricate candidate collisions,
    // including two matching ways and lower-bank high confidence alternates.
    u64 pc=rng()&~3ULL;
    gold.Tagepred(pc>>2,gold.active_hist);
    int depth=3+(rng()%25);
    for(int bnk=1;bnk<=28;bnk++){
       for(int j=0;j<2;j++){
          unsigned z=a::GGI[j][bnk]+j;
          bool hit=(bnk<=depth&&j==0)||(bnk==depth-1);
          unsigned tg=a::GTAG[bnk]^(!hit);
          int c=bnk==depth-1&&j==1?2:bnk<=depth-2?3:0;
          alter(z,tg,c,1);
       }
    }
    append(pc,pc+4,false,1);
    probes++;
    unsigned addr=a::GGI[0][depth];
    // Simulate intervening writes to counters, or a real dirty barrier.
    if(i%7==1){
       alter(addr,a::GTAG[depth]^1,3,1);
       b::tickets::install();dirty=b::tickets::q.size();swaps++;
    }else if(i%7==2){
       alter(addr,a::GTAG[depth],-4,1);
    }else if(i%7==3){
       alter(a::GGI[0][depth-1],a::GTAG[depth-1],-4,1);
    }
    append(pc^4096,pc^8192,true,2);
 }
}
int main(int argc,char**argv){
 assert(argc==4&&a::m[1]==15&&a::m[4]==45);
 mode=argv[1];mut=argv[2];int count=atoi(argv[3]);b::tickets::mode=1;
 mt19937_64 rng(707);
 if(mode=="forge")forge(rng,count);
 else for(int i=0;i<count;i++){
     u64 x=rng();int type=x%9==0?(x&1?0:2):1;
     u64 p=0x400000+((x>>13)&0x7fc);
     if(mode=="cold")p=rng()&~3ULL;
     if(mode=="loops")p=0x1000+4*(i%19);
     if(mode=="alias")p=0x4000+(x&0x7c)+((x>>60)<<17);
     bool t=type!=1||((mode=="loops")?(i%19==18?(i%323!=322):i%4!=0):bool(x>>63));
     u64 dst=t?p-4*(1+(p%61)):p+4;
     append(p,dst,t,type);
     if(events.size()>129||x%5<=1)drain();
     if(x%127==5)drain_all();
 }
 drain_all();full();assert(!dirty&&b::tickets::q.empty()&&fast.pred_time_histories.empty()&&gold.pred_time_histories.empty());
 report("equal");
}
