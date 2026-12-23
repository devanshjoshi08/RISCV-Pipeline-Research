#include "roleproof.hh"
using namespace roles;using namespace std;
struct Counters{
   int total=0,bad=0,some=0,exact=0,last=0,ordered=0,derived=0,forced=0,other=0,cert=0,named=0;
};
int main(int argc,char**argv){
   assert(argc==5);
   int n=atoi(argv[3]),warm=atoi(argv[4]);
   Proof p(argv[1],n);
   unordered_map<U,int> m;
   v2::Stream f(argv[1]);
   for(int i=1;i<=n;i++){auto&r=f.next();if(i>warm&&r.address(4))m[r.pc()]++;}
   for(int d:{0,1,4}){
      p.solve(max(d,1),d>0);
      for(int s=0;s<3;s++){
         Counters stats[4]{};
         for(auto [pc,k]:m){
           auto& z=p.state.table[pc];if(!z.simple||!z.stable)continue;
           auto& t=stats[z.count];t.total+=k;
           auto r=p.get(pc,s>0,s==2);
           if(!r.valid){t.bad+=k;continue;}
           bool singleton=has_single_bit(unsigned(r.datas));
           int last=1<<(z.count-1),all=(1<<z.count)-1;
           if(r.allowed!=all)t.some+=k;
           if(r.unique)t.exact+=k;
           if(!(r.allowed&last))t.last+=k;
           if(r.datas&last)t.ordered+=k;
           if(singleton&&r.datas==last)t.derived+=k;
           if(r.required&last)t.forced+=k;
           if(r.datas&&!(r.datas&(last|8)))t.other+=k;
           if(z.excluded)t.cert+=k;
           if(!(r.allowed&last)&&!z.excluded)t.named+=k;
         }
         for(int k=1;k<=3;k++){
           auto& t=stats[k];
           cout<<argv[2]<<","<<d<<","<<s<<","<<k<<","<<p.solo<<","<<p.training<<","<<p.constrained<<","<<p.noise
             <<","<<t.total<<","<<t.bad<<","<<t.some<<","<<t.exact<<","<<t.last<<","<<t.ordered<<","<<t.derived<<","<<t.forced<<","<<t.other<<","<<t.cert<<","<<t.named<<endl;
         }
      }
   }
}
