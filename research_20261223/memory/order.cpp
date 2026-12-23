#include "byteorder.hh"
using namespace std;using namespace roles;
int main(int argc,char**argv){
   assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);
   Proof p(argv[1],n);filter(p);ByteOrders test(p,argv[1],n);test.solve(4);
   unordered_map<U,int> weights;
   v2::Stream in(argv[1]);for(int i=1;i<=n;i++){auto&r=in.next();if(i>warm&&r.address(4))weights[r.pc()]++;}
   for(int order=0;order<=2;order++){
      test.select(order);
      for(int strict:{0,1}){
        struct Counts {int total=0,bad=0,exclude=0,exact=0,from=0,last=0,reverse=0,length=0,conflict=0,changed=0;};
        Counts groups[4]{};
        for(auto [pc,k]:weights){
           auto& s=p.state.table[pc];if(!s.simple||!s.stable)continue;
           auto& c=groups[s.count];c.total+=k;
           auto id=p.index.at(pc);auto& alt=test.reverse[id].free;
           if(!alt.empty())c.reverse+=k;
           if(any_of(alt.begin(),alt.end(),[&](auto& q){return ByteOrders::minimum(q,s)<=test.lengths[pc].bound();}))c.length+=k;
           if(test.lengths[pc].conflict)c.conflict+=k;
           Result raw(test.normal[id],s.count,strict,0),z=p.get(pc,strict);
           if(!z.valid){c.bad+=k;continue;}
           assert(!(raw.possible&~z.possible));
           c.changed+=k*(z.possible!=raw.possible);
           c.exclude+=k*(z.allowed!=(1<<s.count)-1);
           c.exact+=k*z.unique;
           c.from+=k*(has_single_bit(unsigned(z.datas))&&z.datas<8);
           c.last+=k*!(z.allowed&(1<<(s.count-1)));
        }
        for(int j=1;j<=3;j++){
           auto&c=groups[j];
           cout<<argv[2]<<","<<order<<","<<strict<<","<<j<<","<<c.total<<","<<c.bad<<","<<c.exclude<<","<<c.exact<<","<<c.from<<","<<c.last
           <<","<<c.reverse<<","<<c.length<<","<<c.conflict<<","<<c.changed<<endl;
        }
      }
   }
}
