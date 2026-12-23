#include "../cbp.h"
#include <iostream>
using namespace std;
constexpr u64 top=0xfffff0d80000;
int main(int argc,char**argv){
 for(int i=1;i<argc;i++){
  Reader r(argv[i]);Inst a;bool active=false,in[66]{},pending[66]{};
  int cases=0,spill[66]{},busy[66]{},err=0,events=0;
  u64 occupancy=0,key=0;
  for(int n=1;n<=2400000;n++){
    require(r.next(a),"short");
    if(a.pc==top+0xf16c){
       require(!active,"reuse");
       for(int k=0;k<66;k++){in[k]=false;if(pending[k])spill[k]++;pending[k]=false;}
       active=true;cases++;occupancy=0;
    }
    if(a.pc==top+0xf170)key=a.value[0];
    if(a.pc==top+0xf184&&active){
       events++;
       require(key<32,"key");
       err+=a.taken!=!(occupancy&(1ULL<<key));
       occupancy+=1ULL<<key;
    }
    for(int j=0;j<a.nin;j++){
       int k=a.src[j];if(active)in[k]=true;
       if(pending[k]){spill[k]++;pending[k]=false;}
    }
    for(int j=0;j<a.nout;j++){
       int k=a.dst[j];if(active)in[k]=true;
       pending[k]=false;
    }
    if(active&&a.pc==top+0xf240&&a.taken){
       for(int k=0;k<66;k++){pending[k]=!in[k];busy[k]+=in[k];}
       active=false;
    }
  }
  cout<<argv[i]<<" "<<cases<<" "<<events<<" "<<err<<" free";
  for(int k=0;k<31;k++)if(!spill[k]&&!busy[k])cout<<" "<<k;
  cout<<"\n";
 }
}
