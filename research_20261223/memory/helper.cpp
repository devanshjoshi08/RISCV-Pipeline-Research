// Address availability diagnostic, no instruction/value predictions made for architected use.
// Strong controls deliberately grant correct-path access and perfect predictor selection.
#include "../frontier/cut/model.hh"
using namespace cut;
struct History {
  U addr[4]{},value[4]{};
  int n=0,v=0;
  bool new_addr(U a){
      bool hit=false;
      for(int j=1;j<=min(n,4);j++)hit|=(a>>6)==(addr[(n-j)&3]>>6);
      if(n>=2)hit|=(a>>6)==((2*addr[(n-1)&3]-addr[(n-2)&3])>>6);
      addr[n++&3]=a;
      return hit;
  }
  bool new_value(U a){
      bool hit=false;
      for(int j=1;j<=min(v,4);j++)hit|=a==value[(v-j)&3];
      if(v>=2)hit|=a==2*value[(v-1)&3]-value[(v-2)&3];
      value[v++&3]=a;
      return hit;
  }
};
struct Tags {B latency=0;bool good_addr=false,good_value=false,readable=false;};
struct Helper {
   Graph& g;int n,warm,base;
   vector<Tags> tags;
   vector<array<int,5>> end;
   int loads=0,misses=0,addr=0,val=0,canval=0,deep=0;
   Helper(Graph& g,int w):g(g),n(g.n),warm(w),base(g.times[n].ret-g.times[w].ret),tags(n+1),end(n+1){}
   void classify(string file){
      unordered_map<U,History> old;
      auto classify=[&](int i,U pc,U ea,bool scalar,U v){
          auto&r=g.recs[i];assert(pc==r.pc&&(r.lat>=4)==bool(ea));
          if(!ea)return;
          auto& s=old[pc];auto& z=tags[i];z.latency=r.lat;
          z.good_addr=s.new_addr(ea);
          z.readable=scalar;z.good_value=scalar&&s.new_value(v);
          if(i>warm){
             loads++;misses+=r.lat>4;deep+=r.lat==170;
             addr+=z.good_addr&&r.lat>4;val+=z.good_value&&r.lat>4;canval+=z.readable&&r.lat>4;
             r.lat=4;
          }
      };
      if(file.ends_with(".gz")){
         Source f(file.c_str());Rec r;
         for(int i=1;i<=n;i++){
            if(!f.read(r))throw runtime_error("short CBP");
            bool known=r.scalarload();classify(i,r.pc,r.kind==1?r.ea:0,known,known?r.v[0].lo:0);
         }
      }else{
         v2::Stream f(file.c_str());
         for(int i=1;i<=n;i++){
            auto& r=f.next();bool known=r.address(0)&&r.size(0)<=8&&(r.bytes[10]||r.bytes[11])&&!r.address(4)&&!r.bytes[8];
            classify(i,r.pc(),r.address(0),known,known?r.data(0):0);
         }
      }
      for(int i=1;i<=warm;i++)end[i].fill(g.times[i].done);
   }
   void trial(string id,string name,int gate,int bypass,int support,int alu,int address,int select,int cap=384){
     int barrier=0,early=0,held=0,tokens=0,source=0;
     for(int i=warm;i>=1;i--)if(g.recs[i].miss){barrier=i+1;break;}
     for(int i=warm+1;i<=n;i++){
        auto t=g.step(i,g.times);
        auto&r=g.recs[i];auto& pred=tags[i];auto& e=end[i];
        if(g.recs[i-1].miss)barrier=i;
        int trigger=g.times[i-cap].ren;
        if(gate)trigger=max(trigger,barrier==i?t.ren:g.times[barrier].ren);
        int real=t.ren+2;
        for(int j=0;j<=bypass;j++)e[j]=trigger;
        for(int k=0;k<r.parents;k++){
           int parent=r.producer[k];real=max(real,g.times[parent].done);
           for(int j=0;j<=bypass;j++)e[j]=max(e[j],end[parent][j]);
        }
        if(!pred.latency){
           for(int j=0;j<=bypass;j++)e[j]=min(t.done,e[j]+min(alu,int(r.lat)));
        }else{
           if(address==2||(address==1&&pred.good_addr)){
              for(int j=0;j<=bypass;j++)e[j]=trigger;
           }
           int launch=e[bypass],response=launch+pred.latency;
           assert(launch<=real);
           if(support){
              if(r.store)response=max(response,g.times[r.store].done+1);
              g.each_fill(r,[&](int p,int delay){
                 response=max(response,delay?g.times[p].done+delay:end[p][0]);
              });
           }
           if(pred.latency>4){
              early+=launch<real;held+=response>launch+pred.latency;
              tokens+=launch<e[0];source+=e[0]>trigger;
           }
           t.done=max(t.done,launch+pred.latency);t.ret=max(t.done,t.ret);
           bool allowed=select==0||(select==1&&pred.good_value)||(select==2&&pred.latency==4)||(select==3&&pred.latency>4)||(select==4&&pred.readable);
           // e[j] is a speculative operand availability with j unverified load values
           // along a dependence chain. Each real response resets the count, permitting
           // repeated speculation through unrelated values.
           for(int j=bypass;j>0;j--)e[j]=allowed?min(response,e[j-1]+1):response;
           e[0]=response;
           assert(response<=t.done);
        }
        g.times[i]=t;
     }
     int span=g.times[n].ret-g.times[warm].ret;assert(span<=base);
     cout<<id<<","<<name<<","<<gate<<","<<bypass<<","<<support<<","<<alu<<","<<address<<","<<select<<","<<base<<","<<span
         <<","<<loads<<","<<misses<<","<<deep<<","<<addr<<","<<canval<<","<<val<<","<<early<<","<<held<<","<<tokens<<","<<source<<endl;
   }
};
int main(int argc,char**argv){
   assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);assert(n>warm&&warm>384);
   Graph g(n,384,6,10,2);g.read(argv[1],!string(argv[1]).ends_with(".gz"),false);
   Helper p(g,warm);p.classify(argv[1]);
   for(int b:{0,1}){
      p.trial(argv[2],"perfect",b,0,0,0,2,0);
      p.trial(argv[2],"bare",b,0,0,0,0,0);
      p.trial(argv[2],"ideal",b,0,1,0,0,0);
      p.trial(argv[2],"normal",b,0,1,1,0,0);
      p.trial(argv[2],"k1",b,1,1,1,0,0);
      p.trial(argv[2],"k2",b,2,1,1,0,0);
      p.trial(argv[2],"k4",b,4,1,1,0,0);
      p.trial(argv[2],"hits",b,1,1,1,0,2);
      p.trial(argv[2],"misses",b,1,1,1,0,3);
      p.trial(argv[2],"addr",b,0,1,1,1,0);
      p.trial(argv[2],"plus",b,1,1,1,1,0);
      p.trial(argv[2],"learnable",b,1,1,1,1,1);
      p.trial(argv[2],"scalar",b,1,1,1,1,4);
   }
}
