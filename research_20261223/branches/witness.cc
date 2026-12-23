// B11. Suffix conflict observed at update using only a delayed, ordered GH
// and recent PC fingerprints. This is an allocation policy, no direction
// predictor paths read future metadata.
#define CONTRAST_LIB
#include "contrast.cc"
#include "branch_io.h"
namespace witness{
using namespace phase;
enum Model{BASE,PROVIDER,RAND9,RAND20,CONST64,CONST16,PERIOD,NOID,SKIP,REMAP,NEAREST,ONE,PAIRED,ALL16,ALL32,ALL64,PROV32,UNBOUNDED,BIG0,BIG4,MODELS};
const char* label[]={"base","provider","rand9","rand20","constant64","constant16","period","noid","skip","remap","nearest","prev","paired","all16","all32","all64","prov32","unbounded","big0","big4"};
struct Ring{
 using u128=__uint128_t;
 u128 history=0;
 uint16_t tags[64]{};
 unsigned count=0;
 static int tag(const Step&e){return scramble(e.pc)&1023;}
 void append(const Step&e){
   assert(u64(history)==e.history);
   tags[count++&63]=tag(e);history=history*2+e.actual;
 }
 static int lengths(int bits){
   int mask=0;for(int j=0;j<T;j++)mask|=int(H[j]<=bits)<<j;return mask;
 }
 int run(int n)const{
   u64 x=u64(history);int bits=countr_zero(x^(x>>n));
   return min(bits,64-n);
 }
 void matches(int model,const Step&e,int &same,int &opp)const{
   int window=model==ALL16?16:model==ALL64?64:32;
   int id=tag(e),limit=min<unsigned>(window,count);
   bool seen[2]{};
   for(int k=1;k<=limit;k++){
     if(model!=NOID&&tags[(count-k)&63]!=id)continue;
     bool last=bool((history>>(k-1))&1);
     if(model==NEAREST&&seen[last])continue;
     seen[last]=true;
     int common=countr_zero(u64(history>>k)^u64(history));
     (last==e.actual?same:opp)|=lengths(common);
     if(model==ONE)break;
   }
 }
};
struct LargeData{
 vector<Step> records;
 int pcs=0;
 long first=0;
 LargeData(const char*path,int width,int count,int skip){
   BranchInput input(path,width,count);
   first=skip<0?input.count/3:skip;
   unordered_map<u64,int> table;
   u64 gh=0;
   for(auto&a:input.ctrl)if(a.type==COND){
     auto[it,created]=table.emplace(a.pc,pcs);pcs+=created;
     u64 word=width?a.pc:a.pc>>2,block=word/4;
     Step e{it->second,int(word&2047),int(a.n+1),int(a.n/4),int(a.n/4+16),a.taken,{},{}};
     for(int t=0;t<T;t++){
       u64 h=gh&(~u64(0)>>(64-H[t]));
       e.idx[t]=(((block^fold(h,B[t]))&((1<<B[t])-1))*L)+(word&3);
       e.tag[t]=((block>>B[t])^fold(h,W[t]))&((1<<W[t])-1);
     }
     e.history=gh;e.pc=a.pc;gh=gh*2+e.actual;records.push_back(e);
   }
 }
};
struct Witness:Trial{
 int miss=0,total=0,alloc=0,write=0,changed=0,blocked=0,overridden=0,separable=0;
 Ring ring;
 vector<contrast::Case> recent;
 int adapt(int model,contrast::Token token,const Step&e,bool score,int seed){
   Packet p=token.p;int m=token.mask;
   if(model==BASE||model==BIG0||model==BIG4)return p.alloc;
   if(model==PROVIDER||model==PROV32){
      if(p.src>=0&&(p.ctr>=4)==e.actual)return -2;
      if(model==PROVIDER)return p.alloc;
   }
   if(model==RAND9||model==RAND20)return scramble(scramble(917+seed)^u64(e.n))%100<(model==RAND9?9:20)?-2:p.alloc;
   if(model==CONST64)return u64(ring.history)==0||u64(ring.history)==~u64(0)?-2:p.alloc;
   if(model==CONST16)return ring.run(1)>=15?-2:p.alloc;
   if(model==PERIOD){
      for(int k=1;k<=8;k++)if(ring.run(k)>=64-k)return -2;
      return p.alloc;
   }
   int same=0,opp=0;
   if(model==UNBOUNDED){
     auto&info=recent[e.pcid];
     if(!info.count[0]||!info.count[1])return p.alloc;
     same=info.last(e,e.actual,4);opp=info.last(e,!e.actual,4);
   }else ring.matches(model,e,same,opp);
   int choice=m&~opp;
   if(score)separable+=bool(same&choice);
   if(!choice)return model==REMAP?p.alloc:-2;
   if(model==SKIP)return p.alloc;
   if((model==PAIRED||model==UNBOUNDED)&&(same&choice))choice&=same;
   return bank(choice,token.rnd);
 }
 void age(int cycle,int big){
   while((tick+1)*2048<=cycle){
     tick++;
     for(int t=0;t<T;t++){
       int power=B[t]+(t==big),row=tick&((1<<power)-1),bit=(tick>>power)&1;
       for(int k=0;k<L;k++)tables[t][row*L+k].u&=~(1<<bit);
     }
   }
 }
 template<class D> void run(D&d,const char*name,int seed,int gen,int model,vector<u8>&before,int&prior,int start,int width){
   int big=model==BIG0?0:model==BIG4?4:-1;
   if(model==UNBOUNDED)recent.resize(d.pcs);
   if(big>=0)for(auto&e:d.records){
     int t=big;
     u64 block=(width?e.pc:e.pc>>2)/4,h=e.history&(~u64(0)>>(64-H[t]));
     e.idx[t]=(((block^fold(h,B[t]+1))&((1<<(B[t]+1))-1))*L)+(e.idx[t]&3);
     e.tag[t]=((block>>(B[t]+1))^fold(h,W[t]))&((1<<W[t])-1);
   }
   size_t front=0;vector<contrast::Token> q(d.records.size());
   auto retire=[&](int i){
      auto&e=d.records[i];auto token=q[i];auto p=token.p;
      if(p.pred!=e.actual&&token.mask){
        int a=adapt(model,token,e,e.n>start,seed);
        if(e.n>start){alloc++;blocked+=a==-2;overridden+=a>=0&&a!=p.alloc;write+=a>=0;}
        p.alloc=a;
      }
      update(e,p);
      ring.append(e);
      if(model==UNBOUNDED)recent[e.pcid].add(e);
   };
   for(size_t i=0;i<d.records.size();i++){
     auto&e=d.records[i];
     while(front<i&&d.records[front].ready<=e.fetch)retire(front++);
     age(e.fetch,big);
     int rnd=gen==CLOCK6?s6.read(e.fetch+3+seed):int(scramble(scramble(413+seed)^u64(e.n))&63);
     int m;Packet p=lookup(e,rnd,m);q[i]={p,u8(m),u8(rnd)};
     if(model==BASE)before[i]=p.pred;
     if(e.n>start){total++;changed+=p.pred!=before[i];miss+=p.pred!=e.actual;}
   }
   while(front<d.records.size())retire(front++);
   if(big>=0)for(auto&e:d.records){
     int t=big;
     u64 block=(width?e.pc:e.pc>>2)/4,h=e.history&(~u64(0)>>(64-H[t]));
     e.idx[t]=(((block^fold(h,B[t]))&((1<<B[t])-1))*L)+(e.idx[t]&3);
     e.tag[t]=((block>>B[t])^fold(h,W[t]))&((1<<W[t])-1);
   }
   if(model==BASE)prior=miss;
   printf("%s,%s,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",name,names[gen],seed,label[model],total,prior,miss,changed,alloc,write,blocked,overridden,separable);
 }
};
template<class D> void simulate(D &d,const char*name,int start,int width,int mode){
 vector<u8> before(d.records.size());int prior=0;
 for(int g:{CLOCK6,HASH})for(int seed:{0,11,31}){
   if(mode&&(g==CLOCK6||seed==31))continue;
   for(int j=0;j<MODELS;j++){
     if(mode&&j!=BASE&&j!=PROVIDER&&j!=ALL32&&j!=PROV32&&j!=BIG0&&j!=RAND9&&j!=CONST16)continue;
     Witness trial;trial.run(d,name,seed,g,j,before,prior,start,width);
   }
 }
}
}
#ifndef WITNESS_LIB
int main(int argc,char**argv){
 using namespace witness;
 if(argc==3){Data d(argv[1]);simulate(d,argv[2],START,0,0);}
 else{assert(argc==6);int w=atoi(argv[3]);LargeData d(argv[1],w,atoi(argv[4]),atoi(argv[5]));simulate(d,argv[2],d.first,w,1);}
}
#endif
