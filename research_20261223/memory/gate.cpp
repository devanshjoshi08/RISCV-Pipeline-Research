// Perfect-address ceiling for path-limited vs path-independent trigger classes.
// Prior line/page and stride tests are optimistic existence checks, not hardware.
#include "../frontier/cut/model.hh"
using namespace cut;
struct History {
  struct Entry{U address=0;int n=0;};
  array<Entry,65> hist{};
  int count=0;
  int match(U target,int n){
     int found=n;
     for(int j=1;j<min(count,65);j++){
        Entry a=hist[(count-j)%65],b=hist[(count-j-1)%65];
        auto step=static_cast<int64_t>(a.address-b.address);
        if(!step||step<=-(1LL<<26)||step>=(1LL<<26))continue;
        auto diff=static_cast<int64_t>(target-a.address);
        if(diff<=-(1LL<<32)||diff>=(1LL<<32))continue;
        int64_t k=clamp<int64_t>(diff/step,1,64);
        // A hit anywhere in the line is sufficient. A one-step rounding interval
        // covers both signs including k=1 and k=64 at the boundaries.
        for(auto t:{k-1,k,k+1})if(t>=1&&t<=64&&(a.address+t*step)>>6==target>>6)found=min(found,a.n);
     }
     hist[count++%65]={target,n};return found;
  }
};
struct Pilot{
   struct Miss{
       int i,lat,gate,line,page,region,stride,unioned;
   };
   Graph& g;int warm,n,base,flat;
   vector<Miss> misses;
   vector<int> gates{0},issue;
   vector<U> last;
   Pilot(Graph& g,int warm):g(g),warm(warm),n(g.n),issue(g.n+1){
      base=g.times[n].ret;
   }
   void inspect(string path){
      unordered_map<U,int> first_line,first_page;
      unordered_map<U,History> state;
      auto one=[&](int i,U pc,U ea,U store){
         auto& r=g.recs[i];assert(pc==r.pc);
         if(ea){
            if(r.lat>4&&i>warm){
               int f=i,p=i,b=i;
               auto found=first_line.find(ea>>6);if(found!=first_line.end())f=found->second;
               auto pg=first_page.find(ea>>12);if(pg!=first_page.end())p=pg->second;
               b=p;
               if(((ea>>6)&63)<8||((ea>>6)&63)>=56)for(int k=-8;k<=8;k++){
                  auto q=first_line.find((ea>>6)+k);if(q!=first_line.end())b=min(b,q->second);
               }
               int s=state[pc].match(ea,i);
               misses.push_back({i,r.lat,int(gates.size())-1,f,p,b,s,min(s,b)});
               r.lat=4;
            }else{
               auto& h=state[pc];h.hist[h.count++%65]={ea,i};
            }
         }
         if(r.miss)gates.push_back(i+1);
         for(U a:{ea,store})if(a){first_line.try_emplace(a>>6,i);first_page.try_emplace(a>>12,i);}
      };
      if(path.ends_with(".gz")){
        Source f(path.c_str());Rec a;
        for(int i=1;i<=n;i++){
           if(!f.read(a))throw runtime_error("short CBP");
           one(i,a.pc,a.kind==1?a.ea:0,a.kind==2?a.ea:0);
        }
      }else{
        v2::Stream f(path.c_str());
        for(int i=1;i<=n;i++){auto r=f.next();one(i,r.pc(),r.address(0),r.address(4));}
      }
      for(int i=1;i<=n;i++){
         if(i>warm)g.times[i]=g.step(i,g.times);
         issue[i]=g.times[i].ren+2;auto& r=g.recs[i];
         for(int k=0;k<r.parents;k++)issue[i]=max(issue[i],g.times[r.producer[k]].done);
      }
      flat=g.times[n].ret;
   }
   int run(string id,int distance,int crossings,int model,bool delayed){
      size_t p=0;int prior=0,early=0,gate_limited=0;
      for(int i=warm+1;i<=n;i++){
         auto t=g.step(i,g.times);
         if(delayed){
            auto& r=g.recs[i];issue[i]=t.ren+2;
            for(int k=0;k<r.parents;k++)issue[i]=max(issue[i],g.times[r.producer[k]].done);
         }
         if(p<misses.size()&&misses[p].i==i){
            auto& m=misses[p++];
            int gate=crossings<0?0:gates[max(0,m.gate-crossings)];
            int horizon=max(0,i-distance);
            int trigger=model==1?m.line:model==2?m.page:model==3?m.region:model==4?m.stride:model==5?m.unioned:i;
            int ordinary=gate==i?t.ren:g.times[gate].ren;
            int age=horizon==i?t.ren:g.times[horizon].ren;
            int speculative=trigger==i?t.ren:delayed?issue[trigger]:g.times[trigger].ren;
            int start=max(age,min(ordinary,speculative));
            prior+=trigger<i;early+=start<ordinary;gate_limited+=ordinary>age;
            t.done=max(t.done,start+m.lat);
            t.ret=max(t.ret,t.done);
         }
         g.times[i]=t;
      }
      assert(p==misses.size());
      int span=g.times[n].ret;
      assert(span<=base&&span>=flat);
      cout<<id<<","<<n-warm<<","<<distance<<","<<crossings<<","<<model<<","<<delayed<<","<<base-g.times[warm].ret<<","<<base-flat<<","<<misses.size()<<","<<gates.size()-1<<","<<prior<<","<<early<<","<<gate_limited<<","<<base-span<<endl;
      return base-span;
   }
};
int main(int argc,char**argv){
   assert(argc==6);
   int n=atoi(argv[3]),warm=atoi(argv[4]),cfg=atoi(argv[5]);
   Graph g(n,384,6,10,2);
   g.read(argv[1],!string(argv[1]).ends_with(".gz"),false);
   if(cfg)for(int i=1;i<=n;i++){
      if(cfg&1)g.recs[i].fill=0;
      if(cfg&2)g.recs[i].store=0;
      if(cfg&4)g.recs[i].miss=g.recs[i].miss&&bool(scramble(i^913)&1);
      g.times[i]=g.step(i,g.times);
   }
   Pilot p(g,warm);p.inspect(argv[1]);
   for(int d:{384,1024}){
      for(int k:{-1,0,1,2,4,8})p.run(argv[2],d,k,0,false);
      for(int m:{1,2,3,4,5})p.run(argv[2],d,0,m,false);
      p.run(argv[2],d,0,5,true);
      for(int k:{1,2,4})p.run(argv[2],d,k,5,false);
   }
}
