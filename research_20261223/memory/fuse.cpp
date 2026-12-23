#include "fuse.hh"
int main(int argc,char**argv){
   assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);
   Graph g(n,384,6,10,2);g.read(argv[1],true,false);
   Replay raw(g,warm);raw.ingest(argv[1]);roles::Proof p(argv[1],n);
   fuse::Model model(g,raw,p,argv[1]);
   for(int scope=0;scope<3;scope++)for(int limit=0;limit<3;limit++)for(int alu=0;alu<=1;alu++){
      if(limit&&(scope!=2||alu))continue;
      auto a=model.run(scope,0,alu,limit),x=model.run(scope,1,alu,limit),y=model.run(scope,2,alu,limit);
      assert(x.span<=y.span&&y.span<=a.span);
      cout<<argv[2]<<","<<scope<<","<<limit<<","<<alu<<","<<model.eligible<<","<<model.rmw<<","<<model.allRmw<<","<<model.nonread<<","<<model.conflict<<","<<model.must
          <<","<<a.span<<","<<x.span<<","<<y.span<<","<<x.faster<<","<<y.faster<<","<<x.affected<<","<<y.affected<<","<<x.total<<","<<y.total<<endl;
   }
}
