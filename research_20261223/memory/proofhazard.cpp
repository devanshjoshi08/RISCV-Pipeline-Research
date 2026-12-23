// Model-conditional bounds for potential store-address hazards, not misprediction rates.
// For each static store PC, all dynamic instances must use one shared address mask.
#include "hazard.hh"
#include "roleproof.hh"
using namespace std;
struct FormCost {
  int possible=0;array<int,8> hits{};
};
struct Meter {
  int raw=0,fixed=0,forced=0,complex=0,uncertain=0,clear=0,minimum=0,maximum=0,solved=0;
  unordered_map<U,FormCost> hash;
  void sum(){
      minimum=fixed+forced;maximum=minimum+complex;
      for(auto& [pc,x]:hash){
         int a=INT_MAX,b=0;
         for(int m=0;m<8;m++)if(x.possible&(1<<m)){a=min(a,x.hits[m]);b=max(b,x.hits[m]);}
         assert(a<=b);minimum+=a;maximum+=b;
         solved+=a;
      }
      assert(minimum<=maximum&&maximum<=raw);
  }
};
struct Cases {
   int i,at;vector<int> who;
};
struct Envelopes {
 Graph&g;Replay&raw;Hazard&h;roles::Proof&proof;int n,warm;
 vector<Cases> active;
 Envelopes(Graph&g,Replay&raw,Hazard&h,roles::Proof&p):g(g),raw(raw),h(h),proof(p),n(g.n),warm(raw.warm){
    for(int i=warm+1;i<=n;i++){
       auto&x=raw.m[i];if(!x.read)continue;
       auto&r=g.recs[i];int issue=g.times[i].ren+2;
       for(int k=0;k<r.parents;k++)issue=max(issue,g.times[r.producer[k]].done);
       Cases row{i,issue,{}};
       for(int k=x.begin;k<x.limit;k++){
          int j=raw.producers[k];
          if(h.slots[j].address[All]>issue)row.who.push_back(j);
       }
       if(!row.who.empty())active.push_back(row);
    }
 }
 void run(string id,int depth,int strict,int misc,int tolerance){
    unordered_map<U,roles::Result> masks;
    Meter t;
    for(auto& row:active){
       int cutoff=row.at+tolerance;
       bool exists=false,fixed=false,certain=false,multi=false;
       U owner=0;int options=0,late=0;
       for(int j:row.who){
          auto&z=h.slots[j];if(z.address[All]<=cutoff)continue;
          exists=true;
          U pc=g.recs[j].pc;
          auto [it,fresh]=masks.try_emplace(pc);
          if(fresh)it->second=proof.get(pc,strict>0,strict==2);
          auto& r=it->second;
          if(!r.valid){
              bool cleaned=misc&&((z.stackAny&&z.address[Best]<=cutoff)||(z.vector&&z.address[Vector]<=cutoff));
              if(!cleaned)fixed=true;
              continue;
          }
          int inc=0;
          for(int m=0;m<8;m++)if(r.possible&(1<<m)){
             int start=z.address[Best];
             for(int k=0;k<3;k++)if(m&(1<<k))start=max(start,z.ready[k]);
             if(start>cutoff)inc|=1<<m;
          }
          if(inc){
             if(inc==r.possible)certain=true;
             if(!owner){owner=pc;options=r.possible;}
             if(owner==pc)late|=inc;
             else multi=true;
          }
       }
       if(!exists)continue;
       t.raw++;
       if(fixed){t.fixed++;continue;}
       if(certain||(owner&&late==options)){t.forced++;continue;}
       if(multi){t.complex++;continue;}
       if(!owner){t.clear++;continue;}
       t.uncertain++;
       auto& entry=t.hash[owner];entry.possible=options;
       for(int m=0;m<8;m++)entry.hits[m]+=bool(late&(1<<m));
    }
    t.sum();
    assert(t.raw==t.fixed+t.forced+t.uncertain+t.clear+t.complex);
    cout<<id<<","<<depth<<","<<strict<<","<<misc<<","<<tolerance<<","<<t.raw<<","<<t.fixed<<","<<t.forced<<","<<t.complex<<","<<t.uncertain
        <<","<<t.clear<<","<<t.minimum<<","<<t.maximum<<","<<t.solved<<endl;
 }
};
int main(int argc,char**argv){
  assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);assert(warm>384&&n>warm&&getenv("SP_ENGINE")&&atoi(getenv("SP_ENGINE"))==1);
  Graph g(n,384,6,10,2);g.read(argv[1],true,false);
  Replay raw(g,warm);raw.ingest(argv[1]);Hazard h(g,raw,argv[1]);
  roles::Proof p(argv[1],n);Envelopes e(g,raw,h,p);
  for(int depth:{0,4}){
      p.solve(max(1,depth),depth>0);
      for(int strict=0;strict<3;strict++)for(int misc:{0,1})for(int cutoff:{0,3,8})e.run(argv[2],depth,strict,misc,cutoff);
  }
}
