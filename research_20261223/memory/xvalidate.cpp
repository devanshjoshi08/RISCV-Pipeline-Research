#include "propagate.hh"
#include <fstream>
#include <string>
using namespace std;using namespace roles;
struct Label {
    int seen=0,count=0,width=0,n=0,data=0,factor[3]{},duplicate=0;
    U bytes=0; // value bit mask, exact low width
    int mask()const{return int(factor[0]!=0)+2*int(factor[1]!=0)+4*int(factor[2]!=0);}
    bool matches(const Equation&q)const{
        return data==q.from&&factor[0]==q.factor[0]&&factor[1]==q.factor[1]&&factor[2]==q.factor[2];
    }
};
int main(int argc,char**argv){
  assert(argc==5);
  int n,m;
  ifstream f(argv[2]);f>>n>>m;assert(n>0);
  unordered_map<U,Label> labels;
  for(int i=0;i<m;i++){
      U pc;f>>pc;
      auto&t=labels[pc];
      f>>t.count>>t.width>>t.n>>t.data>>t.factor[0]>>t.factor[1]>>t.factor[2]>>t.duplicate>>t.bytes;
      assert(!f.fail()&&t.width>0&&t.width<=8);
      assert(t.bytes==(t.width==8?~U(0):(U(1)<<(8*t.width))-1));
  }
  Proof p(argv[1],n);
  int eligible=0,total=0,dupe=0,wronglast=0,known=0,overlap=0,sites=0;
  for(auto&[pc,t]:labels){
     total+=t.count;
     auto& z=p.state.table.at(pc);
     assert(z.seen==t.count&&z.stable);
     if(t.width==1){assert(!z.simple);continue;}
     assert(z.simple&&z.count==t.n&&z.width==t.width);
     assert(duplicate(z.key)==bool(t.duplicate));
     if(t.duplicate)dupe+=t.count;
     if(t.data<3){
        known+=t.count;wronglast+=(t.data!=t.n-1)*t.count;
        overlap+=bool(t.mask()&(1<<t.data))*t.count;
     }
     eligible+=t.count;sites++;
  }
  for(auto&[pc,z]:p.state.table)if(z.simple)assert(labels.count(pc));
  unordered_map<U,int> weights;
  Facts s=stack_refs(argv[1],n,weights,0);
  for(int mode:{0,1,2,3,4}){
     if(mode==2)filter(p);
     p.solve(mode?4:1,mode!=0);
     Propagate z(p);
     if(mode>=3)while(z.rounds<5&&z.step(mode==3?3:7,s)){}
     for(int strict:{0,1}){
        int bad=0,mask=0,data=0,lost=0,some=0,exact=0,source=0,bias=0,den=0,errors=0;
        for(auto&[pc,t]:labels){
            if(t.width==1||(mode>=2&&t.duplicate))continue;
            den+=t.count;
            auto r=p.get(pc,strict);if(!r.valid){bad+=t.count;continue;}
            if(!(r.possible&(1<<t.mask())))mask+=t.count;
            if(!(r.datas&(1<<t.data)))data+=t.count;
            auto& u=p.result.at(p.index.at(pc)).free;
            bool contains=any_of(u.begin(),u.end(),[&](const auto&q){return t.matches(q);});
            if(!contains)lost+=t.count;
            if(r.allowed!=(1<<t.n)-1)some+=t.count;
            if(r.unique)exact+=t.count;
            if(has_single_bit(unsigned(r.datas)))source+=t.count;
            if(r.unique&&t.data<3&&t.data!=t.n-1)bias+=t.count;
            errors+=(!contains||!(r.possible&(1<<t.mask()))||!(r.datas&(1<<t.data)))*t.count;
        }
        cout<<argv[3]<<","<<argv[4]<<","<<mode<<","<<strict<<","<<n<<","<<total<<","<<eligible<<","<<sites<<","<<dupe<<","<<known<<","<<wronglast<<","<<overlap
          <<","<<den<<","<<bad<<","<<mask<<","<<data<<","<<lost<<","<<some<<","<<exact<<","<<source<<","<<bias<<","<<errors<<","<<s.warnings<<","<<z.noise<<endl;
     }
  }
}
