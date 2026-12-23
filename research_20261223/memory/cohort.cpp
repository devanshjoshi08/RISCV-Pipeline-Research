#include "cohort.hh"
int main(int argc,char**argv){
   assert(argc==6);
   int n=atoi(argv[3]),warm=atoi(argv[4]),cfg=atoi(argv[5]);assert(warm>512&&n>warm);
   Graph g(n,384,6,10,2);
   g.read(argv[1],!string(argv[1]).ends_with(".gz"),false);
   if(cfg)for(int i=1;i<=n;i++){
      if(cfg&1)g.recs[i].fill=0;
      if(cfg&2)g.recs[i].store=0;
      if(cfg&4)g.recs[i].miss=false;
      g.times[i]=g.step(i,g.times);
   }
   Episode e(g,warm);e.evaluate(argv[2]);
   return 0;
}
