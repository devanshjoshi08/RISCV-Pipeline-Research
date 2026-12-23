#include "timing.h"
// Frozen-timing diagnostic. All decisions use only resolved older records.
// Current labels and latencies are used for scoring and deferred training.
const int N=9,M=5;
using Key=u64;
struct Score{
 long n=0,miss=0,charge=0,switches=0,delta=0,benefit=0;
 void add(const Timed &e,bool invert=false){
   ++n; miss+=e.miss(); charge+=e.miss()*(e.x()-e.f());
   if (invert) {
     switches++;
     int delta_m=e.miss()?1:-1;
     delta+=delta_m; benefit+=delta_m*(long)(e.x()-e.f());
   }
 }
};
struct Cell{
 long n=0,delta=0,net=0;
 void update(const Timed &e) {
   long v=e.miss()?1:-1;
   n++; delta+=v; net+=v*long(e.x()-e.f());
 }
 bool flip(int mode)const{
   if(mode==0)return n>=16&&delta>=4;
   if(mode==1)return n>=16&&net>128;
   if(mode==2)return n>=16&&net>256&&delta<=0;
   if(mode==3)return n>=32&&net>512;
   if(mode==4)return n>=32&&delta>8;
   assert(false);
 }
};
struct Record{ Timed e; std::array<u64,N> tags; };
struct BranchState{
 u64 l=0;u32 last_f=0, pending=0, last_x=0; int last_c=0;
};
int main(int argc,char**argv){
 assert(argc==3);
 std::unordered_map<Key,Cell> learner[N], oracle[N];
 Score results[N][M];
 std::unordered_map<Key,BranchState> state;
 std::multimap<u32,Record> updates;
 u64 g=0,p=0; u32 last_miss=0;
 stream(argv[2],[&](const Timed &e,int n,int){
  if(e.kind()!=3)return;
  while(!updates.empty()&&updates.begin()->first<e.f()){
    auto &r=updates.begin()->second;
    for(int k=0;k<N;k++)learner[k][r.tags[k]].update(r.e);
    auto &s=state[r.e.pc];
    assert(s.pending>0);s.pending--;
    s.last_x=r.e.x();s.last_c=r.e.x()-r.e.f();
    if(r.e.miss())last_miss=r.e.x();
    updates.erase(updates.begin());
  }
  auto &s=state[e.pc];
  auto finite=[](unsigned x){return u64(x<2?0:x<5?1:x<16?2:x<64?3:4);};
  u64 idx=e.pc*0x9e3779b97f4a7c15ull+u64(e.pred());
  std::array<u64,N> ctx={0,g&63,s.l&63,p&255,finite(e.f()-s.last_f),std::min(s.pending,7u),finite(s.last_c),finite(e.f()-last_miss),(s.l&7)|((g&7)<<3)|(finite(e.f()-s.last_f)<<6)};
  for(int k=0;k<N;k++){
    u64 key=ctx[k]=(ctx[k]*0x40d67eb63a997997ull)^idx;
    if(n>=400000){
      auto &cell=learner[k][key];
      for(int m=0;m<M;m++)results[k][m].add(e,cell.flip(m));
      oracle[k][key].update(e);
    }
  }
  updates.emplace(e.x(),Record{e,ctx});
  s.l=s.l*2+e.taken();s.last_f=e.f();s.pending++;
  p=p*29+(e.pc>>2); g=g*2+e.taken();
 });
 for(int k=0;k<N;k++){
   long oracle_net=0,oracle_delta=0,oracle_diff=0;
   for(auto &kv:oracle[k]){
     auto &c=kv.second;
     if(c.n>=32){
      if(c.net>0)oracle_net+=c.net;
      if(c.delta>0)oracle_delta+=c.delta;
      if(c.net>0&&c.delta<=0)oracle_diff+=c.net;
     }
   }
   for(int m=0;m<M;m++){
    auto v=results[k][m];
    printf("%s,%d,%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",argv[1],k,m,v.n,v.miss,v.charge,v.switches,v.delta,v.benefit,oracle_net,oracle_delta,oracle_diff);
   }
 }
}
