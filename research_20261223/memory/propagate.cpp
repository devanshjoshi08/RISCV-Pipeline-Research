#include "propagate.hh"
using namespace roles;using namespace std;
int main(int argc,char**argv){
   assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);
   Proof p(argv[1],n);filter(p);
   unordered_map<U,int> weights;
   Facts s=stack_refs(argv[1],n,weights,warm);
   p.solve(4,true);
   auto pristine=p.result;
   for(int mode:{0,1,2,3,4,7}){
      p.result=pristine;Propagate z(p);
      if(mode)while(z.rounds<5&&z.step(mode,s)){}
      struct Counts{int whole=0,dupe=0,total=0,bad=0,exclude=0,exact=0,data=0,moved=0,forced=0;};
      Counts stats[4]{};
      for(auto [pc,wt]:weights){
          auto& f=p.state.table[pc];auto& c=stats[f.simple?f.count:0];c.whole+=wt;
          if(!f.simple)continue;
          if(duplicate(f.key)){c.dupe+=wt;continue;}
          if(!f.stable)continue;c.total+=wt;
          auto r=p.get(pc);if(!r.valid){c.bad+=wt;continue;}
          if(r.allowed!=(1<<f.count)-1)c.exclude+=wt;
          if(r.unique)c.exact+=wt;
          if(has_single_bit(unsigned(r.datas))&&r.datas<8)c.data+=wt;
          int pos=1<<(f.count-1);
          if(!(r.datas&(pos|8)))c.moved+=wt;
          if(r.required&pos)c.forced+=wt;
      }
      for(int j=1;j<=3;j++){
          auto&c=stats[j];
          cout<<argv[2]<<","<<mode<<","<<j<<","<<z.rounds<<","<<z.empty<<","<<z.noise<<","<<z.signals<<","<<z.derived
            <<","<<z.tokens<<","<<z.conflicts<<","<<s.known.size()<<","<<s.warnings<<","<<c.whole<<","<<c.dupe<<","<<c.total<<","<<c.bad
            <<","<<c.exclude<<","<<c.exact<<","<<c.data<<","<<c.moved<<","<<c.forced<<endl;
      }
   }
}
