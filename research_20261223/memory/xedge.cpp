#include "byteorder.hh"
using namespace std;using namespace roles;
struct Label {
   int count,width,inputs,from,duplicate,swap;
   array<int,3> scale;
   U mask;
   bool match(const Equation&q)const{
      return from==q.from&&scale[0]==q.factor[0]&&scale[1]==q.factor[1]&&scale[2]==q.factor[2];
   }
   int address()const{return int(scale[0]!=0)+2*int(scale[1]!=0)+4*int(scale[2]!=0);}
};
int main(int argc,char**argv){
   assert(argc==5);int n,m;
   ifstream f(argv[2]);f>>n>>m;assert(n&&m);
   unordered_map<U,Label> labels;
   for(int i=0;i<m;i++){
      U pc;f>>pc;auto&t=labels[pc];
      f>>t.count>>t.width>>t.inputs>>t.from>>t.scale[0]>>t.scale[1]>>t.scale[2]>>t.duplicate>>t.mask>>t.swap;
      assert(!f.fail()&&t.mask==(t.width==8?~U(0):(U(1)<<(8*t.width))-1));
   }
   Proof p(argv[1],n);ByteOrders test(p,argv[1],n);test.solve(4);
   for(int order=0;order<=2;order++){
      test.select(order);
      int samples=0,empty=0,badaddr=0,badsource=0,missing=0,exact=0,overlap=0,duplicates=0;
      for(auto& [pc,t]:labels){
         int k=t.count;samples+=k;duplicates+=k*t.duplicate;
         overlap+=k*bool(t.address()&(1<<t.from));
         auto r=p.get(pc);auto j=p.index.at(pc);
         if(!r.valid)empty+=k;
         if(!(r.possible&(1<<t.address())))badaddr+=k;
         if(!(r.datas&(1<<t.from)))badsource+=k;
         auto& candidates=p.result[j].free;
         if(!any_of(candidates.begin(),candidates.end(),[&](const auto&q){return t.match(q);}))missing+=k;
         if(r.unique)exact+=k;
         if(order){
             auto& correct=t.swap?test.reverse[j].free:test.normal[j].free;
             assert(any_of(correct.begin(),correct.end(),[&](const auto&q){
                return t.match(q)&&(!t.swap||order==1||ByteOrders::minimum(q,p.state.table[pc])<=test.lengths[pc].bound());
             }));
         }
      }
      cout<<argv[3]<<","<<argv[4]<<","<<order<<","<<samples<<","<<overlap<<","<<duplicates<<","<<empty<<","<<badaddr<<","<<badsource<<","<<missing<<","<<exact<<endl;
   }
}
