#include "timing.h"
#include <cmath>
// Sparse, one-feature learner for identifying repeated signals, not a proposed predictor.
// Split by architectural instruction ordinal. Labels from a split may be used
// only if available strictly before the next split's first instruction fetch.
using namespace std;
static constexpr int REG=65, HIST=16, GROUPS=10;
static constexpr int FEATURES=HIST+REG*GROUPS;
using Sample=array<uint8_t,FEATURES>;
static int lg(u64 v){return v?64-__builtin_clzll(v):0;}
static int signlog(u64 v){return (v>>63)?65+lg(-v):lg(v);}
struct Register{
 u64 value=0,prior=0,pc=0;
 u32 last_f=0,last_x=0;
 int writes=0,head=0,done=0;
};
struct Pc{
 u32 last_f=0,last_x=0;
 int n=0, pending=0, iter=0, run=0;
 int last_d=-1;
 u64 local=0;
};
struct Record{
 Timed e; int seq;
};
struct Observation{
 Sample sample;
 u32 x; // execution availability of label
 int latency;
 bool pred,miss;
 int split;
};
struct Counts{
 long n=0,miss=0,charge=0,flip=0,saved=0,benefit=0;
 void add(const Observation &e,bool invert=false){
  ++n; miss+=e.miss;charge+=e.miss*e.latency;
  flip+=invert; saved+=invert*(e.miss?1:-1);benefit+=invert*(e.miss?1:-1)*e.latency;
 }
};
struct Rule{
 int x=-1; bool vals[512]={};
 bool pred(const Observation &e)const{return vals[e.sample[x]*2+e.pred];}
 void train(const vector<Observation>& vs,int split,u32 begin){
  int h[512]={}, cnt[512]={};
  for(auto &e:vs){
    if(e.split>=split) break;
    if(e.x>=begin) continue;
    int key=e.sample[x]*2+e.pred;
    h[key]+=e.miss?1:-1; cnt[key]++;
  }
  for(int k=0;k<512;k++)vals[k]=h[k]>=4&&cnt[k]>=8;
 }
 Counts eval(const vector<Observation>&vs,int split,u32 end)const{
  Counts c;
  for(auto &e:vs)if(e.split==split&&e.x<end)c.add(e,pred(e));
  return c;
 }
};
static const char *grp[]={"history","lowbyte","mag","change","flight","age","ratio","identity","distance","order","rank"};
int main(int argc,char**argv){
 assert(argc==5);
 const string mode=argv[4]; assert(mode=="raw"||mode=="logical"||mode=="decode");
 unsigned delay=atoi(argv[3]); assert(delay>0&&delay<128);
 Register r[REG];
 unordered_map<u64,Pc> pcs;
 map<u64,vector<Observation>> examples;
 multimap<u32,Record> queue; deque<Record> decode;array<int,REG> seen{};
 array<u32,3> cut={};
 u64 ghr=0,ph=0,eh=0;
 int run=0, taken_run=0, not_run=0;
 u32 last_miss=0;
 stream(argv[2],[&](const Timed &e,int n,int seq){
  int split=n/800000;
  if(mode!="raw")seq=n+1;
  if(!cut[split])cut[split]=e.f();
  if(e.kind()==3){
   while(!decode.empty()&&decode.front().e.f()+2+delay<e.f()){
    auto &w=decode.front(); auto d=w.e.token(3);
    r[d].writes++;r[d].head=w.seq;r[d].last_f=w.e.f();decode.pop_front();
   }
   while(!queue.empty()&&queue.begin()->first<e.f()){
    auto z=queue.begin()->second;
    auto d=z.e.token(3);
    if(d<REG){
      auto&v=r[d]; assert(v.writes>0);v.writes--;
      if(z.seq>v.done){
        v.done=z.seq;v.prior=v.value;v.value=z.e.val;v.last_x=z.e.x();v.pc=z.e.pc;
      }
    }
    if(z.e.kind()==3){
      auto &v=pcs[z.e.pc]; v.pending--;assert(v.pending>=0);
      v.last_x=z.e.x();
      if(z.e.miss())last_miss=v.last_x;
      eh=(eh<<1)+z.e.miss();
    }
    queue.erase(queue.begin());
   }
   auto &s=pcs[e.pc];
   Observation obs={};obs.pred=e.pred();obs.miss=e.miss();obs.latency=e.x()-e.f();obs.split=split;obs.x=e.x()+delay;
   auto &f=obs.sample;
   f[0]=0;f[1]=ghr;f[2]=s.local;f[3]=ph;f[4]=eh;
   f[5]=s.iter;f[6]=s.run;f[7]=s.n;
   f[8]=lg(e.f()-s.last_f);f[9]=lg(e.f()-s.last_x);
   f[10]=s.pending;f[11]=lg(e.f()-last_miss);
   f[12]=run;f[13]=taken_run;f[14]=not_run;
   f[15]=(ghr&15)|((s.local&15)<<4);
   // Each register value is the youngest in program order to have finished.
   // Flight and distance are optimistic, assuming decoded writer identities known.
   vector<pair<u64,int>> rank; rank.reserve(REG);
   for(int j=0;j<REG;j++){
    auto &v=r[j];
    rank.emplace_back(v.value,j);
    int k=HIST+j;
    f[k]=v.value; k+=REG;
    f[k]=signlog(v.value); k+=REG;
    f[k]=signlog(v.value-v.prior); k+=REG;
    f[k]=min(v.writes,255); k+=REG;
    f[k]=lg(e.f()-v.last_x); k+=REG;
    f[k]=(v.value&15)|((v.value>>28)&240); k+=REG;
    f[k]=v.pc>>2; k+=REG;
    f[k]=lg(seq-v.done); k+=REG;
    f[k]=(v.value>v.prior?2:v.value==v.prior?1:0)+(v.head>v.done?3:0);k+=REG;
   }
   sort(rank.begin(),rank.end());
   int lower=0;
   for(int j=0;j<REG;j++){
     if(j&&rank[j-1].first!=rank[j].first)lower=j;
     f[HIST+9*REG+rank[j].second]=lower;
   }
   examples[e.pc].push_back(obs);
   s.n++;s.pending++;s.run=s.last_d==e.taken()?s.run+1:1;s.last_d=e.taken();
   s.iter=e.taken()?s.iter+1:0;s.local=2*s.local+e.taken();s.last_f=e.f();
   run=(ghr&1)==e.taken()?run+1:1; taken_run=e.taken()?taken_run+1:0; not_run=e.taken()?0:not_run+1;
   ghr=2*ghr+e.taken();ph=(ph*13)+(e.pc>>2);
  }
  int d=e.token(3);
  if(mode!="raw"&&d<REG&&seen[d]==seq)return;
  if(d<REG){
   seen[d]=seq;
   if(mode=="decode")decode.push_back({e,seq});
   else {r[d].writes++;r[d].head=seq;r[d].last_f=e.f();}
  }
  if(d<REG||e.kind()==3)queue.emplace(e.x()+delay,Record{e,seq});
 });
 assert(cut[1]&&cut[2]);
 for(auto &[pc,vs]:examples){
   Counts base,train;
   for(auto &e:vs){
    if(e.split==0&&e.x<cut[1])train.add(e);
    if(e.split==2)base.add(e);
   }
   if(!base.n)continue;
   printf("%s,%llx,base,0,%ld,%ld,%ld,0,0,0,0,0,0\n",argv[1],(unsigned long long)pc,base.n,base.miss,base.charge);
   if(train.miss<4)continue;
   for(int g=0;g<=GROUPS;g++){
    int offset=g==0?0:HIST+REG*(g-1);
    int top=g==0?HIST:REG;
    Counts val;
    int chosen=-1; double best=0;
    for(int j=0;j<top;j++){
     Rule rule;rule.x=j+offset;rule.train(vs,1,cut[1]);
     auto c=rule.eval(vs,1,cut[2]);
     double score=c.saved-2.0*sqrt(c.flip);
     if(score>best){chosen=j;best=score;val=c;}
    }
    if(chosen>=0){
     Rule rule;rule.x=chosen+offset;rule.train(vs,2,cut[2]);
     auto c=rule.eval(vs,2,UINT32_MAX);
     printf("%s,%llx,%s,%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",argv[1],(unsigned long long)pc,grp[g],chosen,c.n,c.miss,c.charge,c.flip,c.saved,c.benefit,val.flip,val.saved,val.benefit);
    }
   }
 }
}
