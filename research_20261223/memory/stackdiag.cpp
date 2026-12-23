#include "propagate.hh"
#include <map>
using namespace roles;using namespace std;
struct Evidence{int version=0,id=0;U pc=0,form=0;int kind=0,off=0;};
struct Datum {int id=0;U pc=0,form=0;int kind=0;};
int main(int argc,char**argv){
  int n=atoi(argv[3]);unordered_map<U,int>w;
  auto s=stack_refs(argv[1],n,w,0);
  unordered_map<U,vector<Evidence>> groups;
  unordered_map<int,Datum> record;
  int sp=7;
  v2::Stream f(argv[1]);
  for(int i=1;i<=n;i++){
    auto&r=f.next();auto*b=r.bytes;
    int to=b[10]==6?256+2*i:b[11]==6?257+2*i:0;
    bool has=find(b+12,b+16,6)!=b+16;
    if(has){
      bool call=b[8]&&(b[120]==3||b[120]==4);
      bool push=to&&!b[11]&&!r.address(0)&&!b[8];
      bool ret=b[8]&&b[120]==5;
      bool pop=to&&b[11]&&!r.address(4)&&!b[8]&&(getenv("LEGACY_POP")||(!b[13]&&!b[14]&&!b[15]&&b[12]==6));
      if(r.address(4)&&r.size(4)==8&&(call||push)){
        record[sp]={i,r.pc(),r.read(8),call?0:1};
        if(to)record[to]={i,r.pc(),r.read(8),call?2:3};
      }
      if(r.address(0)&&r.size(0)==8&&(ret||pop)){
        record[sp]={i,r.pc(),r.read(8),ret?4:5};
        if(pop)record[to]={i,r.pc(),r.read(8),6};
      }
      if(!b[8]&&!b[13]&&s.get(sp)>=0&&bool(r.address(0))!=bool(r.address(4))){
         U address=r.address(0)?r.address(0):r.address(4);
         groups[r.pc()].push_back({sp,i,r.pc(),r.read(8),int(bool(r.address(4))),int(int16_t(H(address-s.get(sp))))});
      }
    }
    if(to)sp=to;
  }
  for(auto&[pc,list]:groups){
     map<int,int> freq;
     for(auto&e:list)freq[e.off]++;
     if(freq.size()==1)continue;
     int c=0;
     for(auto&e:list){
       if(c++>8)break;
       auto y=record[e.version];
       cout<<argv[2]<<","<<hex<<e.pc<<","<<e.form<<dec<<","<<e.id<<","<<list.size()<<","<<e.off<<","<<freq[e.off]<<","<<e.kind
           <<","<<hex<<y.pc<<","<<y.form<<dec<<","<<y.id<<","<<y.kind<<endl;
     }
  }
}
