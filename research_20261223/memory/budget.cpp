// Static source annotation sensitivity for the two-order frozen MDP replay.
// The unary quantities are exact contributions; multi-PC interactions remain intervals.
#include "mdpcover.hh"
using namespace std;
constexpr int target[]={None*metrics,Path*metrics,Path*metrics+2,(Algorithms+1)*metrics,(Algorithms+1)*metrics+2};
int main(int argc,char**argv){
   assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);
   Graph g(n,384,6,10,2);g.read(argv[1],true,false);
   Replay raw(g,warm);raw.ingest(argv[1]);Hazard h(g,raw,argv[1]);Predict pred(g,raw,h);
   roles::Proof p(argv[1],n);roles::filter(p);roles::ByteOrders orders(p,argv[1],n);orders.solve(4);orders.select(1);
   Evaluate e(g,h,pred,p,4);
   unordered_map<U,int> counts,late;
   for(int i=warm+1;i<=n;i++)if(raw.m[i].write){counts[g.recs[i].pc]++;late[g.recs[i].pc]+=h.slots[i].address[All]>h.slots[i].address[Best];}
   // One row per PC. Array index equals insertion rank of the domain in e.vars.
   set<U> emitted;int d=0;
   for(int i=1;i<=n;i++)if(raw.m[i].write){
       U pc=g.recs[i].pc;if(!emitted.insert(pc).second)continue;
       auto& form=p.state.table[pc];auto result=p.get(pc);
       cout<<argv[2]<<","<<pc<<","<<form.key<<","<<form.width<<","<<orders.lengths[pc].bound()<<","<<form.seen<<","<<counts[pc]<<","<<late[pc]<<","<<result.possible<<",";
       if(!result.valid){cout<<"-,-\n";continue;}
       auto& var=e.vars[d];auto& score=e.unary[d];
       auto site=p.index.at(pc);
       bool first=true;
       for(int side:{0,1}){
           auto& source=side?orders.reverse[site].free:orders.normal[site].free;
           for(auto& q:source){
              unsigned key=(side<<14)|(q.from<<12)|(q.factor[0]<<8)|(q.factor[1]<<4)|q.factor[2];
              if(!first)cout<<'.';first=false;cout<<hex<<key<<dec;
           }
       }
       cout<<",";
       int domain=0;
       for(int m:var.valid){
          if(domain)cout<<'.';
          domain|=1<<m;
          cout<<m;
          for(int k:target)cout<<':'<<score[m][k];
       }
       assert(domain==result.possible);
       cout<<"\n";d++;
   }
   assert(d==int(e.vars.size()));
}
