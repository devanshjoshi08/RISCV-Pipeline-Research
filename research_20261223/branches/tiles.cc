// B5-C1. Data-dependent candidate discovery happens only on delayed labels.
// A source cache line holds 64 predecessor bits plus 128 known successors.
// Labels are not made available to this mechanism early on a base miss.
#include "branch_io.h"
#include "refbp.h"
struct Bits{
 u64 lo=0,hi=0;
 bool bit(int k)const{
  assert(k>=0&&k<128);
  return k<64?((hi>>(63-k))&1):((lo>>(127-k))&1);
 }
};
struct History{
 u64 pc=0,h=0,errors=0;
 Bits tail;
 int len=0,phase=0;
 void push(bool taken,bool wrong){
   h=(h<<1)|(tail.hi>>63);tail.hi=(tail.hi<<1)|(tail.lo>>63);
   tail.lo=(tail.lo<<1)|taken;errors=(errors<<1)|wrong;
   len=min(192,len+1);phase=(phase+1)&63;
 }
};
struct Anchor{u64 pc=0,h=0;Bits tail;};
struct Active{u64 pc=0;Bits tail;int verified=0,since=0;bool invert=false;};
struct Delayed{int n;u64 pc;bool taken,miss;};
struct Stats{
 long branches=0,misses=0,offer=0,wins=0,losses=0;
 long updates=0,accesses=0,writes=0,matches=0,evicts=0,failed=0;
 long active=0,probes=0,accepted=0,unavailable=0;
};
enum Mode{CROSS,SAME,ANY,GLOBAL};
struct Tiles{
 array<Active,16> stream{};
 array<History,128> watch{};
 array<int,32> hand{};
 vector<Anchor> cache;
 int guard,delay,minmiss,nextbuf=0;
 int start=0,sampling=0; // zero means C1 periodic, otherwise hash mask
 Mode mode;
 deque<Delayed> pending;
 Stats stat;
 Tiles(int n,Mode mode_,int guard_,int delay_,int minmiss_,int start_):
   cache(n),guard(guard_),delay(delay_),minmiss(minmiss_),start(start_),mode(mode_){
   assert(has_single_bit(unsigned(n))&&n>0&&delay<=1000&&guard>=0&&minmiss>=0);
 }
 static bool diverse(u64 h){
   auto n=popcount(h),t=popcount((h^(h>>1))>>0 & (~u64(0)>>1));
   if(n<8||n>56||t<10||t>54)return false;
   for(int k=1;k<=8;k++)if(!((h^(h>>k))&(~u64(0)>>k)))return false;
   return true;
 }
 bool select(u64 h)const{return !sampling||((scramble((h&1)?~h:h)>>40)&(sampling-1))==0;}
 Anchor& slot(u64 h,u64 pc){
  u64 tag=scramble((h&1)?~h:h);
  if(mode==SAME)tag^=scramble(pc);
  return cache[tag&(cache.size()-1)];
 }
 void retire(Delayed e,int now){
   u64 pc=mode==GLOBAL?1:e.pc;
   bool test=now>=start;
   bool recent=false;
   for(auto &v:stream)if(v.pc==pc){
      if((v.tail.bit(v.verified)^v.invert)!=e.taken){
        v.pc=0;stat.failed+=test;
      }else if(++v.verified==128)v.pc=0;
      else recent|=v.verified<(sampling?32:64);
   }
   int set=scramble(pc)&31;
   History *s=nullptr; stat.probes+=test;
   for(int i=0;i<4;i++)if(watch[4*set+i].pc==pc)s=&watch[4*set+i];
   if(!s){
      if(!e.miss&&mode!=GLOBAL)return;
      int way=hand[set];hand[set]=(way+1)%4;
      s=&watch[4*set+way];stat.evicts+=test&&s->pc;*s={};s->pc=pc;
   }
   stat.updates+=test;
   s->push(e.taken,e.miss);
   if(s->len<64||popcount(s->errors)<minmiss)return;
   if(!recent&&select(s->tail.lo)&&diverse(s->tail.lo)){
     stat.accesses+=test;
     u64 h=s->tail.lo;auto w=slot(h,pc);
     bool allow=w.pc&&!(mode==SAME&&w.pc!=pc)&&!(mode==CROSS&&w.pc==pc);
     if(allow&&(w.h==h||w.h==~h)){
       stat.matches+=test;
       // FIFO, no replacement heuristics. Each PC may have overlapping streams.
       auto &v=stream[nextbuf];
       nextbuf=(nextbuf+1)%stream.size();
       v={pc,w.tail,0,now,w.h!=h};
     }
   }
   if(s->len>=192&&(sampling?select(s->h):s->phase==0)&&diverse(s->h)){
     auto& w=slot(s->h,pc); w={pc,s->h,s->tail}; stat.writes+=test;
   }
 }
 int predict(u64 pc,int now){
   if(mode==GLOBAL)pc=1;
   for(;!pending.empty()&&pending.front().n+delay<=now;pending.pop_front()){
      // timestamps reflect the actual scheduled label, not the next branch
      retire(pending.front(),pending.front().n+delay);
   }
   int verified=INT_MAX, answer=-1, pending_count=-1;
   for(const auto&v:stream)if(v.pc==pc){
      if(now>=start)stat.active++;
      if(v.since+16>now||v.verified<guard||v.verified>=verified)continue;
      if(pending_count<0){
        pending_count=0;
        for(auto&b:pending)pending_count+=mode==GLOBAL||b.pc==pc;
      }
      int k=v.verified+pending_count; // earlier in-flight local branches
      if(k>=128){stat.unavailable+=now>=start;continue;}
      answer=v.tail.bit(k)^v.invert;verified=v.verified;
   }
   return answer;
 }
 void feedback(const Control&e,bool base,int answer){
   bool miss=e.taken!=base;
   if(e.n>=start){
      stat.branches++;stat.misses+=miss;
      if(answer>=0){
        stat.offer++;stat.accepted+=answer==int(e.taken);
        stat.wins+=miss&&answer!=base;
        stat.losses+=!miss&&answer!=base;
      }
   }
   pending.push_back({e.n,e.pc,e.taken,miss});
 }
};
#ifndef TILES_MODEL_ONLY
int main(int argc,char**argv){
 assert(argc==12);
 int count=atoi(argv[3]),first=atoi(argv[4]),delay=atoi(argv[5]);
 int capacity=atoi(argv[6]),guard=atoi(argv[7]),minmiss=atoi(argv[8]),closed=atoi(argv[9]);
 int shift=atoi(argv[10]);auto name=argv[11];
 BranchInput in(argv[1],atoi(argv[2]),count);
 assert(closed>=0&&closed<=4);
 if(first<0)first=in.count/3;
 assert(first<in.count);
 Reference bp(delay,true,shift);
 vector<Tiles> filters;
 for(auto mode:{CROSS,SAME,ANY,GLOBAL})
   if(!closed||closed==1+mode)filters.emplace_back(capacity,mode,guard,delay,minmiss,first);
 unordered_map<u64,int> issued;
 int rep=0, self=0;
 for(auto &e:in.ctrl){
    if(e.type!=COND){bp.at(e.unfold(),e.n);continue;}
    int answers[4];
    for(int i=0;i<int(filters.size());i++)answers[i]=filters[i].predict(e.pc,e.n);
    auto g=bp.at(e.unfold(),e.n,closed?answers[0]:-1);
    for(int i=0;i<int(filters.size());i++){
      if(answers[i]==1&&!issued.count(e.pc))assert(filters[i].mode==GLOBAL);
      filters[i].feedback(e,g.pred,answers[i]);
    }
    if(e.taken)issued[e.pc]++;
    rep+=e.n>=first&&e.target==e.pc;
    self+=e.n>=first&&e.target==e.pc&&e.taken;
 }
 for(auto&t:filters){
   const char* names[]={"cross","same","any","global"};
   auto s=t.stat;
   printf("%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",
      name,names[t.mode],closed,in.count,first,in.ncond,in.reps,in.self,rep,self,
      s.branches,s.misses,s.offer,s.accepted,s.wins,s.losses,s.updates,s.accesses,s.writes,s.matches,s.evicts,s.failed,s.active,s.unavailable);
 }
}
#endif
