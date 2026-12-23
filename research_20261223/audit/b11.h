#pragma once
#include "lib/panel_hooks.h"
#include <array>
#include <cassert>
#include <cstdlib>
#include <unordered_map>
namespace b11 {
using U=uint64_t;
constexpr unsigned count=36;
enum Mode { Plain,Opposite,Same,Strict };
inline U mode=std::strtoull(std::getenv("B11_MODE"),nullptr,10);
inline U executed=0,fetch=0,recomputed=0;
inline std::unordered_map<U,bool> direction;
inline bool backward(U pc,U target,bool taken){
 if(taken)direction[pc]=target<pc;
 auto it=direction.find(pc);return it!=direction.end()&&it->second;
}
using Keys=std::array<uint32_t,count+1>;
struct Checkpoint{
 U ordinal=0,id=0,pc=0,when=0;
 Keys v{};
};
struct Ring{
 std::array<Checkpoint,4> previous{};
 unsigned next=0;
 void append(const Checkpoint&x){previous[next]=x;next=(next+1)%4;}
};
using Past=std::array<Ring,2>;
inline std::unordered_map<U,Past> records;
inline std::array<Checkpoint,4096> inflight{};
inline Checkpoint* current=nullptr;
inline Past* state=nullptr;
inline bool outcome=false,measure=false,affected=false;
struct Counts{
 U verified=0,attempts=0,candidates=0,matches=0,filtered=0,changed=0;
 U penalty=0,weaken=0,replacement=0,samecycle=0,younger=0,notstrict=0;
 U written=0,depthsum=0,aged=0,first=0,first_pc=0,earliest=0;
};
inline Counts a{};
inline void capture(U id,U pc,bool predict,const int* indices,const unsigned*tags,const bool*used){
 Keys v{};
 unsigned n=0;
 for(unsigned i=1;i<=count;++i)if(used[i]){
   int high=i>=13;unsigned limit=high?40960:20480;
   if(unsigned(indices[i])>=limit||tags[i]>=(high?16384u:1024u))std::abort();
   v[i]=(uint32_t(indices[i])<<16)|tags[i];n++;
   if(i>=10&&i<=22&&i%2==0){
     if(!used[i-1]||tags[i]!=tags[i-1]||((indices[i]^indices[i-1])&2047)!=(tags[i]&2047))std::abort();
     if((indices[i]>>11)!=(((indices[i-1]>>11)+1)%(high?20:10)))std::abort();
   }
 }
 if(n!=21)std::abort();
 auto &q=inflight[id%4096];
 if(predict){
    if(q.ordinal)std::abort();
    q={panel::ordinal,id,pc,fetch,v};
 }else{
    if(!q.ordinal||q.pc!=pc||q.id!=id||q.when>=executed||q.v!=v)std::abort();
    recomputed++;
 }
}
inline void begin(U id,U pc,bool taken){
 auto &q=inflight[id%4096];
 if(current||q.pc!=pc||q.id!=id||!q.ordinal||q.when>=executed)std::abort();
 q.when=executed;
 current=&q;state=&records[pc];outcome=taken;measure=q.ordinal>800000;affected=false;
 if(measure)a.verified++;
}
inline void end(){
 if(!current||!state)std::abort();
 (*state)[outcome].append(*current);
 if(affected&&measure)a.changed++;
 current->ordinal=0;current=nullptr;state=nullptr;
}
inline bool allow(unsigned i,int useful,int ctr){
 const auto &q=*current;
 bool any=false,strict=false,older=false,earlier=false;
 for(const auto &v:(*state)[mode==Same?outcome:!outcome].previous){
    if(!v.ordinal||v.v[i]!=q.v[i])continue;
    if(v.pc!=q.pc||v.id==q.id||v.when>q.when)std::abort();
    any=true;strict|=v.id<q.id&&v.when+2<=q.when;
    older|=v.id<q.id;earlier|=v.when<q.when;
 }
 if(measure){
    a.candidates++;a.matches+=any;a.samecycle+=any&&!earlier;
    a.younger+=any&&!older;a.notstrict+=any&&!strict;
 }
 if(!any||mode==Plain||(mode==Strict&&!strict))return true;
 affected=true;
 if(measure){
    a.filtered++;
    if(useful)a.penalty++;
    else if(std::abs(2*ctr+1)>3)a.weaken++;
    else a.replacement++;
    if(!a.first){a.first=panel::ordinal;a.first_pc=q.pc;}
 }
 if(!a.earliest)a.earliest=panel::ordinal;
 return false;
}
inline void attempt(){if(measure)a.attempts++;}
inline void written(int i){if(measure){a.written++;a.depthsum+=i;}}
inline void age(){if(measure)a.aged++;}
inline void report(){
 if(a.filtered!=a.penalty+a.weaken+a.replacement||current||!a.verified||!recomputed)std::abort();
 std::printf("\nALLOCAUDIT");
 for(auto n:{recomputed,U(records.size()),a.verified,a.attempts,a.candidates,a.matches,a.filtered,a.changed,a.penalty,a.weaken,a.replacement,a.samecycle,a.younger,a.notstrict,a.written,a.depthsum,a.aged,a.first,a.first_pc,a.earliest})std::printf(" %llu",(unsigned long long)n);
 std::puts("");
}
}
