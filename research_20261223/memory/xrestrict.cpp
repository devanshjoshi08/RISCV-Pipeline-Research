#include "restrict.hh"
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
   fuse::Constrain ctrl(model,argv[1]);
   for(int mode=0;mode<=4;mode++){
      ctrl.choose(mode);
      int bad=0,excluded=0;
      for(int i=1;i<=n;i++){
         auto&x=model.inputs[i];
         if(!x.masks)continue;
         bad+=!(x.masks&(1U<<x.truth));
         excluded+=!(ctrl.active.at(g.recs[i].pc)&(1U<<x.truth));
      }
      auto a=model.run(2,0,1),x=model.run(2,1,1),y=model.run(2,2,1),z=model.run(2,3,1);
      assert(!model.conflict&&z.span<=a.span);
      if(mode<=2)assert(!excluded&&!bad&&x.span<=z.span&&z.span<=y.span);
      cout<<argv[3]<<","<<n<<","<<mode<<","<<checked<<","<<excluded<<","<<bad<<","<<ctrl.empty<<","<<model.eligible<<","<<ctrl.exact<<","<<ctrl.forced
          <<","<<a.span<<","<<x.span<<","<<z.span<<","<<y.span<<endl;
   }
}
