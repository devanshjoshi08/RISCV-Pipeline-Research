#include "../cbp.h"
#include <iostream>
using namespace std;
constexpr u64 prefix=0xfffff0d80000;
int main(int argc,char**argv){
 require(argc==2,"arg"); Reader r(argv[1]);Inst a;
 u64 val[66]{};bool known[66]{};known[65]=true;
 cout<<"n,pc,ea,value,kind,width,idx\n";
 for(int n=1;n<=2400000;n++){
   require(r.next(a),"eof");
   if((a.pc&~u64(65535))==prefix){
      unsigned p=a.pc&65535;
      auto add=[&](char kind,u64 ea,u64 value,int sz,int idx){cout<<n<<","<<hex<<p<<dec<<","<<ea<<","<<value<<","<<kind<<","<<sz<<","<<idx<<'\n';};
      if(a.store()&&a.ndata()&&a.size%a.ndata()==0&&(!a.upd||a.base!=255)){
         int w=a.size/a.ndata();
         if(w==8)for(int j=0;j<a.ndata();j++){
            int reg=a.src[a.nin-1-j];
            if(known[reg]&&(reg<32||reg==65))add('S',a.ea+w*j,val[reg],w,j);
         }
      }
      if(a.scalar()&&(p==0xf170||p==0xf174||p==0xf180||p==0xf17c||p==0xf168||p==0xf16c||p==0xf284))
          add('L',a.ea,a.value[a.first()],a.size,p==0xf284?int(val[9]):-1);
   }
   for(int j=0;j<a.nout;j++){int d=a.dst[j];if(d!=65){known[d]=true;val[d]=a.value[j];}}
 }
}
