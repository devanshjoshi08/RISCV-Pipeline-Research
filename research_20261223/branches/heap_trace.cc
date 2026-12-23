#include "macro.h"
#include "rank_branch.hh"
namespace {
constexpr u64 base=0xfffff0d80000ULL;
constexpr int delay[]={0,16,32,64,96,128,192,256};
constexpr int D=sizeof(delay)/sizeof(delay[0]);
struct Pred{int n,taken,pred,hit,alt,tage,tsc,conf;unsigned long long pc;};
Pred get(ifstream&in){
 string s;Pred p{};assert(getline(in,s));
 assert(sscanf(s.c_str(),"%d,%llx,%d,%d,%d,%d,%d,%d,%d",&p.n,&p.pc,&p.taken,&p.pred,&p.hit,&p.alt,&p.tage,&p.tsc,&p.conf)==9);
 return p;
}
}
int main(int argc,char**argv){
  assert(argc==3);
  Input stream(argv[1],0,2400000);ifstream ng(argv[2]);string header;getline(ng,header);
  int latest=-1,last=0,epoch=0;int rank[64]{},known[64]{},episode=0;
  u64 actual=0;int expected=-1;bool seeded=false;
  printf("n,epoch,age,taken,pred,hit,alt,tage,tsc,conf,j,c,k,r,head,key,guess,prevcarry,safe,truth,known,mask,pure");
  for(int d:delay)printf(",need%d,fill%d,available%d",d,d,d);
  printf("\n");
  for(int n=1;n<=2400000;n++){
     auto m=stream.next();
     if(m.pc==base+0xf170){
        assert(m.load&&m.nout);latest=int(m.value[0]);last=n;
     }
     if(m.type!=COND)continue;
     auto p=get(ng);assert(p.pc==m.pc&&p.n==n&&p.taken==m.taken);
     auto&plan=heapctrl::model;
     if(m.pc==base+0xf280&&m.taken){epoch++;episode=n;seeded=true;actual=0;expected=-1;}
     if(m.pc==base+0xf184&&seeded){
        int j=plan.visits;
        assert(j>=0&&j<64&&n-last==5&&latest>=0&&latest<32);
        if(j>0)assert(expected==plan.carry[j-1]);
        int key=plan.key(j);
        printf("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%llu,%d",n,epoch,n-episode,p.taken,p.pred,p.hit,p.alt,p.tage,p.tsc,p.conf,j,plan.c,plan.k,plan.r,plan.roots[0],key,plan.guess(j),j?plan.carry[j-1]:0,int(plan.safe()),latest,last,(unsigned long long)actual,plan.suggest(j,nullptr,2));
        for(int d:delay){
            int observed[64];unsigned long long valid=0;
            for(int h=0;h<j;h++){
               if(known[h]+d<=n){observed[h]=rank[h];valid|=1ull<<h;}else observed[h]=-1;
            }
            printf(",%d,%d,%llu",plan.suggest(j,observed,0),plan.suggest(j,observed,1),valid);
        }
        printf("\n");
        expected=0;while(actual>>(latest+expected)&1)expected++;
        assert(bool(expected)!=m.taken);actual+=u64(1)<<latest;
        rank[j]=latest;known[j]=last;
     }
     plan.note(m.pc,m.taken,n);
  }
  assert(!getline(ng,header));
}
