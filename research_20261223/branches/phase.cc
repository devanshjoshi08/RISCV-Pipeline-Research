// B10. Fixed-schedule six-table TAGE surrogate. One-access-per-conditional
// model, four PC-selected lanes, direction-only histories, ideal forwarding.
// Study only the path through an allocation mask, not whole-core timing.
#include "macro.h"
#include <numeric>
namespace phase{
constexpr int L=4,T=6;
constexpr int B[T]={7,7,8,8,7,7},W[T]={7,7,8,8,9,9};
constexpr int H[T]={2,4,8,16,32,64};
constexpr int START=400000;
struct LFSR{
 vector<u8> low;
 explicit LFSR(int bits):low((1<<bits)-1){
   int state=1;
   for(size_t i=0;i<low.size();i++){
     assert(state&&(i==0||state!=1));
     low[i]=state&63;
     int next=((state>>(bits-1))^(state>>(bits-2)))&1;
     state=(state*2+next)&((1<<bits)-1);
   }
   assert(state==1);
 }
 int read(u64 i)const{return low[i%low.size()];}
};
const LFSR s6(6),s15(15);
enum Generator{CLOCK6,CLOCK15,COUNT6,COUNT15,HASH,SHORTEST};
static const char* names[]={"clock6","clock15","count6","count15","hash","shortest"};
struct Raw{u64 pc;u32 fetch,execute,n,flags;};
static_assert(sizeof(Raw)==24);
int fold(u64 x,int width){
 int out=0;while(x){out^=int(x&((1<<width)-1));x>>=width;}return out;
}
struct Step{
 int pcid,bim,n,fetch,ready;bool actual;
 uint16_t idx[T],tag[T];u64 history=0,pc=0;
};
struct Data{
 vector<Step> records;
 int pcs=0;
 explicit Data(const char*path){
  FILE*f=fopen(path,"rb");assert(f);
  unordered_map<u64,int> table;
  Raw a;u64 gh=0;int fprev=0,nprev=0;
  while(fread(&a,sizeof(a),1,f)){
    assert(a.fetch>=fprev&&a.execute>a.fetch&&a.n>nprev);
    fprev=a.fetch;nprev=a.n;
    auto[it,created]=table.emplace(a.pc,pcs);pcs+=created;
    u64 word=a.pc>>2,block=word/4;
    Step e{it->second,int(word&2047),int(a.n),int(a.fetch),int(a.execute+2),bool(a.flags&1),{},{}};
    for(int t=0;t<T;t++){
     u64 h=gh&(~u64(0)>>(64-H[t]));
     e.idx[t]=(((block^fold(h,B[t]))&((1<<B[t])-1))*L)+(word&3);
     e.tag[t]=((block>>B[t])^fold(h,W[t]))&((1<<W[t])-1);
    }
    e.history=gh;e.pc=a.pc;gh=gh*2+e.actual;records.push_back(e);
  }
  assert(feof(f)&&!fclose(f));
 }
};
struct Cell{int16_t tag=-1;u8 ctr=0,u=0;};
struct Packet{
 int8_t src=-1,alloc=-1;u8 ctr=0,u=0;
 bool pred=false,alt_disagrees=false;
};
struct Previous{int cycle=0,mask=0,decision=0;};
struct Trial{
 Cell tables[T][256*L];u8 b[2048];
 int tick=0;
 Trial(){fill(begin(b),end(b),u8(1));}
 Cell& get(int t,const Step&e){return tables[t][e.idx[t]];}
 void aging(int cycle){
   while((tick+1)*2048<=cycle){
     tick++;
     for(int t=0;t<T;t++){
       int row=tick&((1<<B[t])-1),bit=(tick>>B[t])&1;
       for(int k=0;k<L;k++)tables[t][row*L+k].u&=~(1<<bit);
     }
   }
 }
 void update(const Step&e,Packet p){
   int d=e.actual?1:-1;
   b[e.bim]=clamp(b[e.bim]+d,0,3);
   bool miss=e.actual!=p.pred;
   if(p.src>=0){
     auto&c=get(p.src,e);
     int v=c.tag==e.tag[p.src]?c.ctr:p.ctr;
     c.tag=e.tag[p.src];c.ctr=clamp(v+d,0,7);
     c.u=clamp(p.u+(p.alt_disagrees?(miss?-1:1):0),0,3);
   }
   if(miss){
     if(p.alloc>=0){
       auto&c=get(p.alloc,e);c.tag=e.tag[p.alloc];c.u=0;c.ctr=e.actual?4:3;
     }else if(p.src>=0&&p.alloc==-1)for(int t=p.src+1;t<T;t++)get(t,e).u=0;
   }
 }
 static int bank(int mask,int rnd){
   int eligible=mask&rnd;
   return countr_zero(unsigned(eligible?eligible:mask));
 }
 Packet lookup(const Step&e,int rnd,int&mask){
   bool pred=b[e.bim]>=2;
   Packet p;
   mask=0;
   for(int t=T-1;t>=0;t--){
     auto&c=get(t,e);
     if(c.tag==e.tag[t]){
       if(p.src>=0){pred=c.ctr>=4;break;}
       p.src=t;p.u=c.u;p.ctr=c.ctr;
     }else if(p.src<0&&!c.u)mask|=1<<t;
   }
   p.pred=p.src>=0&&p.ctr!=3&&p.ctr!=4?p.ctr>=4:pred;
   p.alt_disagrees=(b[e.bim]>=2)!=p.pred;
   if(mask)p.alloc=bank(mask,rnd);
   return p;
 }
 void run(const Data&d,const char*name,int gen,int seed,int shift,vector<u8>&before,int &prior){
  bool clock=gen==CLOCK6||gen==CLOCK15;
  auto&reg=(gen==CLOCK6||gen==COUNT6)?s6:s15;
  size_t front=0;vector<Packet> q(d.records.size());vector<Previous> old(d.pcs);
  int total=0,miss=0,drift=0,alloc=0,choice=0,flip=0,pairs=0,equal=0,same=0,exact=0,near=0;
  u64 digest=0;
  for(size_t i=0;i<d.records.size();i++){
    auto&e=d.records[i];
    while(front<i&&d.records[front].ready<=e.fetch){
      update(d.records[front],q[front]);front++;
    }
    aging(e.fetch);
    bool active=e.n>START;
    auto read=[&](int perturb){
      if(gen==SHORTEST)return 63;
      if(gen==HASH)return int(scramble(scramble(413+seed)^u64(e.n))&63);
      u64 n=clock?e.fetch+3+perturb:i;
      return reg.read(n+seed);
    };
    int mask;
    Packet p=lookup(e,read(active?shift:0),mask);q[i]=p;
    digest=scramble(digest^((u64(e.n)<<1)+p.pred));
    if(!shift)before[i]=p.pred;
    if(!active)continue;
    total++;drift+=p.pred!=before[i];
    if(e.actual==p.pred)continue;
    miss++;
    if(mask)alloc++;
    if(!has_single_bit(unsigned(mask))&&mask){
      choice++;flip+=p.alloc!=bank(mask,read(1));
      auto&prev=old[e.pcid];
      if(prev.mask==mask){
         int gap=e.fetch-prev.cycle;
         pairs++;equal+=prev.decision==p.alloc;same+=gap%63==0;
         exact+=gap==63;near+=gap==62||gap==64;
      }
      prev=Previous{e.fetch,mask,p.alloc};
    }
  }
  if(!shift)prior=miss;
  if(shift&&(!clock||shift%reg.low.size()==0))assert(!drift&&prior==miss);
  printf("%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%llx\n",name,names[gen],seed,shift,total,prior,miss,drift,alloc,choice,flip,pairs,equal,same,exact,near,(unsigned long long)digest);
 }
};
}
#ifndef PHASE_LIB
int main(int argc,char**argv){
 using namespace phase;
 assert(argc==3);Data in(argv[1]);
 vector<u8> before(in.records.size());int prior=0;
 for(int g=CLOCK6;g<=SHORTEST;g++){
  for(int seed:{0,5,11,17,23,31,39,53}){
   if(g==SHORTEST&&seed)continue;
   for(int shift:{0,1,63}){
     if(shift==63&&(g!=CLOCK6||seed))continue;
     if(shift==1&&g>CLOCK15&&seed)continue;
     Trial t;t.run(in,argv[2],g,seed,shift,before,prior);
   }
  }
 }
}
#endif
