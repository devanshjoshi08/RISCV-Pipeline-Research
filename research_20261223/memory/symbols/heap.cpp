#include "../cbp.h"
#include <unordered_map>
#include <iostream>
using namespace std;
struct Last{u64 value=0,pc=0;int ordinal=0;bool store=false;};
int main(int argc,char**argv)try{
 require(argc==2,"path");
 Reader r(argv[1]);u64 reg[66]{};
 unordered_map<u64,Last> cells;
 constexpr u64 pc=0xfffff0d8f184ULL;
 Inst a;Last rank_prev,slot_prev,link_prev,prior,source;
 u64 node=0,next=0,rank=0,base=0,slot=0,value=0;
 cout<<"n,node,next,rank,base,slot,value,taken,prev_node,prev_source";
 for(string k:{"rank","slot","link"})for(string f:{"addrprev","pcprev","nprev","stprev"})cout<<","<<k<<f;
 cout<<'\n';
 for(int n=1;n<=2400000;n++){
  require(r.next(a),"eof");
  if(a.pc==pc-20){node=a.ea-40;rank=a.value[0];rank_prev=cells[a.ea];source=prior;}
  if(a.pc==pc-16)base=a.value[0];
  if(a.pc==pc-8){
     require(a.ea==node+24,"next");next=a.value[0];link_prev=cells[a.ea];
     prior={next,a.pc,n,false};
  }
  if(a.pc==pc-4){
     require(a.ea==base+rank*8,"slot");slot=a.ea;value=a.value[0];slot_prev=cells[a.ea];
  }
  if(a.pc==pc){
     require((!value)==!!a.taken,"sense");
     cout<<n<<","<<node<<","<<next<<","<<rank<<","<<base<<","<<slot<<","<<value<<","<<int(a.taken)<<","<<source.value<<","<<source.ordinal;
     for(auto z:{rank_prev,slot_prev,link_prev})cout<<","<<z.value<<","<<z.pc<<","<<z.ordinal<<","<<z.store;
     cout<<'\n';
  }
  if(a.load()||a.store()){
     for(int j=0;j<a.size;j+=8){
        int k=a.load()?a.first()+j/8:a.nin-1-j/8;
        bool ok=k>=0&&a.size>=j+8&&k<(a.load()?a.nout:a.nin)&&(a.load()?a.dst[k]:a.src[k])<32;
        u64 v=ok?(a.load()?a.value[k]:reg[a.src[k]]):~0ULL;
        cells[a.ea+j]={v,a.pc,n,a.store()};
     }
  }
  for(int j=0;j<a.nout;j++)if(a.dst[j]!=65)reg[a.dst[j]]=a.value[j];
 }
 return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
