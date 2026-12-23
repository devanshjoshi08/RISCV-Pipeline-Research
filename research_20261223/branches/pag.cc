// Controls for B5-C1. Bare local-history PAg, PC-free sparse PAg, and
// longest matching bank. All have a prediction-time local history (optimistic
// correct-path speculation). Train and choose only on 64-macro-old labels.
#define TILES_MODEL_ONLY
#include "tiles.cc"
struct Counter {
 int valid=0;int taken=0;
 void train(bool t){
   taken=valid?clamp(taken+(t?1:-1),0,3):(t?2:1);valid=1;
 }
 int vote()const{return !valid?-1:taken>=2;}
};
struct Bank{
 struct Entry{u32 tag=0;Counter c;};
 struct Set{Entry ways[4];int replace=0;};
 int bits,n,tagbits=24;
 vector<Set> slots;
 unordered_map<u64,Counter> full;
 Bank(int bits_,int capacity):bits(bits_),n(capacity/4),slots(n){}
 int query(u64 raw,bool train=false,bool truth=false){
   bool neg=raw&1;
   u64 h=(neg?~raw:raw)&(~u64(0)>>(64-bits));
   Counter *value=nullptr;
   if(n){
     u64 hash=scramble(h);
     u32 tag=(hash>>16)&((1u<<tagbits)-1);
     auto&s=slots[hash&(n-1)];
     for(auto&v:s.ways)if(v.c.valid&&v.tag==tag){value=&v.c;break;}
     if(!value&&train){
       auto&v=s.ways[s.replace];s.replace=(s.replace+1)%4;
       v.tag=tag;v.c={};value=&v.c;
     }
   }else{
     if(train)value=&full[h];
     else{auto it=full.find(h);if(it!=full.end())value=&it->second;}
   }
   if(train){value->train(truth^neg);return -1;}
   return value?(value->vote()^neg):-1;
 }
};
struct Hist{
 u64 pc=0,h=0,errors=0;
 int len=0,choice=0,run=0;
};
struct Pending{
 u64 pc,h;int n,len,pred;bool truth,miss;
};
struct Statistic{
 long wins=0,losses=0,both=0,candidate_only=0,hit=0;
 void add(bool good,bool miss,int tile){
    hit++;wins+=good&&miss;losses+=!good&&!miss;
    both+=good&&miss&&tile==1;
    candidate_only+=good&&miss&&tile!=1;
 }
};
struct PAg{
 array<Hist,128> watch{};
 array<int,32> hand{};
 int minmiss,order,minlen;
 vector<Bank> banks;
 deque<Pending> pending;
 long writes=0,reads=0;
 Statistic scores[4];
 int index;
 string name;
 PAg(int o,int m,int capacity):minmiss(m),order(o),minlen(o?o:16),index(capacity){
   name=(o?"p"+to_string(o):"ppm")+string(m?"s":"u")+to_string(capacity);
   if(o)banks.emplace_back(o,capacity);
   else{
      banks.emplace_back(64,capacity/2);banks.emplace_back(32,capacity/4);banks.emplace_back(16,capacity/4);
   }
 }
 Hist* find(u64 pc,bool alloc){
   int k=scramble(pc)&31;
   for(int i=0;i<4;i++)if(watch[4*k+i].pc==pc)return &watch[4*k+i];
   if(!alloc)return nullptr;
   auto&v=watch[4*k+hand[k]];hand[k]=(hand[k]+1)%4;v={};v.pc=pc;return &v;
 }
 bool eligible(u64 h,int len)const{
   // Selective version shares exactly the C1 diversity requirements.
   return minmiss?(len>=64&&Tiles::diverse(h)):len>=minlen;
 }
 void retire(Pending e,bool test){
   auto*v=find(e.pc,e.miss);
   if(v){
     v->errors=(v->errors<<1)|e.miss;
     if(e.pred>=0){
       bool good=bool(e.pred)==e.truth;
       if(good==e.miss)v->choice=clamp(v->choice+(good?1:-2),-8,15);
       v->run=good?min(31,v->run+1):0;
     }else v->run=max(0,v->run-1);
     if(eligible(e.h,e.len)&&popcount(v->errors)>=minmiss){
       for(auto&b:banks)if(e.len>=b.bits){b.query(e.h,true,e.truth);writes+=test;}
     }
   }
 }
 int at(const Control&e,int base,int tile,int delay,int start){
   for(;!pending.empty()&&pending.front().n+delay<=e.n;pending.pop_front()){
     retire(pending.front(),pending.front().n+delay>=start);
   }
   int ans=-1;auto*v=find(e.pc,false);
   int len=v?v->len:0;
   u64 h=v?v->h:0;
   if(v&&eligible(h,len)){
      for(auto&b:banks)if(b.bits<=len){
        int pred=b.query(h);reads+=e.n>=start;
        if(ans<0)ans=pred;
      }
   }
   if(e.n>=start&&ans>=0){
      bool use[4]={true,v->choice>=3,v->run>=8,v->choice>=3&&v->run>=8};
      for(int i=0;i<4;i++)if(use[i])scores[i].add(ans==e.taken,base!=e.taken,tile<0?-1:int(tile==e.taken));
   }
   int choice=v&&v->choice>=3?ans:-1;
   pending.push_back({e.pc,h,e.n,len,ans,e.taken,base!=e.taken});
   if(v){v->h=(v->h<<1)|e.taken;v->len=min(64,v->len+1);}
   return choice;
 }
};
#ifndef PAG_MODEL_ONLY
int main(int argc,char**argv){
 assert(argc==8);
 int width=atoi(argv[2]),count=atoi(argv[3]),start=atoi(argv[4]);
 int delay=atoi(argv[5]),cap=atoi(argv[6]);auto name=argv[7];
 BranchInput in(argv[1],width,count);
 if(start<0)start=in.count/3;
 Reference bp(delay);
 Tiles tile(512,CROSS,32,delay,2,start);
 vector<PAg> cs;
 for(int order:{16,32,64,0})for(int sparse:{0,2})cs.emplace_back(order,sparse,cap);
 cs.emplace_back(64,2,0); // unbounded exact full-key comparator
 for(auto&e:in.ctrl){
   if(e.type!=COND){bp.at(e.unfold(),e.n);continue;}
   int t=tile.predict(e.pc,e.n);auto p=bp.at(e.unfold(),e.n).pred;
   tile.feedback(e,p,t);
   for(auto&c:cs)c.at(e,p,t,delay,start);
 }
 auto s=tile.stat;
 for(auto&c:cs)for(int j=0;j<4;j++){
    auto b=c.scores[j];assert(b.both+b.candidate_only==b.wins&&b.both<=s.wins);
    printf("%s,%s,%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",
      name,c.name.c_str(),j,s.branches,s.misses,s.wins,s.losses,b.hit,b.wins,b.losses,b.both,c.reads,c.writes);
 }
}
#endif
