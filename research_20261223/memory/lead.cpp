// Necessary activation windows for a deterministic, demand-independent prefetch oracle.
// All fixed graph assumptions of ../frontier/cut/model.hh apply, including branch marks.
#include "cohort.hh"
#include "energy.hh"
struct Lead {
   Graph& g;
   Episode e;
   int n,warm;
   vector<Time> flat;
   vector<int> ren,gate;
   int mandatory=0,deep=0,upper=0,upper_deep=0,misses_deep=0,required_latency=0;
   Lead(Graph& g,int warm):g(g),e(g,warm,true),n(g.n),warm(warm),ren(n+1),gate(n+1){
      for(int i:e.ids)g.recs[i].lat=4;
      int flat_finish=e.replay();assert(flat_finish==e.total-e.gain);
      flat=g.times;
      for(int i=1;i<=n;i++){
         ren[i]=flat[i].ren;gate[i]=g.recs[i-1].miss?i:gate[i-1];
         assert(ren[i]>=ren[i-1]);
         if(e.price[i]){
            int latest=e.deadline[i]-e.orig[i];
            int issue=ren[i]+2;auto&r=g.recs[i];
            for(int j=0;j<r.parents;j++)issue=max(issue,flat[r.producer[j]].done);
            assert(bool(e.restore[i])==(issue>latest));
            misses_deep+=e.orig[i]==170;
            if(e.restore[i]){mandatory++;deep+=e.orig[i]==170;required_latency+=e.orig[i];}
         }
      }
      // Construct one subset that reaches exactly the all-hit target.
      for(int i=warm+1;i<=n;i++){
         if(e.price[i])g.recs[i].lat=e.orig[i];
         auto t=g.step(i,g.times);
         if(e.price[i]){
            if(t.done>e.deadline[i]){
               upper++;upper_deep+=e.orig[i]==170;
               g.recs[i].lat=4;t=g.step(i,g.times);
               assert(t.done<=e.deadline[i]);
            }else assert(!e.restore[i]);
            g.recs[i].lat=4;
         }
         g.times[i]=t;
      }
      assert(g.times[n].ret==flat_finish);
   }
   int simulate(int distance,int barrier){
       for(int i=warm+1;i<=n;i++){
          auto t=g.step(i,g.times);
          if(e.price[i]){
             int j=max(0,i-distance);if(barrier)j=max(j,gate[i]);
             int start=j==i?t.ren:g.times[j].ren;
             t.done=max(t.done,start+e.orig[i]);t.ret=max(t.ret,t.done);
          }
          g.times[i]=t;
       }
       int saved=e.total-g.times[n].ret;
       assert(saved>=0&&saved<=e.gain);
       if(distance>=1024&&!barrier)assert(saved==e.gain);
       return saved;
   }
   void analyze(string id,int distance,int barrier){
       int possible=0,possible_deep=0,admitted=0,admitted_deep=0;
       int missed=0,peak=0,start=-1;long long window_sum=0;
       vector<Job> energy;
       priority_queue<int,vector<int>,greater<int>> jobs;
       vector<pair<int,int>> forced;
       auto serve=[&](int until){
          while(start<until&&!jobs.empty()){
              if(jobs.top()<start)missed++;
              else start++;
              jobs.pop();
          }
          start=until;
       };
       for(int i:e.ids)if(e.restore[i]){
          int j=max(0,i-distance);if(barrier)j=max(j,gate[i]);
          int release=ren[j],latest=e.deadline[i]-e.orig[i];
          int service=e.orig[i];
          if(release>latest)continue;
          possible++;possible_deep+=service==170;
          if(getenv("ENERGY"))energy.push_back({release,latest,service});
          window_sum+=latest-release+1;
          serve(release);jobs.push(latest);
          // Common occupancy shared by every feasible launch within this job's window.
          if(latest<release+service){
             forced.emplace_back(latest,1);forced.emplace_back(release+service,-1);
             admitted++;admitted_deep+=service==170;
          }
       }
       serve(INT_MAX/2);
       sort(forced.begin(),forced.end());
       int active=0;for(auto [t,delta]:forced){(void)t;active+=delta;peak=max(peak,active);}
       assert(active==0);
       int saved=simulate(distance,barrier);
       if(possible<mandatory)assert(saved<e.gain);
       cout<<id<<","<<n-warm<<","<<distance<<","<<barrier<<","<<e.span<<","<<e.gain<<","<<e.ids.size()<<","<<mandatory<<","<<upper<<","<<misses_deep<<","<<deep<<","<<upper_deep<<","<<required_latency
           <<","<<possible<<","<<possible_deep<<","<<missed<<","<<admitted<<","<<admitted_deep<<","<<peak<<","<<window_sum<<","<<saved;
       if(getenv("ENERGY")){
          Peak p=bound(energy,peak);
          cout<<","<<p.time<<","<<p.length<<","<<p.energy<<","<<(p.energy+p.length-1)/p.length;
       }
       cout<<endl;
   }
};
int main(int argc,char** argv){
  assert(argc==6);int n=atoi(argv[3]),warm=atoi(argv[4]),cfg=atoi(argv[5]);
  Graph g(n,384,6,10,2);
  g.read(argv[1],!string(argv[1]).ends_with(".gz"),false);
  if(cfg)for(int i=1;i<=n;i++){
     if(cfg&1)g.recs[i].fill=0;
     if(cfg&2)g.recs[i].store=0;
     if(cfg&4)g.recs[i].miss=false;
     g.times[i]=g.step(i,g.times);
  }
  Lead p(g,warm);
  for(int d:{0,32,64,128,256,384,512,768,1024})for(int b:{0,1})p.analyze(argv[2],d,b);
}
