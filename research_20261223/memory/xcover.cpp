// Independent explicit role replay over generated v2-like x86 kernels.
#include "mdpcover.hh"
int main(int argc,char**argv){
  assert(argc==5);int n=0,m=0;ifstream f(argv[2]);f>>n>>m;
  assert(n>1024);n--;int warm=max(512,n/6);
  unordered_map<U,int> masks;
  for(int k=0;k<m;k++){
     U pc,bytes;int count,width,num,from,a,b,c,duplicate;
     f>>pc>>count>>width>>num>>from>>a>>b>>c>>duplicate>>bytes;
     assert(f);
     if(width!=1&&!duplicate)masks[pc]=bool(a)+2*bool(b)+4*bool(c);
  }
  Graph g(n,384,6,10,2);g.read(argv[1],true,false);
  Replay raw(g,warm);raw.ingest(argv[1]);Hazard h(g,raw,argv[1]);Predict pred(g,raw,h);
  roles::Proof p(argv[1],n);roles::filter(p);roles::ByteOrders orders(p,argv[1],n);orders.solve(4);
  vector<int> baseline(n+1),actual(n+1);
  int checked=0,advanced=0;
  for(int j=1;j<=n;j++)if(raw.m[j].write){
      auto& s=h.slots[j];auto& record=g.recs[j];int t=g.times[j].ren+2;
      auto it=masks.find(record.pc);
      for(int k=0;k<record.parents;k++)t=max(t,g.times[record.producer[k]].done);
      baseline[j]=t;
      if(it!=masks.end()){
          checked++;
          int release=g.times[j].ren+2;
          for(int k=0;k<3;k++)if(it->second&(1<<k))release=max(release,s.ready[k]);
          advanced+=release<t;t=release;
      }
      actual[j]=t;
  }
  auto explicit_score=[&](const vector<int>& times){
      Score out{};
      for(auto& v:pred.rows){
          int a=v.issue;
          auto& r=raw.m[v.i];
          for(int k=r.begin;k<r.limit;k++)a=max(a,times[raw.producers[k]]);
          for(int alg=0;alg<Algorithms;alg++){
             int ready=max(v.issue,times[v.choice[alg]]);
             int off=metrics*alg;
             out[off]+=a>ready;out[off+1]+=a-ready>3;
             out[off+2]+=max(0,ready-a);out[off+3]+=ready-v.issue;
          }
      }
      for(int k=0;k<metrics;k++){
         out[Algorithms*metrics+k]=out[Path*metrics+k]-out[Distance*metrics+k];
         out[(Algorithms+1)*metrics+k]=out[Path*metrics+k]-out[Writer*metrics+k];
         out[(Algorithms+2)*metrics+k]=out[Path*metrics+k]-out[Strict*metrics+k];
      }
      return out;
  };
  auto plain=explicit_score(baseline),truth=explicit_score(actual);
  for(int model=0;model<3;model++){
     orders.select(model);
     Evaluate interval(g,h,pred,p,3+model,false);
     int matches=0;
     for(size_t k=0;k<truth.size();k++){
       auto lo=interval.score.lo[k],hi=interval.score.hi[k];
       if(lo>truth[k]||hi<truth[k])cerr<<argv[3]<<" "<<argv[4]<<" "<<model<<" "<<k<<" "<<lo<<".."<<hi<<" expected "<<truth[k]<<endl;
       assert(lo<=truth[k]&&hi>=truth[k]);matches+=lo==hi;
     }
     int d=Path*metrics;
     cout<<argv[3]<<","<<argv[4]<<","<<model<<","<<checked<<","<<advanced<<","<<matches<<","<<plain[0]<<","<<truth[0]
         <<","<<interval.score.lo[0]<<","<<interval.score.hi[0]<<","<<plain[d]<<","<<truth[d]<<","<<interval.score.lo[d]<<","<<interval.score.hi[d]<<endl;
  }
}
