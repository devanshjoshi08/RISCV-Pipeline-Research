#define ROW_BARRIER
#include "barrier.cpp"
#include <set>
#include <map>

struct Batches{
 Transcript t;
 vector<vector<Key>> pop;
 int under=0;
 Batches(Solver& model,const Row&q,size_t ef,size_t width){
   auto& ix=model.ix;Max best;Min pending;vector<bool> seen(ix.cap);
   Id root=ix.seed(q,[](Id){});seen[root]=true;
   Key first{unsigned(ix.dist(root,q)),root};
   best.push(first);pending.push(first);
   auto cutoff=[&](){return best.size()<ef?inf:best.top();};
   while(!pending.empty()&&pending.top()<=cutoff()){
      auto& now=pop.emplace_back();
      while(now.size()<width&&!pending.empty()&&pending.top()<=cutoff()){
        now.push_back(pending.top());pending.pop();
      }
      if(now.size()<width)under++;
      Round epoch{now.size()==width?now.back():cutoff(),inf,{}};
      for(auto node:now){
        auto* p=ix.g.get_linklist0(node.second);int n=ix.g.getListCount(p);
        for(int j=1;j<=n;j++){
           Id id=p[j];if(seen.at(id))continue;
           seen[id]=true;auto pt=model.score(id,q,cutoff());epoch.discovered.push_back(pt);
           if(pt.value<cutoff()){consider(best,ef,pt.value);pending.push(pt.value);}
        }
      }
      epoch.after=cutoff();t.steps.push_back(std::move(epoch));
   }
   t.stop=cutoff();
   while(!best.empty()){t.final.push_back(best.top());best.pop();}
 }
};

struct Cost{
 int w=0,lines=0,peak=0,forced=0,carry=0,extra=0;
};
template<class FN>
Cost replay_batch(const Batches& b,int ef,int width,int slots,int grain,bool adaptive,bool deferred,FN score){
 set<Key> exact,pending;
 map<Key,int> ctx;
 auto limit=[&](){return int(exact.size())<ef?inf:*exact.rbegin();};
 auto admit=[&](Key x){
     if(x>limit())return;
     exact.insert(x);pending.insert(x);
     if(int(exact.size())>ef){auto y=*exact.rbegin();exact.erase(y);pending.erase(y);}
 };
 auto threshold=[&](){
    if(!deferred||int(pending.size())<width)return limit();
    return *next(pending.begin(),width-1);
 };
 admit(b.pop.front().front());
 Cost cost;
 for(int step=0;step<int(b.t.steps.size());step++){
   auto &truth=b.pop[step];auto &epoch=b.t.steps[step];
   int n=min<int>(width,pending.size());
   ensure(n==int(truth.size())&&equal(truth.begin(),truth.end(),pending.begin()),"batch order");
   while(n--)pending.erase(pending.begin());
   cost.carry=max(cost.carry,int(ctx.size()));
   for(auto&p:epoch.discovered)ctx.emplace(Key{0,p.value.second},0);
   cost.peak=max(cost.peak,int(ctx.size()));
   struct Ask{Id id;int depth;};
   vector<Ask> ask;
   while(!ctx.empty()){
      Key stop=threshold();
      if(ctx.begin()->first>stop&&int(ctx.size())<=2*ef)break;
      int left=slots;ask.clear();
      while(!ctx.empty()&&left){
        auto it=ctx.begin();
        bool over=it->first>stop;
        if(over&&int(ctx.size())<=2*ef)break;
        int advance=min({steps-it->second,grain,left});
        if(over)cost.forced+=advance;
        ask.push_back({it->first.second,it->second+advance});left-=advance;
        ctx.erase(it);
      }
      if(adaptive&&left){
        for(auto& a:ask){
           int spare=min(steps-a.depth,left);
           a.depth+=spare;left-=spare;cost.extra+=spare;
           if(!left)break;
        }
      }
      ensure(left<slots,"progress");cost.w++;cost.lines+=slots-left;
      for(auto a:ask){
         Key updated{score(a.id,a.depth-1),a.id};
         if(a.depth==steps)admit(updated);
         else if(updated<=limit())ctx.emplace(updated,a.depth);
      }
      while(!ctx.empty()&&ctx.rbegin()->first>limit())ctx.erase(prev(ctx.end()));
   }
 }
 ensure(pending.empty()&&ctx.empty()&&b.t.final.size()==exact.size()&&equal(exact.rbegin(),exact.rend(),b.t.final.begin()),"batch final");
 return cost;
}
#ifndef ALT_BATCH
int main(int argc,char**argv){
 ensure(argc>=6,"n q m efc ef...");
 Index ix(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),atoi(argv[4]));
#ifdef FASHION
 PackedDB db(ix,true);
#endif
 Solver model(ix);
 cout<<"dim,query,ef,batch,epochs,short,expanded,full,group,needed,slots,fullrounds,grain,adaptive,deferred,lines,rounds,peak,carry,forced,extra\n";
 int first=param("FIRSTQ",0);
 for(int e=5;e<argc;e++){
   int ef=atoi(argv[e]);
   for(int i=first;i<int(ix.queries.size());i++){
      auto&q=ix.queries[i];
      for(int width:{1,4,16}){
         if(width>ef)continue;
         Batches b(model,q,ef,width);auto &t=b.t;
#ifdef FASHION
         auto v=paths(q,db,t,0);
         auto score=[&](Id id,int k){return v[id][k];};
         vector<int> grains{1,2,4,6,8,13};
#else
         vector<array<unsigned,2>> v(ix.cap);
         for(auto&r:t.steps)for(auto&p:r.discovered)v[p.value.second]={p.bound[4],p.value.first};
         auto score=[&](Id id,int k){return v[id][k];};
         vector<int> grains{1,2};
#endif
         Envelope oracle(t.steps.size());
         oracle.build(t,[&](const Point&p,int k){return score(p.value.second,k);});
         int expanded=0;for(auto&z:b.pop)expanded+=z.size();
         for(int slots:{8,16,32,64}){
            int fullrounds=0;
            for(auto&g:oracle.full)fullrounds+=(g+slots-1)/slots;
            for(int grain:grains)for(int a=0;a<=int(grain!=steps);a++)for(int mode=0;mode<2;mode++){
               auto result=replay_batch(b,ef,width,slots,grain,a,mode,score);
               ensure(result.lines>=int(mode?oracle.total:oracle.group),"compulsory jobs");
               ensure(result.peak<=2*ef+2*ix.degree*width&&result.carry<=2*ef,"capacity");
               cout<<dim<<","<<i<<","<<ef<<","<<width<<","<<t.steps.size()<<","<<b.under<<","<<expanded<<","<<oracle.all<<","<<oracle.group<<","<<oracle.total<<","<<slots<<","<<fullrounds<<","<<grain<<","<<a<<","<<mode<<","<<result.lines<<","<<result.w<<","<<result.peak<<","<<result.carry<<","<<result.forced<<","<<result.extra<<"\n";
            }
         }
      }
   }
   cout.flush();
 }
}
#endif
