#include "restrict.hh"
int main(int argc,char**argv){
   assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);
   Graph g(n,384,6,10,2);g.read(argv[1],true,false);
   Replay raw(g,warm);raw.ingest(argv[1]);roles::Proof p(argv[1],n);
   fuse::Model model(g,raw,p,argv[1]);fuse::Constrain ctrl(model,argv[1]);
   auto raw0=model.run(2,0,0),raw1=model.run(2,0,1);
   for(int mode=0;mode<5;mode++){
      ctrl.choose(mode);
      auto x=model.run(2,1,1),y=model.run(2,2,1);
      ctrl.fixed(true);auto early=model.run(2,3,1);
      ctrl.fixed(false);auto late=model.run(2,3,1);
      assert(x.span<=early.span&&early.span<=y.span&&x.span<=late.span&&late.span<=y.span&&y.span<=raw1.span);
      cout<<argv[2]<<","<<mode<<","<<model.eligible<<","<<ctrl.pat<<","<<ctrl.tied<<","<<ctrl.forced<<","<<ctrl.empty<<","<<ctrl.exact<<","<<ctrl.changed
          <<","<<raw0.span<<","<<raw1.span<<","<<x.span<<","<<early.span<<","<<late.span<<","<<y.span<<","<<x.faster<<","<<y.faster<<endl;
   }
}
