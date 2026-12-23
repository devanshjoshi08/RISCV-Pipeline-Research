// B8: sparse, dynamic branch occurrence coordinates vs a matched-capacity
// correct-path history learner. Post-base residual direction via online
// logistic SGD, with delayed refresh of the gradient at label availability.
#include "branch_io.h"
#include "refbp.h"
namespace clocks{
enum Family{COMMON,CLASSIC,SHAPE,PEER,AGES,COUNTS,RELATIVE,GROUPS};
enum Mode{PRIOR,STANDARD,RUN,SPARSE,TIME,INCIDENCE,COMPARE,SELF,OTHER,MIXED,MODES};
const char*model[]={"bias","standard","run","sparse","time","incidence","relative","self","other","mixed"};
constexpr int F=24,N=8;
struct PC{
 u64 pc=0,h=0;
 int run=0,misses=0,when=0,change=0;
 int last[2]{},before[2]{},recent[2]{};
 vector<int> index;
 vector<int> taken;
 int8_t preference[MODES][6]{};
 int after(int position,int&yes)const{
    auto p=upper_bound(index.begin(),index.end(),position);
    int d=p-index.begin();yes=(!taken.empty()?taken.back():0)-(d?taken[d-1]:0);
    return index.size()-d;
 }
 int after(int position)const{int n;return after(position,n);}
 void step(int n,bool t){
    if(!when||t!=(h&1)){
      before[h&1]=last[h&1];last[h&1]=run;change=n;run=0;
    }
    when=n;recent[t]=n;run++;h=h*2+t;
    index.push_back(n);taken.push_back((taken.empty()?0:taken.back())+int(t));
 }
};
int bucket(int x){
    int m=abs(x);m=m<12?m:12+int(bit_width(unsigned(m-11)));
    return x<0?64-m:m;
}
u64 tail(u64 x,int len){return x&(~u64(0)>>(64-len));}
struct Vector{
 u32 data[GROUPS][F];
 u8 len[GROUPS]{};
 void push(int c,u64 value){
    int k=len[c]++;assert(k<F);
    data[c][k]=u32(scramble(value));
 }
};
struct Context{
 unordered_map<u64,PC> pcs;
 array<PC*,N+1> latest{};
 u64 ghr=0,flow=0,path=0;
 int rank=0;
 PC& fetch(u64 pc){auto&r=pcs[pc];r.pc=pc;return r;}
 void make(Vector&v,const PC&b,Reference::Guess g){
   u64 k=scramble(b.pc);
   int c=g.confidence;
   int sum=bucket(g.sum/8);
   auto base=[&](u64 i,u64 x){v.push(COMMON,k^scramble((i<<8)+x));};
   base(0,0);base(1,g.pred);base(2,2*c+g.pred);base(3,sum);base(4,g.hit/4);
   base(5,(g.alternate<<2)+(g.tage<<1)+g.pred);
   base(6,b.h&3);base(7,bucket(b.run));
   for(int j=0;j<8;j++){
      int bits=(int[]){1,2,4,7,12,20,36,64}[j];
      u64 z=k^scramble(123+j);
      v.push(CLASSIC,z^scramble(tail(b.h,bits)));
      v.push(CLASSIC,z^scramble(tail(ghr,bits))^23);
      v.push(CLASSIC,z^scramble(tail(flow,bits))^369);
   }
   int d=b.h&1,r=b.run;
   int old=b.last[d],next=old+old-b.before[d];
   int vals[]={r,bucket(r),min(31,r),b.last[d],b.last[!d],old-r,bucket(old-r),b.before[d]-r,next-r,bucket(next-r),
     rank-b.when,bucket(rank-b.when),rank-b.change,bucket(rank-b.change),rank-b.recent[!d],bucket(rank-b.recent[!d]),
     g.imli,bucket(g.imli),g.imli-r,int(b.index.size()&31),int(b.index.size()&255),int((b.index.size()-r)&255),int(b.h&255),int(b.h&65535)};
   static_assert(size(vals)==F);
   for(int j=0;j<F;j++)v.push(SHAPE,k^scramble(318+j)^scramble(u64(vals[j])*2+d));
   int used=0;
   for(auto*s:latest){
      if(!s||s==&b)continue;
      int sd=s->h&1;
      int taken=0,total=s->after(b.change,taken),since=s->after(b.when);
      int age=b.after(s->when),epoch=b.after(s->change);
      u64 a=k^scramble(s->pc);
      auto put=[&](int m,int i,int value){v.push(m,a^scramble(551+(i<<16)+u32(value)*4+2*sd+d));};
      put(PEER,0,sd);put(PEER,1,s->h&7);put(PEER,2,bucket(s->run));
      put(AGES,0,bucket(rank-s->when));put(AGES,1,bucket(age));put(AGES,2,bucket(epoch));
      put(COUNTS,0,bucket(since));put(COUNTS,1,bucket(total));put(COUNTS,2,(bucket(taken)<<6)+bucket(total-taken));
      put(RELATIVE,0,bucket(s->run-r));put(RELATIVE,1,bucket(s->last[d]-r));put(RELATIVE,2,bucket(s->last[!d]-r));
      if(++used==N)break;
   }
 }
 void update(PC&b,bool t){
   b.step(++rank,t);
   ghr=ghr*2+t;flow=(flow<<4)^((scramble(b.pc)&14)|t);
   int index=0;while(index<N&&latest[index]!=&b)index++;
   for(int j=index;j>0;j--)latest[j]=latest[j-1];latest[0]=&b;
 }
};
struct Methods{
 int list[GROUPS]{};
 int length=0;
 void include(int c){list[length++]=c;}
};
struct Score{
 long raw=0,activation=0,hc=0,gated=0,gatewins=0,gateloss=0,loss=0;
};
struct Learner{
 vector<int16_t> w;
 Methods family;
 int limit;
 Score s;
 Learner(int m,int capacity):w(capacity),limit(capacity-1){
    family.include(COMMON);
    if(m>=STANDARD&&m<=COMPARE)family.include(m);
    if(m==SELF||m==MIXED){family.include(CLASSIC);family.include(SHAPE);}
    if(m==OTHER||m==MIXED)for(int k=PEER;k<GROUPS;k++)family.include(k);
 }
 int sum(const Vector&x,int prior)const{
    int q=prior;
    for(int k=0;k<family.length;k++){
       int m=family.list[k];for(int h=0;h<x.len[m];h++)q+=w[x.data[m][h]&limit];
    }
    return q;
 }
 void train(const Vector&x,int prior,bool t){
    int q=sum(x,prior);
    // Discrete lookup approximation to a sigmoid error at scale 128.
    int strength=(family.length<=2?6:family.length<=3?4:2);
    double p=1./(1.+exp(-clamp(q,-1024,1024)/128.));
    int delta=round(strength*(int(t)-p));
    if(!delta)return;
    for(int k=0;k<family.length;k++){
       int m=family.list[k];for(int h=0;h<x.len[m];h++){
          auto&v=w[x.data[m][h]&limit];v=clamp(v+delta,-512,511);
       }
    }
 }
};
struct Packet{
 int n,bucket,prior;bool active,truth,base;
 PC* owner;
 Vector x;
 bool disagree[MODES]{};
};
struct Trial{
 Context ctx;deque<Packet> queue;
 vector<Learner> learners;
 int delay,start;
 long count=0,miss=0,hot=0,hotmiss=0;
 Trial(int d,int f,int cap):delay(d),start(f){
    assert(has_single_bit(unsigned(cap)));
    for(int m=0;m<MODES;m++)learners.emplace_back(m,cap);
 }
 void retire(int n){
    while(!queue.empty()&&queue.front().n+delay<=n){
      auto&q=queue.front();auto&b=*q.owner;
      b.misses+=q.truth!=q.base;
      if(q.active)for(int m=0;m<MODES;m++){
         learners[m].train(q.x,q.prior,q.truth);
         if(q.disagree[m]){
            auto&v=b.preference[m][q.bucket];v=clamp(v+(q.base!=q.truth?1:-1),-8,15);
         }
      }
      queue.pop_front();
    }
 }
 void step(const Control&e,Reference::Guess g){
    retire(e.n);
    auto&b=ctx.fetch(e.pc);
    bool active=b.misses>=2;
    int prior=(g.pred?1:-1)*(g.confidence==2?420:g.confidence==1?275:176);
    queue.emplace_back();
    auto&q=queue.back();
    q.n=e.n;q.bucket=g.pred+2*g.confidence;q.prior=prior;q.owner=&b;
    q.active=active;q.base=g.pred;
    if(active){
      ctx.make(q.x,b,g);
      for(int m=0;m<MODES;m++){
        auto&l=learners[m];auto&s=l.s;
        int z=l.sum(q.x,prior);
        bool p=z>=0;
        q.disagree[m]=p!=g.pred;
        if(e.n>=start&&p!=g.pred){
          int delta=p==e.taken?1:-1;
          s.raw+=delta;s.activation++;s.hc+=delta*(abs(z)>=128);
          if(b.preference[m][q.bucket]>=3){
             s.gated+=delta;s.gatewins+=delta>0;s.gateloss+=delta<0;
          }
        }
      }
    }
    q.truth=e.taken;
    if(e.n>=start){count++;miss+=e.taken!=g.pred;hot+=active;hotmiss+=active&&(e.taken!=g.pred);}
    ctx.update(b,e.taken);
 }
 void report(const char*name){
    for(int k=0;k<MODES;k++){
      auto s=learners[k].s;
      printf("%s,%s,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",name,model[k],count,miss,hot,hotmiss,s.activation,s.raw,s.hc,s.gatewins,s.gateloss,s.gated);
    }
 }
};
}
int main(int argc,char**argv){
 assert(argc==8);
 int width=atoi(argv[2]),count=atoi(argv[3]),first=atoi(argv[4]),delay=atoi(argv[5]),cap=atoi(argv[6]);
 BranchInput in(argv[1],width,count);if(first<0)first=in.count/3;
 Reference bp(delay);clocks::Trial trial(delay,first,cap);
 for(auto&e:in.ctrl){
    auto g=bp.at(e.unfold(),e.n);
    if(e.type==COND)trial.step(e,g);
 }
 trial.report(argv[7]);
}
