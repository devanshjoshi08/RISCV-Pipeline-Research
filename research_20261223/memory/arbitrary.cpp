// Endogenous, non-monotone release schedules. This is a latency bound for fixed
// distinct service jobs, not a change to an implemented arbitration policy.
#include "pressure.hh"
struct ReleaseBounds {
   Pressure frozen;
   vector<pair<int,int>> open;
   int previous=0,last=0,volume=0,packing=0,peak=0;
   long long sorted=0;
   ReleaseBounds(int K):frozen(K){}
   int add(int floor,int release,int service,int ret){
       assert(floor>=previous&&release>=floor);previous=floor;
       open.insert(lower_bound(open.begin(),open.end(),pair{release,service},greater<>()),pair{release,service});
       while(!open.empty()&&open.back().first<=floor){
           auto [r,c]=open.back();open.pop_back();
           last=max(last,frozen.bound(r,c,0));
       }
       Pressure used=frozen;
       int lower=last;
       for(auto j=open.rbegin();j!=open.rend();++j)lower=max(lower,used.bound(j->first,j->second,0));
       peak=max(peak,int(open.size()));sorted+=open.size();
       int v=(used.prefix+used.offset+used.lanes-1)/used.lanes;
       volume+=v>ret;packing+=lower>max(v,ret);
       return lower;
   }
};
struct Calendar {
   vector<vector<pair<int,int>>> occupied;
   int maxwait=0,delayed=0,holes=0;
   Calendar(int k):occupied(k){}
   int place(int r,int duration,bool append){
      int best=INT_MAX,which=-1;
      for(int k=0;k<int(occupied.size());k++){
          auto& row=occupied[k];int possible=r;
          if(!row.empty()&&row.back().second>r){
             if(append)possible=row.back().second;
             else{
                // Endpoints are strictly increasing because occupations do not overlap.
                auto it=lower_bound(row.begin(),row.end(),r,[](auto v,int t){return v.second<t;});
                while(it!=row.end()&&possible+duration>it->first){
                   possible=max(possible,it->second);++it;
                }
             }
          }
          if(possible<best){best=possible;which=k;}
          if(best==r)break;
      }
      assert(which>=0);auto& row=occupied[which];
      auto it=lower_bound(row.begin(),row.end(),pair{best,0});
      if(it!=row.end()){assert(best+duration<=it->first);holes++;}
      if(it!=row.begin())assert(prev(it)->second<=best);
      row.insert(it,pair{best,best+duration});
      maxwait=max(maxwait,best-r);delayed+=best!=r;
      return best+duration;
   }
};
enum Placement{FREE,BOUND,RESERVE,STRICT};
struct Stats{
    int span=0,blocked=0,vol=0,pack=0,delayed=0,maxwait=0,holes=0,peak=0;
    long long sorted=0;
};
struct Replay {
   Graph& g;
   int n,warm,base,misses=0;
   vector<int> delay,gate,upstream;
   vector<B> load;
   Replay(Graph& g,int w):g(g),n(g.n),warm(w),base(g.times[n].ret-g.times[w].ret),delay(n+1),gate(n+1),upstream(n+1),load(n+1){
       for(int i=1;i<=n;i++){
          auto&r=g.recs[i];load[i]=r.lat>=4;
          gate[i]=r.miss?i+1:gate[i-1];
          if(i>warm&&r.lat>4){delay[i]=r.lat;r.lat=4;misses++;}
          if(i<=warm)for(int k=0;k<r.parents;k++){
             int j=r.producer[k];upstream[i]=max(upstream[i],load[j]?g.times[j].done:upstream[j]);
          }
       }
   }
   Stats run(int policy,int distance,int budget,Placement mode){
      ReleaseBounds q(budget);Calendar cal(budget);Stats z{};
      for(int i=warm+1;i<=n;i++){
          auto& r=g.recs[i];auto t=g.step(i,g.times);
          if(policy==2||policy==3){
             int dep=0;
             for(int j=0;j<r.parents;j++){
                int x=r.producer[j];
                dep=max(dep,load[x]?g.times[x].done:upstream[x]);
             }
             upstream[i]=dep;
          }
          if(delay[i]){
             int issue=t.ren+2,direct=0;
             for(int j=0;j<r.parents;j++)direct=max(direct,g.times[r.producer[j]].done);
             issue=max(issue,direct);
             int floor=distance?g.times[i-distance].ren:t.ren;
             int release=floor;
             if(policy==0)release=issue;
             if(policy==1)release=max(floor,direct);
             if(policy==2||policy==3)release=max(floor,upstream[i]);
             if(policy==3||policy==5){
                int u=gate[i-1];
                release=max(release,u==i?t.ren:g.times[u].ren);
             }
             assert(release<=issue);
             int end=mode>=RESERVE?cal.place(release,delay[i],mode==STRICT):release+delay[i];
             t.done=max(end,t.done);t.ret=max(t.ret,t.done);
             if(mode==BOUND){
                int b=q.add(floor,release,delay[i],t.ret);
                if(b>t.ret){z.blocked++;t.ret=b;}
             }
          }
          g.times[i]=t;
      }
      z.span=g.times[n].ret-g.times[warm].ret;z.vol=q.volume;z.pack=q.packing;z.peak=q.peak;z.sorted=q.sorted;
      z.delayed=cal.delayed;z.maxwait=cal.maxwait;z.holes=cal.holes;
      if(policy==0&&mode==FREE)assert(z.span==base);
      return z;
   }
   void trace(string id,int policy,int distance,int budget){
      auto a=run(policy,distance,budget,FREE);
      auto b=run(policy,distance,budget,BOUND);
      auto c=run(policy,distance,budget,RESERVE);
      auto d=run(policy,distance,budget,STRICT);
      assert(a.span<=b.span&&b.span<=c.span&&b.span<=d.span);
      cout<<id<<","<<policy<<","<<distance<<","<<budget<<","<<misses<<","<<base<<","<<a.span<<","<<b.span<<","<<c.span<<","<<d.span
          <<","<<b.blocked<<","<<b.vol<<","<<b.pack<<","<<b.peak<<","<<b.sorted<<","<<c.delayed<<","<<c.maxwait<<","<<c.holes<<endl;
   }
};
int main(int argc,char**argv){
  assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);assert(n>warm&&warm>=384&&n<=3000000);
  Graph g(n,384,6,10,2);g.read(argv[1],!string(argv[1]).ends_with(".gz"),false);
  Replay r(g,warm);
  for(int k:{8,16})for(int p:{0,1,2,3,4})r.trace(argv[2],p,p?384:0,k);
}
