// B12. Compare summaries of the previous visit-to-visit path against
// absolute histories. All inputs refer to the actual prefix before this
// branch. Correct path only, feedback FIFO and table interventions passive.
#include "branch_io.h"
#include "refbp.h"
namespace ex {
constexpr const char* names[]={
  "pc","conf","local1","local4","local12","global6","global16","path8","path24","stack","lastedge","localrun",
  "distance","nedge","ncond","ntaken","ncall","nrare","nflip","nback","nexpensive",
  "xorpc","xoredge","addedge","ordered","ordered4","set4","set16","transitions","rare",
  "dsteps","dxor","dadd","dorder","dset","eqbits","localedge","localset","localorder","localdistance","lastorder","gorder","gset"
};
constexpr int K=size(names);
struct Record{
 int edge=0,cond=0,taken=0,call=0,rare=0,flip=0,back=0,expensive=0;
 u64 xorpc=0,xoredge=0,addedge=0,ordered=0,transitions=0,rarehash=0;
};
struct Outcome{int gain=0,wins=0,flips=0;void add(bool w){gain+=w?1:-1;wins+=w;flips++;}};
struct State{
 int last=-1,run=0,span=0,occ=0;u64 local=0,prevxor=0,prevsum=0,prevorder=0,prevset=0;
 Record start{};
 Outcome val[K],test[K];int misses=0;
};
struct Counter{
 u32 key=0;u8 corr=0,miss=0;
 bool vote(u32 k)const{return key==k&&miss>=3&&miss>=2*corr+2;}
 void update(u32 k,bool y){
    if(key!=k){key=k;miss=corr=0;}
    if(y)miss++;else corr++;
    if(corr+miss>=63){corr>>=1;miss>>=1;}
 }
};
constexpr int B=1<<16;
static Counter tab[K][B];
struct Pending{int n;bool miss;array<u32,K> key;};
struct Model{
 Record r{};unordered_map<u64,State> state;
 int mark[16]{};u64 gh=0,path=0,stack[64]{},prev=0;int sp=0;
 deque<Pending> fifo;
 void drain(int n,int delay){
   while(!fifo.empty()&&fifo.front().n+delay<=n){
    auto&f=fifo.front();
    for(int i=0;i<K;i++){u32 k=f.key[i];tab[i][k&(B-1)].update(k,f.miss);}
    fifo.pop_front();
   }
 }
 void tick(const Control&e,bool pred,int conf,int split,int lag,int partition){
   State *target=nullptr;
   if(e.type==COND){
      auto&s=state[e.pc];target=&s;
      if(s.last>=0){
        auto&a=s.start;
        int steps=r.edge-a.edge;
        u64 order=r.ordered^rotl(a.ordered,steps&63);
        u64 xp=r.xorpc^a.xorpc,xe=r.xoredge^a.xoredge,ad=r.addedge-a.addedge;
        u64 set=0;for(int j=0;j<16;j++)set|=u64(mark[j]>a.edge)<<j;
        u64 last=s.local&1;
        u64 eq=u64(xe==s.prevxor)+2*(ad==s.prevsum)+4*(order==s.prevorder)+8*(set==s.prevset)+16*(steps==s.span);
        u64 vals[]={
          0,u64(conf),last,s.local&15,s.local&4095,gh&63,gh&65535,path&255,path&0xffffff,stack[sp&63],prev,u64(s.run)*2+last,
          u64(e.n-s.last),u64(steps),u64(r.cond-a.cond),u64(r.taken-a.taken),u64(r.call-a.call),
          u64(r.rare-a.rare),u64(r.flip-a.flip),u64(r.back-a.back),u64(r.expensive-a.expensive),
          xp,xe,ad,order,order&15,(set&15)|((set>>4)&15)|((set>>8)&15)|(set>>12),set,
          r.transitions^a.transitions,r.rarehash^a.rarehash,
          u64(steps-s.span),xe^s.prevxor,ad-s.prevsum,order^s.prevorder,set^s.prevset,eq,
          xe^last,set*2+last,order^last,u64(steps)*2+last,s.prevorder,order^(gh&255),set*256+(gh&255)
        };
        static_assert(size(vals)==K);
        s.prevxor=xe;s.prevsum=ad;s.prevorder=order;s.prevset=set;s.span=steps;
        bool error=pred!=e.taken;
        auto&f=fifo.emplace_back();f.n=e.n;f.miss=error;
        u64 base=scramble(e.pc)^scramble(pred);
        for(int i=0;i<K;i++){
           u32 k=scramble(base^vals[i]);f.key[i]=k;
           if(e.n>=split&&tab[i][k&(B-1)].vote(k)){
              if(e.n<partition-lag)s.val[i].add(error);
              if(e.n>=partition)s.test[i].add(error);
           }
        }
      }
      if(e.n>=partition)s.misses+=pred!=e.taken;
      bool change=s.last>=0&&(s.local&1)!=e.taken;
      s.run=change||s.last<0?1:s.run+1;s.local=s.local*2+e.taken;s.last=e.n;
      r.cond++;r.rare+=pred!=e.taken;r.flip+=change;r.expensive+=conf==0;
      u64 x=scramble(e.pc)^e.taken;
      if(change)r.transitions^=x;
      if(pred!=e.taken)r.rarehash^=x;
      gh=gh*2+e.taken;
   }
   if(e.type==CALL||e.type==ICALL){
      r.call++;u64 v=rotl(stack[sp&63],11)^scramble(e.pc);stack[(++sp)&63]=v;
   }else if(e.type==RET&&sp>0)sp--;
   u64 x=scramble(e.pc),z=scramble(x^e.target^e.taken);
   r.edge++;r.taken+=e.taken;r.back+=e.taken&&e.target<e.pc;
   r.xorpc^=x;r.xoredge^=z;r.addedge+=z;r.ordered=rotl(r.ordered,1)^z;
   mark[z&15]=r.edge;path=rotl(path,5)^z;prev=z;
   if(target)target->start=r;
 }
};
}
int main(int argc,char**argv){
 using namespace ex;assert(argc==7);
 BranchInput input(argv[1],atoi(argv[2]),atoi(argv[3]));int lag=atoi(argv[4]),shift=atoi(argv[5]);const char*name=argv[6];
 int split=input.count/3,part=input.count*2/3;Model x;Reference ref(lag,true,shift);
 int total=0,miss=0,first=0;
 for(auto&e:input.ctrl){
    x.drain(e.n,lag);
    auto g=ref.at(e.unfold(),e.n);
    x.tick(e,g.pred,g.confidence,split,lag,part);
    if(e.type==COND&&e.n>=part){total++;miss+=g.pred!=e.taken;}
 }
 for(int i=0;i<K+2;i++){
    Outcome o{};int elig=0,sites=0,maxgain=0,maxmiss=0;u64 bestpc=0;
    for(auto&[pc,s]:x.state){
       int j=i;
       if(i>=K){
          j=-1;int best=2;int cap=i==K?12:K;
          for(int l=0;l<cap;l++){
             auto v=s.val[l];int net=v.gain-int(sqrt(double(v.flips)));
             if(net>best){best=net;j=l;}
          }
          if(j<0)continue;
       }else if(s.val[j].gain<3)continue;
       auto y=s.test[j];elig+=s.misses;sites+=y.flips>0;
       o.gain+=y.gain;o.wins+=y.wins;o.flips+=y.flips;
       if(y.gain>maxgain){maxgain=y.gain;maxmiss=s.misses;bestpc=pc;}
    }
    const char*mode=i==K?"choose_basic":i==K+1?"choose_full":names[i];
    printf("%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%llx\n",name,mode,total,miss,sites,elig,o.gain,o.wins,o.flips,maxgain,maxmiss,(unsigned long long)bestpc);
 }
}
