// Diagnose residual direction errors by prior occurrence, known outcome and
// target availability. Known-target derives solely from prior taken events.
// BTB sketch: 4-way 4096 total entries on taken accesses and fills only.
#include "refbp.h"
#include "branch_io.h"
namespace cold {
struct PC{int count=0,nt=0,tk=0;u64 target=0;bool prev=false;int last=-1;};
struct Set{u64 way[4]{};bool has(u64 pc)const{for(auto p:way)if(pc==p)return true;return false;}
 void touch(u64 pc){int i=0;while(i<3&&way[i]!=pc)i++;for(;i>0;i--)way[i]=way[i-1];way[0]=pc;}};
struct Bucket{
 long total=0,miss=0,firsttaken=0,known=0,covered=0,vmiss=0,repeat=0,prev=0,prevcover=0,alone=0,weak=0,high=0,unknt=0,seenmiss=0;
};
}
int main(int argc,char**argv){
 using namespace cold;assert(argc==7);
 BranchInput input(argv[1],atoi(argv[2]),atoi(argv[3]));int lag=atoi(argv[4]),shift=atoi(argv[5]);const char*name=argv[6];
 Reference ref(lag,true,shift);
 unordered_map<u64,PC> table;Set btb[1024];Bucket out[8]{};
 int mid=input.count/3;
 for(auto&e:input.ctrl){
    auto g=ref.at(e.unfold(),e.n);
    auto&set=btb[scramble(e.pc)&1023];
    if(e.type==COND){
      auto&p=table[e.pc];int n=p.count;
      int index=n<2?n:min(7,int(bit_width(unsigned(n))));
      bool err=g.pred!=e.taken,known=p.tk>0,cover=known&&set.has(e.pc);
      bool stale=e.n-p.last<lag;
      if(e.n>=mid){
        auto&b=out[index];
        b.total++;b.miss+=err;b.firsttaken+=!known&&e.taken;
        b.known+=err&&known;b.covered+=cover&&err;b.vmiss+=cover&&err&&stale;
        b.repeat+=n&&p.prev!=e.taken;b.prev+=n&&err;b.prevcover+=cover&&p.prev!=e.taken;
        b.alone+=err&&cover&&(p.nt==0);b.weak+=err&&g.confidence==0;b.high+=err&&g.confidence==2;
        b.unknt+=err&&!known&&!e.taken;b.seenmiss+=err&&!known&&e.taken;
      }
      p.count++;p.prev=e.taken;p.last=e.n;
      if(e.taken){p.tk++;p.target=e.target;}else p.nt++;
    }
    if(e.taken)set.touch(e.pc);
 }
 int j=0;for(auto&b:out){
    printf("%s,%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",name,j++,b.total,b.miss,b.firsttaken,b.known,b.covered,b.vmiss,b.repeat,b.prev,b.prevcover,b.alone,b.weak,b.high,b.unknt,b.seenmiss);
 }
}
