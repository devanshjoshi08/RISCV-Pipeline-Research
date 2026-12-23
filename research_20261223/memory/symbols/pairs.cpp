#include "../cbp.h"
#include <unordered_map>
#include <iostream>
using namespace std;
struct Source{u64 pc=0,v0=0,v1=0,ea=0;int width=0,n=0;};
struct Counts{int ok=0,bad=0,direct=0,reverse=0,ambig=0,mixed=0;};
static bool integer(int reg){return reg<32||reg==65;}
int main(int argc,char**argv){
 int end=2400000;
 cout<<"trace,scalar,bad,direct,reverse,ambig,mixed,dirpc,revpc,splitpc"<<endl;
 for(int ii=1;ii<argc;ii++){
   string file=argv[ii];auto sep=file.find('=');Reader rd(file.substr(sep+1));Inst a;
   u64 reg[66]{};bool valid[66]{};valid[65]=true;
   unordered_map<u64,Source> memory;
   unordered_map<u64,Counts> pcs;
   Counts total;
   for(int n=1;n<=end;n++){
     require(rd.next(a),"short");
     if(a.store()){
        // Single last-store interval per 4B word. Omit loads crossing a word
        // if even one word has a different latest writer.
        int d=a.ndata(),k=a.addr_inputs();
        bool ok=(!a.upd||a.base!=255)&&(d==1||d==2)&&a.size%d==0&&a.size/d<=8;
        for(int j=k;j<a.nin;j++)ok&=integer(a.src[j])&&valid[a.src[j]];
        Source s;
        if(ok){
          s={a.pc,reg[a.src[k]],reg[a.src[k+d-1]],a.ea,a.size/d,n};
          if(d==1)s.width=-s.width;
        }
        for(u64 q=a.ea>>2;q<=(a.ea+a.size-1)>>2;q++)memory[q]=s;
     }
     if(a.scalar()){
        auto it=memory.find(a.ea>>2);
        if(it!=memory.end()&&it->second.n){
          auto s=it->second;
          bool eligible=s.ea<=a.ea;
          for(u64 q=(a.ea>>2)+1;q<=(a.ea+a.size-1)>>2;q++){
             auto jt=memory.find(q);
             eligible&=jt!=memory.end()&&jt->second.n==s.n;
          }
          int size=abs(s.width);
          if(eligible&&a.ea+a.size<=s.ea+(s.width>0?2:1)*size){
             int half=(a.ea-s.ea)/size;
             int b=(a.ea-s.ea)%size;
             if(b+a.size<=size){
               u64 x=(half?s.v1:s.v0)>>(8*b),y=(half?s.v0:s.v1)>>(8*b);
               bool direct=!((x^a.value[a.first()])&mask(a.size));
               bool reverse=!((y^a.value[a.first()])&mask(a.size));
               if(s.width<0){total.ok+=direct;total.bad+=!direct;}
               else for(auto p:{&total,&pcs[s.pc]}){
                 p->direct+=direct&&!reverse;p->reverse+=reverse&&!direct;
                 p->ambig+=direct&&reverse;p->mixed+=!direct&&!reverse;
               }
             }
          }
        }
     }
     for(int j=0;j<a.nout;j++)if(a.dst[j]!=65){int r=a.dst[j];reg[r]=a.value[j];valid[r]=true;}
   }
   int d=0,r=0,m=0;
   for(auto& [pc,c]:pcs){
      d+=c.direct&&!c.reverse;r+=c.reverse&&!c.direct;m+=c.direct&&c.reverse;
      if(getenv("DUMP")&&(c.direct||c.reverse))cerr<<file.substr(0,sep)<<","<<hex<<pc<<dec<<","<<c.direct<<","<<c.reverse<<","<<c.mixed<<endl;
   }
   cout<<file.substr(0,sep);
   for(int v:{total.ok,total.bad,total.direct,total.reverse,total.ambig,total.mixed,d,r,m})cout<<","<<v;
   cout<<endl;
 }
}
