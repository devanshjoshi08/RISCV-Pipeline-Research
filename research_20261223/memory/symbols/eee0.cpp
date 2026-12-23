#include "../cbp.h"
#include <unordered_map>
#include <iostream>
using namespace std;
struct Last{u64 n=0,pc=0,value=0,other=0;int h=0;};
int main(int argc,char**argv){
 if(argc<2)return 1;
 string f=argv[1];Reader r(f.substr(f.find('=')+1));Inst a;
 unordered_map<u64,Last> prev;
 u64 direct[2]{},reverse[2]{},amb[2]{},neither[2]{},total=0;
 constexpr u64 p=0xfffff0d8eee0;
 auto add=[&](int h,u64 d,u64 r,u64 v){
    bool one=!((d^v)&0xffffffffULL),two=!((r^v)&0xffffffffULL);
    direct[h]+=one&&!two;reverse[h]+=two&&!one;amb[h]+=one&&two;neither[h]+=!one&&!two;
 };
 for(int n=1;n<=2400000;n++){
    require(r.next(a),"short");
    if(a.store())for(u64 q=a.ea>>2;q<=(a.ea+a.size-1)>>2;q++)prev.erase(q);
    if(a.load()&&a.pc==p){
       if(!total)cout<<"first "<<n<<" "<<hex<<a.pc<<" "<<a.ea<<dec<<" width="<<int(a.size)<<" dst="<<int(a.dst[0])<<"/"<<int(a.dst[1])<<" value="<<a.value[0]<<"/"<<a.value[1]<<"\n";
       total++;
       require(a.size==8&&a.nvalue()==2,"shape");
       for(int h=0;h<2;h++){
          auto& z=prev[(a.ea>>2)+h];
          if(z.n&&z.pc!=p)add(h,a.value[h],a.value[1-h],z.value);
          z={u64(n),a.pc,a.value[h],a.value[1-h],h};
       }
    }else if(a.scalar()&&a.size==4&&a.ea%4==0){
       auto& z=prev[a.ea>>2];
       if(z.n&&z.pc==p)add(z.h,z.value,z.other,a.value[a.first()]);
       z={u64(n),a.pc,a.value[a.first()],0,0};
    }
 }
 cout<<"total "<<total<<endl;
 for(int h=0;h<2;h++)cout<<h<<":"<<direct[h]<<","<<reverse[h]<<","<<amb[h]<<","<<neither[h]<<endl;
}
