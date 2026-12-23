#include "hazard.hh"
int main(int argc,char**argv){
  assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);assert(warm>384&&n>warm&&getenv("SP_ENGINE")&&atoi(getenv("SP_ENGINE"))==1);
  Graph g(n,384,6,10,2);g.read(argv[1],true,false);
  Replay raw(g,warm);raw.ingest(argv[1]);Hazard p(g,raw,argv[1]);p.run(argv[2]);
}
