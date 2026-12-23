// B7 baseline update-lag check. Correct-path FIFO labels at a fixed age,
// drained on a base redirect. Zero means update before next control.
#include "branch_io.h"
#include "refbp.h"
struct Val{long n=0,miss=0,weak=0,weakmiss=0,same=0,samemiss=0;};
int main(int argc,char**argv){
 assert(argc==7);
 int width=atoi(argv[2]),count=atoi(argv[3]),first=atoi(argv[4]),delay=atoi(argv[5]);
 BranchInput in(argv[1],width,count);
 if(first<0)first=in.count/3;
 Reference bp(delay);
 Val out;
 for(auto&e:in.ctrl){
   if(e.type!=COND){bp.at(e.unfold(),e.n);continue;}
   bool same=false;
   for(auto&v:bp.pending)if(v.pc==e.pc&&v.n+delay>e.n){same=true;break;}
   auto g=bp.at(e.unfold(),e.n);bool miss=e.taken!=g.pred;
   if(e.n>=first){out.n++;out.miss+=miss;out.weak+=!g.confidence;out.weakmiss+=miss&&!g.confidence;out.same+=same;out.samemiss+=same&&miss;}
 }
 printf("%s,%d,%d,%ld,%ld,%ld,%ld,%ld,%ld\n",argv[6],delay,in.count-first,out.n,out.miss,out.weak,out.weakmiss,out.same,out.samemiss);
}
