#include "common.hh"
using Key=pair<unsigned,Id>;
using Max=priority_queue<Key>;
using Min=priority_queue<Key,vector<Key>,greater<Key>>;
static constexpr Key inf{~0U,~0U};
static constexpr int K=6;
struct Point{Key value;array<unsigned,K> bound;Key before;};
struct Round{Key current,after;vector<Point> discovered;};
struct Transcript{vector<Round> steps;Key stop;vector<Key> final;};
static inline void consider(Max &best,size_t ef,Key key){
 best.push(key);if(best.size()>ef)best.pop();
}
struct Solver{
 Index& ix;
 array<int,dim> minV{},maxV{};
 Solver(Index& x):ix(x){
    minV.fill(255);maxV.fill(0);
    for(auto& row:x.data)for(int j=0;j<dim;j++){
       minV[j]=min(minV[j],int(row[j]));maxV[j]=max(maxV[j],int(row[j]));
    }
 }
 Point score(Id id,const Row& q,Key before)const{
   Point p{{0,id},{},before};auto&r=ix.data[id];
   auto add=[&](int k,int target,int lo,int hi){
      int gap=target<lo?lo-target:target>hi?target-hi:0;p.bound[k]+=unsigned(gap*gap);
   };
   for(int j=0;j<dim;j++){
      int t=int(q[j]),v=int(r[j]);int d=v-t;p.value.first+=d*d;
      p.bound[0]+=(j<dim/2?d*d:0);
      for(int k=1;k<=3;k++){
         int w=1<<(5-k),lo=(v/w)*w;add(k,t,lo,lo+w-1);
      }
      int w=(maxV[j]-minV[j])/16+1;
      int lo=(v-minV[j])/w*w+minV[j];
      add(4,t,lo,min(maxV[j],lo+w-1));
      int chunk=v/10;
      add(5,t,10*min(15,chunk),chunk>=15?255:10*chunk+9);
   }
   for(auto low:p.bound)ensure(low<=p.value.first,"invalid bound");
   return p;
 }
 Transcript exact(const Row& q,size_t ef){
   vector<char> seen(ix.cap);Transcript out;
   Min pending;Max best;
   Id root=ix.seed(q,[](Id){});
   seen[root]=true;Key first{unsigned(ix.dist(root,q)),root};
   best.push(first);pending.push(first);
   auto cutoff=[&](){return best.size()<ef?inf:best.top();};
   while(!pending.empty()){
      auto node=pending.top();if(node>cutoff())break;
      pending.pop();Round it{node,inf,{}};
      auto* p=ix.g.get_linklist0(node.second);int n=ix.g.getListCount(p);
      for(int j=1;j<=n;j++){
        Id id=p[j];if(seen.at(id))continue;
        seen[id]=true;auto point=score(id,q,cutoff());
        it.discovered.push_back(point);
        if(point.value<cutoff()){consider(best,ef,point.value);pending.push(point.value);}
      }
      it.after=cutoff();out.steps.push_back(std::move(it));
   }
   out.stop=cutoff();
   while(!best.empty()){out.final.push_back(best.top());best.pop();}
   return out;
 }
};
struct Count{
 int rows=0,admit=0,eager=0,cluster=0,lazy=0,order=0,late=0;
};
[[maybe_unused]] static Count suffix(const Transcript& t,int k){
   Key future=t.stop;Count d;
   for(auto it=t.steps.rbegin();it!=t.steps.rend();++it){
     auto &x=*it;
     ensure(future<=x.after,"future rank invariant");
     for(auto &p:x.discovered){
        Key lower{p.bound[k],p.value.second};
        d.rows++;d.admit+=p.value<=p.before;
        d.eager+=lower<=p.before;d.cluster+=lower<=x.after;d.lazy+=lower<=future;
        d.order+=p.value<=future;
        d.late+=p.value<=t.stop;
     }
     future=max(future,x.current);
   }
   return d;
}
struct Wave{int refined=0,rounds=0,peak=0,queue=0;};
[[maybe_unused]] static Wave replay(const Transcript&t,size_t ef,int k,int width){
  Min exact;Max best;
  using Node=pair<Key,Key>;
  priority_queue<Node,vector<Node>,greater<Node>> lower;
  exact.push(t.steps[0].current);
  Wave w;size_t done=0;
  while(!lower.empty()||!exact.empty()){
    Key x=exact.empty()?inf:exact.top();
    Key l=lower.empty()?inf:lower.top().first;
    Key bound=best.size()<ef?inf:best.top();
    if(min(x,l)>bound)break;
    if(x<l){
      exact.pop();ensure(done<t.steps.size()&&t.steps[done].current==x,"expanded order mismatch");
      consider(best,ef,x);
      for(auto& candidate:t.steps[done].discovered){
         Key low{candidate.bound[k],candidate.value.second};
         if(best.size()<ef||low<=best.top())lower.emplace(low,candidate.value);
      }
      done++;
      w.peak=max(w.peak,int(lower.size()));w.queue=max(w.queue,int(lower.size()+exact.size()));
    }else{
      w.rounds++;
      for(int j=0;j<width&&!lower.empty()&&lower.top().first<=min(bound,x);j++){
         auto key=lower.top().second;lower.pop();w.refined++;
         if(key<=bound)exact.push(key);
      }
    }
  }
  ensure(done==t.steps.size()&&best.size()==t.final.size(),"coverage mismatch");
  for(auto expected:t.final){ensure(best.top()==expected,"best result mismatch");best.pop();}
  return w;
}
[[maybe_unused]] static int check(const Row& q,Index& ix,const Transcript&t,size_t ef){
 ix.g.setEf(ef);auto results=ix.g.searchKnn(q.data(),keep);
 vector<Key> lib;
 while(!results.empty()){
   auto [v,id]=results.top();results.pop();lib.emplace_back(unsigned(v),Id(id));
 }
 sort(lib.begin(),lib.end());
 ensure(int(lib.size())==keep,"reference count");
 if(equal(lib.begin(),lib.end(),t.final.rbegin()))return 2;
 return equal(lib.begin(),lib.end(),t.final.rbegin(),[](Key a,Key b){return a.first==b.first;})?1:0;
}
#ifndef BOUNDED
int main(int argc,char**argv){
 ensure(argc>=6,"n q m efc ef...");
 Index ix(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),atoi(argv[4]));
 Solver model(ix);
 cout<<"n,m,build,query,ef,scheme,pops,rows,admit,eager,group,lazy,ceiling,final,library,scores,w1,b1,q1,w8,b8,q8,w32,b32,q32\n";
 for(int i=5;i<argc;i++){
  int ef=atoi(argv[i]);ensure(ef>=keep&&ef<ix.cap,"ef");int query=0;
  for(auto& q:ix.queries){
    auto t=model.exact(q,ef);
    int ok=check(q,ix,t,ef);
    for(int k=0;k<K;k++){
       auto d=suffix(t,k);
       cout<<ix.cap<<","<<ix.degree<<","<<ix.build<<","<<query<<","<<ef<<","<<k<<","<<t.steps.size()<<","<<d.rows<<","<<d.admit<<","<<d.eager<<","<<d.cluster<<","<<d.lazy<<","<<d.order<<","<<d.late<<","<<(ok==2)<<","<<(ok>=1);
       for(int b:{1,8,32}){
         auto w=replay(t,ef,k,b);
         if(b==1)ensure(w.refined==d.lazy,"suffix count mismatch");
         cout<<","<<w.refined<<","<<w.rounds<<","<<w.queue;
       }
       cout<<"\n";
    }
    query++;
  }
  cout.flush();
 }
}
#endif
