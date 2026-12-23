#include "mdpcover.hh"
int main(int argc,char**argv){
  assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);assert(warm>384&&n>warm&&getenv("SP_ENGINE")&&atoi(getenv("SP_ENGINE"))==1);
  Graph g(n,384,6,10,2);g.read(argv[1],true,false);
  Replay raw(g,warm);raw.ingest(argv[1]);Hazard h(g,raw,argv[1]);Predict pred(g,raw,h);
  roles::Proof p(argv[1],n);roles::filter(p);roles::ByteOrders orders(p,argv[1],n);orders.solve(4);
  for(int mode:{0,1,2,3,4,5}){
      if(mode>=3)orders.select(mode-3);
      Evaluate e(g,h,pred,p,mode,!getenv("KEEP_MISC"));e.print(argv[2],mode);
  }
}
