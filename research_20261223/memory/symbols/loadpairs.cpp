#include "../cbp.h"
#include <unordered_map>
#include <iostream>
using namespace std;
struct Source{u64 pc=0,value=0,ea=0;int width=0,n=0;};
struct Counts{int direct=0,reverse=0,ambig=0,mixed=0;};
static bool integer(int reg){return reg<32||reg==65;}
int main(int argc,char**argv){
 int end=2400000;
 cout<<"trace,writer,direct,reverse,ambig,mixed,dirpc,revpc,splitpc"<<endl;
 for(int ii=1;ii<argc;ii++){
   string file=argv[ii];auto sep=file.find('=');Reader rd(file.substr(sep+1));Inst a;
   u64 reg[66]{};bool valid[66]{};valid[65]=true;
   unordered_map<u64,Source> memory;
   unordered_map<u64,Counts> pcs[2];Counts totals[2];
   for(int n=1;n<=end;n++){
     require(rd.next(a),"short");
     if(a.store()){
        int d=a.ndata(),k=a.addr_inputs();
        bool ok=(!a.upd||a.base!=255)&&(d==1||d==2)&&a.size%d==0&&(a.size/d==8||a.size/d==4)&&a.ea%4==0;
        for(int j=k;j<a.nin;j++)ok&=integer(a.src[j])&&valid[a.src[j]];
        for(u64 q=a.ea>>2;q<=(a.ea+a.size-1)>>2;q++){
          Source s;
          if(ok){
             int width=a.size/d,half=((q<<2)-a.ea)/width;
             s={a.pc,reg[a.src[k+d-1-half]],a.ea+width*half,d==1?-width:width,n};
          }
          memory[q]=s;
        }
     }
     if(a.load()&&a.nvalue()==2&&(a.size==8||a.size==16)&&a.ea%4==0){
       int k[2]{},got=0;
       for(int j=0;j<a.nout;j++)if(!a.upd||a.dst[j]!=a.base)k[got++]=j;
       require(got==2,"width");
       int width=a.size/2;
       for(int half=0;half<2;half++){
         if(a.dst[k[0]]>=31||a.dst[k[1]]>=31)continue;
         u64 ea=a.ea+half*width;
         auto it=memory.find(ea>>2);if(it==memory.end()||!it->second.n)continue;
         auto s=it->second;
         if(s.ea!=ea||abs(s.width)!=width)continue;
         if(width==8&&memory[(ea+4)>>2].n!=s.n)continue;
         bool dir=!((s.value^a.value[k[half]])&mask(width));
         bool rev=!((s.value^a.value[k[1-half]])&mask(width));
         int arm=s.width>0;
         for(auto p:{&totals[arm],&pcs[arm][a.pc]}){
            p->direct+=dir&&!rev;p->reverse+=rev&&!dir;p->ambig+=dir&&rev;p->mixed+=!dir&&!rev;
         }
       }
     }
     for(int j=0;j<a.nout;j++)if(a.dst[j]!=65){int r=a.dst[j];reg[r]=a.value[j];valid[r]=true;}
   }
   for(int arm=0;arm<2;arm++){
       int d=0,r=0,m=0;
       for(auto& [pc,c]:pcs[arm]){d+=c.direct&&!c.reverse;r+=c.reverse&&!c.direct;m+=c.direct&&c.reverse;}
       cout<<file.substr(0,sep)<<","<<arm;auto t=totals[arm];
       for(int v:{t.direct,t.reverse,t.ambig,t.mixed,d,r,m})cout<<","<<v;
       cout<<endl;
   }
 }
}
