#include "cause.hh"
int main(int argc,char**argv){
  assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);assert(warm>384&&n>warm);
  Graph g(n,384,6,10,2);g.read(argv[1],!string(argv[1]).ends_with(".gz"),false);
  Replay raw(g,warm);raw.ingest(argv[1]);CauseStudy p(g,raw);
  for(int gated:{0,1})for(int req:{0,1,2})
    for(int k:{0,1,2,4,8,14,15,16,31})if(req!=1||k==0||k==15)p.run(argv[2],gated,req,k,[](int,auto&){return 0;});
}
