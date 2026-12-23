// Short falsification with a dynamic weak-provider chooser, pseudo-new
// allocation suppression, and optional path history alongside directions.
#define WITNESS_LIB
#include "witness.cc"
namespace guard{
using namespace phase;
enum Model{BASE,ALL,BOTH,DEFER,SUPPRESS,SELECT,UNBOUND,N};
const char*labels[]={"base","all32","both","defer","suppress","select","unbounded"};
struct Item{u64 gh=0,path=0;bool valid=false;};
struct Memory{
 Item latest[2][4];
 void remember(bool dir,Item v){auto&h=latest[dir];for(int j=3;j>0;j--)h[j]=h[j-1];h[0]=v;}
 void masks(Item now,bool dir,int&same,int&opp)const{
   for(int d=0;d<2;d++)for(auto&x:latest[d])if(x.valid){
      int b=countr_zero((x.gh^now.gh)|(x.path^now.path));
      for(int j=0;j<T;j++)(d==dir?same:opp)|=int(b>=H[j])<<j;
   }
 }
};
struct Ring{
 using U=__uint128_t;
 U gh=0,path=0;uint16_t tags[32]{};int n=0;
 void masks(Item now,const Step&e,int&same,int&opp)const{
   assert(now.gh==u64(gh)&&now.path==u64(path));
   for(int k=1;k<=min(32,n);k++)if(tags[(n-k)&31]==(scramble(e.pc)&1023)){
      int b=countr_zero((u64(gh>>k)^now.gh)|(u64(path>>k)^now.path));
      bool dir=(gh>>(k-1))&1;
      for(int j=0;j<T;j++)(dir==e.actual?same:opp)|=int(b>=H[j])<<j;
   }
 }
 void retire(const Step&e,bool mix){gh=gh*2+e.actual;path=path*2+(mix&&(scramble(e.pc)&1));tags[n++&31]=scramble(e.pc)&1023;}
};
struct Token{Packet p;u8 mask,rnd;bool train,alt;};
struct Guard:Trial{
 int total=0,miss=0,changed=0,alloc=0,writes=0,blocked=0,over=0,sep=0;
 int8_t choose[256]{};Ring ring;int credit=0;
 vector<Memory> recent;
 static int index(const Step&e,int src){return (scramble(e.pc)&63)*4+(src>>1);}
 int decide(const Step&e,const Token&t,Item now,int model,int seed,bool score){
   int m=t.mask;
   if(t.p.src>=0&&(t.p.ctr>=4)==e.actual)return -2;
   if(model==BASE)return t.p.alloc;
   int same=0,opp=0;
   if(model==UNBOUND)recent[e.pcid].masks(now,e.actual,same,opp);
   else ring.masks(now,e,same,opp);
   int eligible=m&~opp;
   if(score)sep+=bool(same&eligible);
   if(model==DEFER){
     bool pay=credit>0&&(scramble(e.n^scramble(315+seed))&7)==0;
     credit+=!eligible;credit-=pay;
     return pay?-2:t.p.alloc;
   }
   if(!eligible)return model==SELECT?t.p.alloc:-2;
   if(model==SUPPRESS)return t.p.alloc;
   if((model==BOTH||model==UNBOUND)&&(eligible&same))eligible&=same;
   return bank(eligible,t.rnd);
 }
 template<class D>void run(const D&d,const vector<u64>&path,const char*name,bool mix,int seed,int model,vector<u8>&before,int&prior,int start){
   size_t front=0;vector<Token> q(d.records.size());if(model==UNBOUND)recent.resize(d.pcs);
   auto retire=[&](int i){
      auto&e=d.records[i];auto t=q[i];auto p=t.p;bool active=e.n>start;
      if(t.train){
        auto&v=choose[index(e,p.src)];v=clamp(int(v)+(t.alt==e.actual?1:-1),-8,7);
      }
      Item now{e.history,path[i],true};
      if(p.pred!=e.actual&&t.mask){
        int a=decide(e,t,now,model,seed,active);
        if(active){alloc++;blocked+=a<0;writes+=a>=0;over+=a>=0&&a!=p.alloc;}
        p.alloc=a;
      }
      update(e,p);
      if(model==UNBOUND)recent[e.pcid].remember(e.actual,now);
      ring.retire(e,mix);
   };
   for(size_t i=0;i<d.records.size();i++){
      auto&e=d.records[i];while(front<i&&d.records[front].ready<=e.fetch)retire(front++);
      aging(e.fetch);int m,rnd=scramble(scramble(413+seed)^u64(e.n))&63;
      Packet p=lookup(e,rnd,m);bool raw=p.ctr>=4,alt=p.pred;
      bool train=p.src>=0&&(p.ctr==3||p.ctr==4)&&raw!=alt;
      if(train&&choose[index(e,p.src)]<0){p.pred=raw;p.alt_disagrees=!p.alt_disagrees;}
      q[i]={p,u8(m),u8(rnd),train,alt};
      if(model==BASE)before[i]=p.pred;
      if(e.n>start){total++;miss+=p.pred!=e.actual;changed+=p.pred!=before[i];}
   }
   while(front<d.records.size())retire(front++);
   if(model==BASE)prior=miss;
   printf("%s,%s,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",name,mix?"path":"directions",seed,labels[model],total,prior,miss,changed,alloc,writes,blocked,over,sep);
 }
};
}
template<class D>void run_all(D &d,const char*name,bool extra,int start){
 using namespace guard;
 vector<u8> before(d.records.size());int prior=0;vector<u64> path(before.size());
 for(bool mix:{false,true}){
    if(extra&&!mix)continue;
    if(mix){
      u64 hist=0;
      for(size_t i=0;i<d.records.size();i++){
        auto&e=d.records[i];path[i]=hist;
        for(int j=0;j<T;j++){
          u64 p=hist&(~u64(0)>>(64-H[j]));
          int x=fold(p,B[j]),y=fold(p,W[j]);
          e.idx[j]^=(((x<<1)|(x>>(B[j]-1)))&((1<<B[j])-1))*L;
          e.tag[j]^=((y<<2)|(y>>(W[j]-2)))&((1<<W[j])-1);
        }
        hist=hist*2+(scramble(e.pc)&1);
      }
    }
    for(int seed:{0,11,31,39,53})for(int m=0;m<N;m++){
       if(extra&&(seed>11||m==DEFER))continue;
       Guard a;a.run(d,path,name,mix,seed,m,before,prior,start);
    }
 }
}
int main(int argc,char**argv){
 if(argc==3){phase::Data d(argv[1]);run_all(d,argv[2],false,phase::START);}
 else{assert(argc==6);witness::LargeData d(argv[1],atoi(argv[3]),atoi(argv[4]),atoi(argv[5]));run_all(d,argv[2],true,d.first);}
}
