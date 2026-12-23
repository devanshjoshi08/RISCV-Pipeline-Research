// Pre-resolution metamorphic checks on one dynamic result. Each sampled prefix
// forks into a baseline and a replay. Only one process computes at a time.
// Shared memory contains observations only. Never feed audit data into a predictor.
#pragma once
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>
#include <array>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <sstream>
#include <unordered_map>
#include <vector>
#include <cstdint>
namespace prefixcheck {
using W=uint64_t;
constexpr int horizon=96;
struct Observation {
  W m,pc,seq,when,digest,feature,side;
  bool predicted,actual,decoded,agen,chosen;
};
struct Stream {
   std::array<Observation,horizon> q{};
   int n=0;
   W stop=0,mask=0,h=0;
   bool decoded=false,agen=false;
};
struct State {W hi=0;bool zero=false;};
inline std::unordered_map<W,State> known;
inline W macro=0,start=0,result=0,start_pc=0,skips=0,eligible=0,offered=0,trial=0;
inline W token=0;inline bool chosen=false;
inline std::array<W,4096> ordinal;
inline Stream parent;
inline Stream* twin=nullptr;
inline bool child=false,running=false;
static inline W option(const char *key,W fallback){
    auto v=std::getenv(key);return v?strtoull(v,nullptr,0):fallback;
}
inline W budget=option("QUOTA",256),seed=option("SEED",2341),stride=option("STRIDE",1),warm=option("WARM",400000);
inline bool fixed=option("CRACK",0)!=0;
inline W minnext=warm,bins=option("BINS",0),binseen=0;
inline bool detail=option("DETAIL",0);
inline W cond=0,errors=0,pairs=0,same=0,flip=0,flip_same=0,flip_early=0,proxy=0,proxy_same=0;
inline W feature_diff=0,chosen_diff=0,side_diff=0,decoded_pairs=0,memory_pairs=0,measured_trials=0;
inline W prod_ld=0,prod_z=0,uncertain=0,positive=0,negative=0,hot=0,hot_flip=0;
inline W digest(W x){
 x^=x>>33;x*=0xff51afd7ed558ccdull;x^=x>>33;x*=0xc4ceb9fe1a85ec53ull;return x^(x>>33);
}
inline Stream& me(){return child?*twin:parent;}
inline void finish(W stop){
 if(!running)return;
 auto &a=me();a.stop=stop;
 if(child)_exit(0);
 running=false;
 auto &b=*twin;
 W until=std::min(a.stop,b.stop);
 int nb=0;
 for(int i=0;i<std::min(a.n,b.n);i++){
   auto &x=a.q[i];auto &y=b.q[i];
   if(x.when>=until||y.when>=until)break;
   if(x.m!=y.m||x.pc!=y.pc||x.actual!=y.actual)std::abort();
   ++nb;++pairs;
   bool unchanged=x.digest==y.digest&&x.when==y.when;
   bool changed=x.predicted!=y.predicted;
   bool pre=!x.decoded&&!y.decoded;
   bool signal=x.seq!=y.seq;
   bool feature=x.feature!=y.feature;
   if(fixed&&(!unchanged||signal||changed||feature||x.side!=y.side))std::abort();
   if(!fixed&&!signal)std::abort();
   same+=unchanged;proxy+=signal;proxy_same+=signal&&unchanged;
   feature_diff+=unchanged&&feature;chosen_diff+=unchanged&&feature&&(x.chosen||y.chosen);
   side_diff+=unchanged&&x.side!=y.side;
   decoded_pairs+=!pre;memory_pairs+=x.agen||y.agen;
   hot+=x.pc==0xffffdfdf08b8ULL;
   if(changed){
      flip++;flip_same+=unchanged;flip_early+=unchanged&&pre;
      positive+=x.predicted==x.actual;negative+=y.predicted==y.actual;
      hot_flip+=x.pc==0xffffdfdf08b8ULL;
   }
   if(changed||(detail&&feature&&unchanged)){
     std::printf("\nDIFF %llu %llu 0x%llx 0x%llx %d %d %d %d %d %d %d %d %d %d\n",
       (unsigned long long)start,(unsigned long long)x.m,(unsigned long long)start_pc,(unsigned long long)x.pc,
       int(result!=0),int(x.predicted),int(y.predicted),int(x.actual),int(unchanged),int(pre),int(feature),
       int(x.chosen),int(y.chosen),int(x.side!=y.side));
   }
   // No later comparison after a direction change, since scheduling responds.
   if(changed)break;
 }
 measured_trials+=nb>0;
 uncertain+=(a.n!=b.n);
}
inline void intervene(W ordinal_n,W pc,bool load,W &value){
 if(child)return;
 auto &state=known[pc];
 W alternative=value?0:state.hi;
 bool valid=state.hi&&state.zero;
 if(value)state.hi=value;else state.zero=true;
 if(!valid||ordinal_n<=warm)return;
 eligible++;
 if(digest(ordinal_n^seed)%stride||trial>=budget)return;
 offered++;
 if(bins){
   W bin=1+((ordinal_n-warm-1)*bins)/(2400000-warm);
   if(ordinal_n<minnext||bin==binseen){skips++;return;}
   minnext=ordinal_n+horizon+1;binseen=bin;
 }
 if(running){skips++;return;}
 if(!twin){
   void* p=mmap(nullptr,sizeof(Stream),PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANON,-1,0);
   if(p==MAP_FAILED)std::abort();
   twin=new(p) Stream{};
 }
 *twin=Stream{};parent=Stream{};
 running=true;start=ordinal_n;start_pc=pc;result=value;
 if(ordinal_n!=macro+1)std::abort();
 trial++;prod_ld+=load;prod_z+=value==0;
 pid_t pid=fork();
 if(pid<0)std::abort();
 if(pid==0){
   child=true;
   value=alternative;
   return;
 }
 int st=0;pid_t w=waitpid(pid,&st,0);
 if(w!=pid||!WIFEXITED(st)||WEXITSTATUS(st)!=0)std::abort();
}
inline void hook(int what,W seq,unsigned piece,W pc,W cycle){
 if(what==0){
    if(!piece)macro++;
    ordinal[seq%ordinal.size()]=macro;
 }
 if(!running)return;
 W n=ordinal[seq%ordinal.size()];
 if(what==0&&n>=start+horizon){finish(cycle);return;}
 auto &s=me();
 if(n==start){
    if(pc!=start_pc)std::abort();
    if(what==3){finish(cycle);return;}
    if(what==1)s.decoded=true;
    if(what==2)s.agen=true;
    // The second delivered piece is precisely the intervention. All other
    // callback identities and times must match for a direct comparison.
    if(piece>0)return;
 }
 // Separate PC, macro ordinal, piece, stage and cycle, without raw sequence.
 s.h=digest(s.h^pc)^digest(n+(W(what)<<48)+(W(piece)<<32))^digest(cycle);
}
inline void observe(W seq,W pc,W cycle,bool pred,bool taken){
 if(macro>warm){cond++;errors+=pred!=taken;}
 if(running){
   auto &s=me();if(s.n==horizon)std::abort();
   s.q[s.n++]={macro,pc,seq,cycle,s.h,token,s.mask,pred,taken,s.decoded,s.agen,chosen};
 }
 token=0;chosen=false;
}
inline void report(){
 finish(UINT64_MAX);
 std::printf("\nPREFIX");
#define EX(x) std::printf(" " #x "=%llu",(unsigned long long)x)
 EX(macro);EX(cond);EX(errors);EX(eligible);EX(offered);EX(skips);EX(trial);EX(prod_ld);EX(prod_z);
 EX(measured_trials);EX(pairs);EX(same);EX(flip);EX(flip_same);EX(flip_early);EX(proxy);EX(proxy_same);
 EX(feature_diff);EX(chosen_diff);EX(side_diff);EX(decoded_pairs);EX(memory_pairs);EX(uncertain);EX(positive);EX(negative);EX(hot);EX(hot_flip);
#undef EX
 std::puts("");
}
}
