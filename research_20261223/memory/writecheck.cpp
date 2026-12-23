#include "writemodel.hh"
int main(int argc,char**argv){
   assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);assert(warm>1024);
   Graph g(n,384,6,10,2);g.read(argv[1],!string(argv[1]).ends_with(".gz"),false);
   Replay r(g,warm);r.ingest(argv[1]);
   for(int mode=0;mode<=4;mode++)r.model(argv[2],mode);
}
