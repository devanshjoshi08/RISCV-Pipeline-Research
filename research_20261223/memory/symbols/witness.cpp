#include "../cbp.h"
#include <iostream>
using namespace std;
struct Probe{int earlier,source,store,load,use;u64 addr;};
void replay(string path,Probe p){
 Reader r(path);Inst a;u64 reg[66]{};int stamp[66]{};
 int prior=0,preg=0,gotreg=0;
 u64 old=0,expected=0,other=0;bool silent=false;
 for(int n=1;n<=p.use;n++){
   require(r.next(a),"short");
   bool mem=a.load()||a.store();
   if(a.store()&&a.ea<p.addr+8&&a.ea+a.size>p.addr){
      if(n==p.store){
         require(a.ndata()==2&&a.size==16,"pair shape");
         int k=a.addr_inputs();int index=p.addr==a.ea?1:0;
         require(p.addr==a.ea+(1-index)*8,"pair offset");
         preg=a.src[k+index];expected=reg[preg];other=reg[a.src[k+1-index]];
         require(expected!=other&&stamp[preg]==p.source,"source");
         require(prior&&(!p.earlier||prior==p.earlier)&&expected!=old,"not a change");
         cout<<dec<<"prior "<<prior<<hex<<" old 0x"<<old<<dec<<" store "<<n<<" reg "<<preg<<hex<<" value 0x"<<expected<<" mate 0x"<<other<<dec<<" source "<<p.source<<" hidden "<<silent<<endl;
      }else if(n>p.store&&n<=p.load)throw runtime_error("overwrite");
      else prior=0;
   }
   if(a.scalar()&&a.size==8&&a.ea==p.addr){
     if(n<p.store){prior=n;old=a.value[a.first()];silent=false;}
     if(n==p.load){
       require(expected==a.value[a.first()],"read");
       gotreg=a.dst[a.first()];
       cout<<dec<<"load "<<n<<hex<<" PC 0x"<<a.pc<<" addr 0x"<<a.ea<<" value 0x"<<a.value[a.first()]<<dec<<" reg "<<gotreg<<" hidden "<<silent<<endl;
     }
   }
   if(n==p.use){
      bool consume=false;
      for(int j=0;j<a.nin;j++)consume|=a.src[j]==gotreg&&stamp[gotreg]==p.load;
      require(consume,"direct RAW");
      cout<<"consumer "<<n<<hex<<" PC 0x"<<a.pc<<dec<<" hidden "<<silent<<endl;
   }
   if(!mem&&!a.branch()&&!a.nout)silent=true;
   for(int j=0;j<a.nout;j++)if(a.dst[j]!=65){int name=a.dst[j];reg[name]=a.value[j];stamp[name]=n;}
 }
}
int main(int argc,char**argv){
 require(argc==3,"paths");
 replay(argv[1],{0,450636,450641,450657,450660,0xfffd1a0e97c8});
 replay(argv[2],{518767,518769,518772,518869,518874,0xfffffffff0b8});
}
