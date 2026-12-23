// Capacity lower/upper timing bracket for perfect knowledge within each lookahead window.
// Distinct fixed-duration services for charged demand fills. Store RFO and demand hits
// have independent resources. All service releases are monotone in program order.
#include "pressure.hh"
enum Kind{UNLIMITED,LOWER,LIST,HOLD};
struct Sample {
    int elapsed=0,paid=0,energy=0,packing=0,blocked=0,peak=0;
    long long work=0;
};
struct Traffic {
    Graph& g;int n,warm,original;
    vector<int> lat,gate;int misses=0;
    Traffic(Graph& g,int warm):g(g),n(g.n),warm(warm),original(g.times[n].ret-g.times[warm].ret),lat(n+1),gate(n+1){
       for(int i=1;i<=n;i++){
           gate[i]=g.recs[i-1].miss?i:gate[i-1];
           if(i>warm&&g.recs[i].lat>4){
              lat[i]=g.recs[i].lat;g.recs[i].lat=4;misses++;
           }
       }
    }
    Sample run(int distance,int gated,int budget,int cls,Kind mode){
       Pressure q(budget);Sample s;
       for(int i=warm+1;i<=n;i++){
          auto t=g.step(i,g.times);
          if(lat[i]){
             int k=max(i-distance,gated?gate[i]:0);
             int release=k==i?t.ren:g.times[k].ren;
             int completion=release+lat[i],ret=0;
             if(lat[i]>=cls){
                s.paid++;s.work+=lat[i];
                if(mode==LOWER)ret=q.bound(release,lat[i],max(t.ret,completion));
                if(mode>=LIST){
                   int hold=0;
                   if(mode==HOLD)g.each_fill(g.recs[i],[&](int p,int delay){hold=max(hold,g.times[p].done+delay);});
                   completion=q.launch(release,lat[i],hold);
                }
             }
             t.done=max(t.done,completion);
             t.ret=max(t.ret,t.done);
             if(ret>t.ret){s.blocked++;t.ret=ret;}
          }
          g.times[i]=t;
       }
       s.elapsed=g.times[n].ret-g.times[warm].ret;s.energy=q.energyWins;s.packing=q.packingWins;s.peak=q.maxwait;
       return s;
    }
    void measure(string id,int distance,int gated,int cls,int budget){
       auto z=run(distance,gated,budget,cls,UNLIMITED);
       auto a=run(distance,gated,budget,cls,LOWER);
       auto b=run(distance,gated,budget,cls,LIST);
       auto c=run(distance,gated,budget,cls,HOLD);
       assert(a.elapsed>=z.elapsed&&b.elapsed>=a.elapsed&&c.elapsed>=b.elapsed);
       cout<<id<<","<<distance<<","<<gated<<","<<cls<<","<<budget<<","<<original<<","<<misses<<","<<a.paid<<","<<a.work<<","<<z.elapsed<<","<<a.elapsed<<","<<b.elapsed<<","<<c.elapsed
           <<","<<a.blocked<<","<<a.energy<<","<<a.packing<<","<<b.peak<<","<<c.peak<<endl;
    }
};
int main(int argc,char**argv){
   assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);assert(n>warm&&warm>=1024&&n<=3000000);
   Graph g(n,384,6,10,2);g.read(argv[1],!string(argv[1]).ends_with(".gz"),false);
   Traffic t(g,warm);
   for(auto [d,b]:{pair{1024,0},pair{384,0},pair{1024,1}}){
      for(int k:{8,16,32})t.measure(argv[2],d,b,13,k);
      if(!b&&d==1024)for(int k:{8,16})t.measure(argv[2],d,b,170,k);
   }
}
