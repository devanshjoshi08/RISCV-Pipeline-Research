#include "../cbp.h"
#include <iostream>
#include <unordered_map>
using namespace std;
struct Ptr{
 u64 site=0;
 int n=0;bool chained=false,recent=false;
};
struct Key{
 Ptr edge{};
 u64 site=0;
 int n=0;bool small=false,known=false;
};
struct Branch{
 int n=0;
 Ptr direct{};
 Key key{},indirect{};
 u64 site=0;
};
struct Reg{
 u64 value=0;
 int n=0;
 Ptr origin{};
 Key index{};
 Branch decision{};
};
struct Seen {
 u64 addr=0,value=0;int n=0;bool write=false,known=false;
};
struct Tot {
 int n=0,miss=0,t=0,last=0;
 int direct=0,drecent=0,index=0,irecent=0,table=0,table_r=0,table_s=0,table_k=0;
 int dmiss=0,imiss=0,tmiss=0,trmiss=0,tsmiss=0,tkmiss=0;
 u64 pc=0,idxpc=0,edgepc=0;
 void add(int n_,const Branch& b,bool wrong,bool taken){
   n++;miss+=wrong;t+=taken;
   if(n_-b.n>48)return;
   if(b.direct.chained){
     direct++;drecent+=b.direct.recent;dmiss+=b.direct.recent&&wrong;
   }
   if(b.key.edge.chained){
     index++;irecent+=b.key.edge.recent;imiss+=b.key.edge.recent&&wrong;
   }
   auto k=b.indirect;
   if(k.edge.chained){
     table++;tmiss+=wrong;
     if(k.edge.recent){
       table_r++;trmiss+=wrong;
       if(k.small){
          table_s++;tsmiss+=wrong;
          if(k.known){table_k++;tkmiss+=wrong;}
       }
       pc=b.site;idxpc=k.site;edgepc=k.edge.site;
     }
   }
 }
};
static void run(const string& name,const string& path,int end){
 Reader rd(path);Inst a;
 Reg r[66]{};r[65].n=1;
 vector<Seen> seen(1<<16);
 int epoch=0;
 unordered_map<u64,Tot> totals;
 unsigned char g[65536]{};u64 gh=0,target=0;
 for(int n=1;n<=end;n++){
    require(rd.next(a),"short");
    if(target&&a.pc!=target){fill_n(r,66,Reg{});r[65].n=1;epoch=n;}
    target=a.branch()?a.target:a.pc+4;
    int nr=0;
    Key idx;Branch input;
    for(int j=0;j<a.nin;j++){
       auto& v=r[a.src[j]];
       if(v.index.edge.chained&&v.index.n>idx.n&&n-v.index.n<=32)idx=v.index;
       if(v.decision.n>input.n&&n-v.decision.n<=48)input=v.decision;
       nr++;
    }
    if(a.type==3){
       auto& c=g[(gh^(a.pc>>2))&65535];
       bool wrong=(c>=2)!=a.taken;
       c=a.taken?min(3,c+1):max(0,c-1);gh=2*gh+a.taken;
       if(n>400000)totals[a.pc].add(n,input,wrong,a.taken);
    }
    Reg newreg;
    if(a.scalar()){
       auto value=a.value[a.first()];
       auto& old=seen[mix(a.ea)&65535];
       bool recent=old.n>epoch&&old.addr==a.ea&&old.known&&n-old.n<=4096&&old.value==value;
       bool write=recent&&old.write;
       Ptr ptr;
       for(int j=0;j<a.nin;j++){
         auto& v=r[a.src[j]];
         if(v.value>=4096&&v.origin.n&&v.origin.n>ptr.n&&n-v.origin.n<=512&&
            (v.value-a.ea<=256||a.ea-v.value<=256))ptr=v.origin;
       }
       Ptr orig{a.pc,n,ptr.site==a.pc,write};
       Key key{ptr,a.pc,n,value<65536,recent};
       newreg={value,n,orig,key,{n,orig,key,idx,a.pc}};
       old={a.ea,value,n,false,true};
    }else if(a.store()){
       if(a.ndata()>0&&a.ndata()<=2&&a.size==a.ndata()*8&&(!a.upd||a.base!=255)){
          for(int j=0;j<a.ndata();j++){
             auto& src=r[a.src[a.nin-1-j]];auto ea=a.ea+j*8;
             seen[mix(ea)&65535]={ea,src.value,n,true,src.n>0};
          }
       }else seen[mix(a.ea)&65535]={};
    }
    for(int k=0;k<a.nout;k++){
       int out=a.dst[k];if(out==65)continue;
       if(a.scalar()&&k==a.first()){r[out]=newreg;continue;}
       Reg v{a.value[k],n};
       if(!a.load()&&!a.store()&&!a.branch()){
          v.index=idx;v.decision=input;
          if(nr==1&&r[a.src[0]].value==v.value)v.origin=r[a.src[0]].origin;
       }
       r[out]=v;
    }
 }
 for(auto&[pc,z]:totals)if(z.direct||z.index||z.table){
   cout<<name<<","<<hex<<pc<<dec;
   for(int x:{z.n,z.t,z.miss,z.direct,z.drecent,z.dmiss,z.index,z.irecent,z.imiss,z.table,z.tmiss,z.table_r,z.trmiss,z.table_s,z.tsmiss,z.table_k,z.tkmiss})cout<<","<<x;
   cout<<","<<hex<<z.pc<<","<<z.idxpc<<","<<z.edgepc<<dec<<"\n";
 }
 cout.flush();
}
int main(int argc,char**argv){
 cout<<"trace,pc,total,taken,wrong,direct,drecent,dmiss,index,irecent,imiss,table,tmiss,table_r,trmiss,table_s,tsmiss,table_k,tkmiss,loadpc,idxpc,edgepc\n";
 for(int i=1;i<argc;i+=3)run(argv[i],argv[i+1],stoi(argv[i+2]));
}
