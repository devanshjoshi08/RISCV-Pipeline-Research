#include "fuse.hh"
int main(int argc,char**argv){
   assert(argc==4);int n=0,m=0;ifstream labels(argv[2]);labels>>n>>m;
   unordered_map<U,int> truth;
   for(int k=0;k<m;k++){
       U pc;int mask;labels>>pc>>mask;assert(labels&&!truth.contains(pc));truth[pc]=mask;
   }
   assert(n>1024);n--;int warm=max(512,n/6);
   Graph g(n,384,6,10,2);g.read(argv[1],true,false);
   Replay raw(g,warm);raw.ingest(argv[1]);roles::Proof p(argv[1],n);
   fuse::Model model(g,raw,p,argv[1]);
   int checked=0,unresolved=0;
   for(int i=1;i<=n;i++){
      auto& x=model.inputs[i];
      if(!x.masks)continue;
      auto it=truth.find(g.recs[i].pc);assert(it!=truth.end());
      x.truth=it->second;assert(x.masks&(1U<<x.truth));
      checked++;unresolved+=!has_single_bit(x.masks);
   }
   for(int scope=0;scope<3;scope++)for(int alu=0;alu<=1;alu++){
      auto a=model.run(scope,0,alu),x=model.run(scope,1,alu),y=model.run(scope,2,alu),z=model.run(scope,3,alu);
      assert(!model.conflict&&x.span<=z.span&&z.span<=y.span&&y.span<=a.span);
      cout<<argv[3]<<","<<n<<","<<scope<<","<<alu<<","<<checked<<","<<unresolved<<","<<model.eligible<<","<<model.rmw<<","<<model.nonread
          <<","<<a.span<<","<<x.span<<","<<z.span<<","<<y.span<<","<<x.faster<<","<<z.faster<<","<<y.faster<<endl;
   }
}
