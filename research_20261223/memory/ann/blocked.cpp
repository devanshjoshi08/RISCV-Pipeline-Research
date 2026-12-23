// Physical no-reread layout, 6x128 + 16 coordinates.
#ifndef FASHION
#define FASHION
#endif
#define BOUNDED
#include "lazy.cpp"
#include <map>
#include <set>
constexpr int groups=6,steps=13;
struct alignas(64) Block{array<unsigned char,64> v{};};
struct Record{Block high[groups],meta,tail[groups];};
static_assert(sizeof(Record)==13*64);
struct PackedDB{
 vector<Record> records;
 array<int,dim> order;
 explicit PackedDB(Index& ix,bool sortAxis):records(ix.cap){
   array<double,dim> var{};
   iota(order.begin(),order.end(),0);
   if(sortAxis){
      for(int j=0;j<dim;j++){
         double s=0,p=0;for(auto&x:ix.data){p+=x[j]*x[j];s+=x[j];}
         var[j]=p-s*s/ix.cap;
      }
      stable_sort(order.begin(),order.end(),[&](int a,int b){return var[a]>var[b];});
   }
   for(auto &x:ix.queries)x=permute(x);
   for(size_t id=0;id<records.size();id++){
      auto x=permute(ix.data[id]);auto& out=records[id];
      ix.data[id]=x;
      for(int k=0;k<groups;k++){
        unsigned dot=0;
        for(int j=0;j<128;j++){
           int v=x[128*k+j],shift=4*(j&1);
           out.high[k].v[j/2]|=(v>>4)<<shift;
           out.tail[k].v[j/2]|=(v&15)<<shift;
           dot+=(v>>4)*(v&15);
        }
        ensure(dot<(1u<<15),"cross");
        out.meta.v[2*k]=dot&255;
        out.meta.v[2*k+1]=dot>>8;
      }
      for(int j=0;j<16;j++)out.meta.v[12+j]=x[768+j];
   }
 }
 Row permute(const Row&x)const{Row y;for(int j=0;j<dim;j++)y[j]=x[order[j]];return y;}
};
struct State{
 unsigned gap[groups]{},lb=0;
 int depth=0;unsigned used=0;
 void next(const Row&q,const Record& z,int rank){
    ensure(depth<steps,"too many");
    if(depth<groups){
       unsigned hsum=0,b=0;
       auto &high=z.high[depth];
       for(int j=0;j<128;j++){
          int a=((high.v[j/2]>>(4*(j&1)))&15)*16;
          int diff=int(q[128*depth+j])-a;
          int nearest=max({0,-diff,diff-15});
          hsum+=diff*diff;b+=nearest*nearest;
       }
       ensure(hsum>=b&&hsum-b<(1u<<20),"partial score");
       gap[depth]=hsum-b;lb+=b;
    }else if(depth==groups){
       for(int i=0;i<groups;i++){
         unsigned dot=z.meta.v[2*i]+256*z.meta.v[2*i+1];
         gap[i]+=32*dot;
         ensure(gap[i]<(1u<<21),"full score");
       }
       for(int j=0;j<16;j++){int d=int(q[768+j])-z.meta.v[12+j];lb+=d*d;}
    }else{
       int best=-1,priority=numeric_limits<int>::min();
       for(int i=0;i<groups;i++)if(!(used>>i&1)){
          int v=-i;
          if(rank==1)v=i;
          if(rank==2)v=gap[i];
          if(rank==3||rank==4){
            int sum=0;for(int j=0;j<128;j++)sum+=q[i*128+j];
            v=int(gap[i])-(rank==3?15:7)*sum;
          }
          if(v>priority){best=i;priority=v;}
       }
       ensure(best>=0,"group order");used|=1u<<best;
       int d=gap[best];
       for(int j=0;j<128;j++){
          int r=(z.tail[best].v[j>>1]>>(4*(j&1)))&15;
          d+=r*r-2*r*q[128*best+j];
       }
       ensure(d>=0,"nonmonotone");lb+=d;
    }
    depth++;
 }
};
using Path=array<unsigned,steps>;
static vector<Path> paths(const Row&q,const PackedDB& db,const Transcript&t,int rank){
 vector<Path> v(db.records.size());
 for(auto& step:t.steps)for(auto&p:step.discovered){
    State x;Id id=p.value.second;
    for(int j=0;j<steps;j++){x.next(q,db.records[id],rank);v[id][j]=x.lb;}
    ensure(x.lb==p.value.first,"distance");
 }
 return v;
}
struct Counters{
 U lines=0,rounds=0,peak=0,forced=0;
};
[[maybe_unused]] static Counters schedule(const Transcript&t,const vector<Path>&v,size_t ef,int slots,int grain,bool lazy){
 set<Key> exact,pending;
 map<Key,int> coarse;
 auto cutoff=[&](){return exact.size()<ef?inf:*exact.rbegin();};
 auto add=[&](Key x){
   if(x>cutoff())return;
   exact.insert(x);pending.insert(x);
   if(exact.size()>ef){auto p=*exact.rbegin();exact.erase(p);pending.erase(p);}
 };
 add(t.steps.front().current);
 Counters out;
 for(auto& r:t.steps){
   ensure(!pending.empty()&&r.current==*pending.begin(),"order");
   pending.erase(r.current);
   for(auto&p:r.discovered)coarse.emplace(Key{0,p.value.second},0);
   out.peak=max<U>(out.peak,coarse.size());
   while(!coarse.empty()){
     Key stop=lazy&&!pending.empty()?*pending.begin():inf;
     if(coarse.begin()->first>stop&&coarse.size()<=2*ef)break;
     int room=slots;vector<pair<Id,int>> chosen;
     for(auto it=coarse.begin();it!=coarse.end()&&room;){
        if(it->first>stop&&coarse.size()<=2*ef)break;
        int take=min({room,grain,steps-it->second});
        ensure(take>0,"request");
        if(it->first>stop)out.forced+=take;
        chosen.emplace_back(it->first.second,it->second+take);room-=take;it=coarse.erase(it);
     }
     ensure(room<slots,"progress");
     out.rounds++;out.lines+=slots-room;
     for(auto [id,n]:chosen){
       Key after{v[id][n-1],id};
       if(n==steps)add(after);
       else if(after<cutoff())coarse.emplace(after,n);
     }
     while(!coarse.empty()&&coarse.rbegin()->first>cutoff())coarse.erase(prev(coarse.end()));
   }
 }
 ensure(pending.empty()&&exact.size()==t.final.size()&&equal(exact.rbegin(),exact.rend(),t.final.begin()),"final");
 return out;
}
#ifndef BARRIERS
int main(int argc,char**argv){
 ensure(argc>=6,"n q m efc ef...");
 Index ix(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),atoi(argv[4]));
 PackedDB db(ix,param("SORT",1));Solver model(ix);
 cout<<"n,query,ef,rank,slots,grain,lazy,lines,rounds,peak,forced\n";
 for(int a=5;a<argc;a++){
   int ef=atoi(argv[a]);int id=0;
   for(auto&q:ix.queries){
      auto t=model.exact(q,ef);
      for(int rank=0;rank<param("RANKS",1);rank++){
         auto v=paths(q,db,t,rank);
         for(int slots:{8,16,32,64})for(int grain:{1,2,4,6,13})for(int mode=0;mode<=int(grain!=13);mode++){
            auto result=schedule(t,v,ef,slots,grain,mode);
            cout<<ix.cap<<","<<id<<","<<ef<<","<<rank<<","<<slots<<","<<grain<<","<<mode<<","<<result.lines<<","<<result.rounds<<","<<result.peak<<","<<result.forced<<"\n";
         }
      }
      id++;
   }
   cout.flush();
 }
}
#endif
