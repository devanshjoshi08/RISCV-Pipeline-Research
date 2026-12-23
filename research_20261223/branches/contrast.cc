// B11: Does a recent same-PC pair expose which length of history would
// separate an exception and recur? This is a train-time diagnostic.
#define PHASE_LIB
#include "phase.cc"
namespace contrast{
using namespace phase;
enum Policy{REF,SHORT,LONG,MULTI,PROV,COLD,OPP,SAME,PAIR,UNCERTAIN,RESTRICT,PAIR4,PAIR4SKIP,PAIR4STRICT,IGNORE,FORCE,CHOICE,N};
const char* labels[]={"ref","short","long","multi","provider","cold","opposite","same","pair","conflict","restrict","pair4","conflict4","restrict4","skip","first_valid","filter"};
struct Case{
 u64 h[2][4]{};u8 count[2]{};
 void add(const Step&e){int t=e.actual;for(int k=3;k>0;k--)h[t][k]=h[t][k-1];h[t][0]=e.history;if(count[t]<4)count[t]++;}
 int last(const Step&e,bool t,int n)const{
   int c=-1;for(int k=0;k<n&&k<count[t];k++)c=max(c,countr_zero(h[t][k]^e.history));
   int m=0;for(int j=0;j<T;j++)m|=int(c>=H[j])<<j;
   return m;
 }
};
struct Token{Packet p;u8 mask=0,rnd=0;};
struct Adaptive:Trial{
 int miss=0,total=0,alloc=0,write=0,changed=0,blocked=0,overridden=0,separable=0;
 int adapt(int policy,Token token,const Step&e,const Case&info,bool score){
   auto p=token.p;int m=token.mask;
   int valid=info.count[0]&&info.count[1];
   int same=info.last(e,e.actual,policy>=PAIR4&&policy<=PAIR4STRICT?4:1);
   int opp=info.last(e,!e.actual,policy>=PAIR4&&policy<=PAIR4STRICT?4:1);
   int best=m&same&~opp,allowed=m&~opp;
   if(score)separable+=valid&&best;
   switch(policy){
    case REF:return p.alloc;
    case SHORT:return bank(m,m);
    case LONG:return bit_width(unsigned(m))-1;
    case MULTI:return p.alloc;
    case PROV:return p.src>=0&&(p.ctr>=4)==e.actual?-2:p.alloc;
    case COLD:return p.src>=0&&(p.ctr==3||p.ctr==4)?-2:p.alloc;
    case OPP:return allowed?bank(allowed,token.rnd):p.alloc;
    case SAME:return (same&m)?bank(m&same,token.rnd):p.alloc;
    case PAIR:case PAIR4:return valid&&best?bank(best,token.rnd):p.alloc;
    case UNCERTAIN:case PAIR4SKIP:
      if(!valid)return p.alloc;
      return best?bank(best,token.rnd):allowed?bank(allowed,token.rnd):-2;
    case RESTRICT:case PAIR4STRICT:
      return valid?best?bank(best,token.rnd):-2:p.alloc;
    case IGNORE:return -2;
    case FORCE:return valid&&best?bank(best,best):p.alloc;
    case CHOICE:return valid&&!best?-2:p.alloc;
   }
   abort();
 }
 void run(const Data&d,const char*name,int seed,int gen,int policy,vector<u8>&before,int &prior){
   size_t front=0;vector<Token> q(d.records.size());vector<Case> recent(d.pcs);
   auto retire=[&](int i){
     auto&e=d.records[i];auto t=q[i];auto p=t.p;bool score=e.n>START;
     if(p.pred!=e.actual&&t.mask){
       int a=adapt(policy,t,e,recent[e.pcid],score);
       if(score){alloc++;blocked+=a==-2;overridden+=a>=0&&a!=p.alloc;
         write+=a<0?0:policy==MULTI?popcount(t.mask):1;}
       p.alloc=a;
       if(policy==MULTI)for(int j=0;j<T;j++)if((t.mask>>j)&1){auto&c=get(j,e);c.tag=e.tag[j];c.ctr=e.actual?4:3;c.u=0;}
     }
     update(e,p);recent[e.pcid].add(e);
   };
   for(size_t i=0;i<d.records.size();i++){
     auto&e=d.records[i];
     while(front<i&&d.records[front].ready<=e.fetch)retire(front++);
     aging(e.fetch);
     int rnd=gen==CLOCK6?s6.read(e.fetch+3+seed):int(scramble(scramble(413+seed)^u64(e.n))&63);
     int m;Packet p=lookup(e,rnd,m);q[i]={p,u8(m),u8(rnd)};
     if(policy==REF)before[i]=p.pred;
     if(e.n>START){total++;changed+=p.pred!=before[i];miss+=p.pred!=e.actual;}
   }
   while(front<d.records.size())retire(front++);
   if(policy==REF)prior=miss;
   printf("%s,%s,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",name,names[gen],seed,labels[policy],total,prior,miss,changed,alloc,write,blocked,overridden,separable);
 }
};
}
#ifndef CONTRAST_LIB
int main(int argc,char**argv){
 using namespace contrast;
 assert(argc==3);Data in(argv[1]);vector<u8> before(in.records.size());int prior=0;
 for(int g:{CLOCK6,HASH})for(int seed:{0,11,31}){
    for(int j=0;j<N;j++){
      if(seed&&(j==IGNORE||j==MULTI||j==LONG||j==SHORT))continue;
      Adaptive a;a.run(in,argv[2],seed,g,j,before,prior);
    }
 }
}
#endif
