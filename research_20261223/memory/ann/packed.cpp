#define EMBEDDED
#define BOUNDED
#include "codec.cpp"
#include "lazy.cpp"
#include <map>
#include <set>
struct SplitIndex{
 const Index& ix;
 Codec codec;
 vector<Half> high,low;
 explicit SplitIndex(const Index& index):ix(index),codec(index.data){
    high.reserve(ix.cap);low.reserve(ix.cap);
    for(auto& node:ix.data){
       auto x=codec.encode(node);
       high.push_back(x.prefix);low.push_back(x.tail);
    }
 }
 struct Walk{
   vector<Key> pops,best;
   unsigned heads=0,refined=0,peak=0,waves=0;
 };
 Walk search(const Row&q,size_t ef,bool eager,int batch)const{
   Walk out;
   set<Key> exact,pending;
   map<Key,int> coarse;
   vector<bool> seen(ix.cap);
   auto cutoff=[&](){return exact.size()<ef?inf:*exact.rbegin();};
   auto add=[&](Key key){
      if(key>cutoff())return;
      exact.insert(key);pending.insert(key);
      if(exact.size()>ef){Key last=*exact.rbegin();exact.erase(last);pending.erase(last);}
   };
   auto execute=[&](Key threshold){
      ensure(!coarse.empty()&&coarse.begin()->first<=threshold,"empty batch");
      out.waves++;
      for(int i=0;i<batch&&!coarse.empty()&&coarse.begin()->first<=threshold;i++){
         auto [key,offset]=*coarse.begin();coarse.erase(coarse.begin());
         Id id=key.second;
         int d=codec.refine(q,low[id],offset);out.refined++;
         ensure(d>=0&&unsigned(d)>=key.first,"bad refinement");
         add({unsigned(d),id});
      }
      while(!coarse.empty()&&coarse.rbegin()->first>cutoff())coarse.erase(prev(coarse.end()));
   };
   Id root=ix.seed(q,[](Id){});
   auto first=codec.coarse(q,high[root]);
   add({unsigned(codec.refine(q,low[root],first.offset)),root});seen[root]=true;
   while(!pending.empty()||!coarse.empty()){
      Key p=pending.empty()?inf:*pending.begin();
      if(!coarse.empty()&&coarse.begin()->first<=p){execute(p);continue;}
      pending.erase(p);out.pops.push_back(p);
      auto* list=ix.g.get_linklist0(p.second);int n=ix.g.getListCount(list);
      for(int j=1;j<=n;j++){
         Id id=list[j];if(seen.at(id))continue;seen[id]=true;
         auto part=codec.coarse(q,high[id]);out.heads++;
         Key key{unsigned(part.low),id};
         if(key<=cutoff())coarse.emplace(key,part.offset);
         if(!eager&&coarse.size()>2*ef)execute(inf);
         out.peak=max(out.peak,unsigned(coarse.size()));
      }
      if(eager)while(!coarse.empty())execute(inf);
   }
   out.best.assign(exact.rbegin(),exact.rend());
   return out;
 }
};
int main(int argc,char**argv){
 ensure(argc>=6,"n q m efc ef...");
 Index ix(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),atoi(argv[4]));
 Solver model(ix);SplitIndex packed(ix);
 vector<Transcript> baseline;
 cout<<"dim,n,m,ef,query,library,score,pops,mode,heads,refined,peak,waves\n";
 for(int i=5;i<argc;i++){
   size_t ef=atoi(argv[i]);int n=0;
   for(auto &q:ix.queries){
      auto t=model.exact(q,ef);
      int ok=check(q,ix,t,ef);
      for(int e:{1,0}){
         auto p=packed.search(q,ef,e,e?1:8);
         ensure(p.best==t.final&&p.pops.size()==t.steps.size(),"top or coverage mismatch");
         for(size_t j=0;j<p.pops.size();j++)ensure(p.pops[j]==t.steps[j].current,"order mismatch");
         cout<<dim<<","<<ix.cap<<","<<ix.degree<<","<<ef<<","<<n<<","<<(ok==2)<<","<<(ok>=1)<<","<<p.pops.size()<<","<<e<<","<<p.heads<<","<<p.refined<<","<<p.peak<<","<<p.waves<<"\n";
      }
      n++;
   }
   cout.flush();
 }
}
