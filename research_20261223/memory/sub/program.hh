#pragma once
#include "common.hh"
#include "refbp.h"
namespace sub {
struct Op {
   U pc=0,load=0,store=0;
   int link=0,writer=0,seq=0;
   unsigned short parents=0;
   B latency=1;
   bool miss=false;
};
struct Edge {int target,link;};
struct Program {
   int n,warm,errors=0,split=0,high=0;
   vector<Op>a;vector<Edge>edges{{0,0}};
   Program(const char*file,int n,int warm):n(n),warm(warm),a(n+1){
      assert(n>warm&&warm>512);
      string name=file;
      bool arm=name.ends_with(".gz"),legacy=!arm&&!name.ends_with(".zstprefix");
      bool alias=!getenv("RAW_ID")&&legacy;
      bool linewait=getenv("WAIT_LINE");
      unique_ptr<Source>source;unique_ptr<regcheck::Data>data;
      if(arm)source=make_unique<Source>(file);
      else data=make_unique<regcheck::Data>(file,n+1);
      Reference ref(64);
      int regs[256]{},seq=0;
      unordered_map<U,int>latest;
      for(int i=1;i<=n;i++){
         auto& x=a[i];Macro m;vector<int>sources,dests;
         if(arm){
            Rec r;bool ok=source->read(r);assert(ok);
            m.pc=r.pc;m.target=r.target;m.taken=r.taken;
            static constexpr Type types[]={NONE,NONE,NONE,COND,JMP,IJMP,NONE,NONE,NONE,CALL,ICALL,RET};
            m.type=types[r.kind];
            if(r.kind==1)x.load=r.ea;
            if(r.kind==2)x.store=r.ea;
            if(r.kind==6||r.kind==7)x.latency=3;
            for(int k=0;k<r.nin;k++)sources.push_back(r.in[k]);
            for(int k=0;k<r.nout;k++)dests.push_back(r.out[k]);
         }else{
            auto&r=data->q[i-1];m.pc=r.ip;m.target=data->q[i].ip;
            if(!legacy)m.type=Type(data->kind[i-1]);
            else if(r.has(26,true)){
              bool rs=r.has(6),rf=r.has(25),ri=r.has(26),ws=r.has(6,true),ro=false;
              for(int z:r.src)ro|=z&&z!=6&&z!=25&&z!=26;
              if(!rs&&!rf&&!ro)m.type=JMP;
              else if(!rs&&!ri&&!rf&&ro)m.type=IJMP;
              else if(!rs&&ri&&!ws&&(rf||ro))m.type=COND;
              else if(rs&&ri&&ws&&!rf)m.type=ro?ICALL:CALL;
              else if(rs&&!ri&&ws)m.type=RET;
              else m.type=OTHER;
            }else if(r.br)m.type=COND;
            m.taken=m.type!=NONE&&(m.type==COND||m.type==OTHER?bool(r.tk):true);
            x.load=r.rd[0];x.store=r.wr[0];split+=bool(r.rd[1]||r.wr[1]);
            auto norm=[&](int z){return alias?int(pin_alias::id(z).parent):z;};
            bool other=false;
            for(int z:r.src)if(z&&z!=26){sources.push_back(norm(z));other|=norm(z)!=6&&z!=25;}
            for(int z:r.dst)if(z&&z!=26){
                if(norm(z)==6&&(r.br||x.load||x.store||!other))continue;
                dests.push_back(norm(z));
            }
         }
         x.pc=m.pc;
         auto edge=[&](int parent){
            if(!parent)return;
            assert(parent<i);x.parents++;
            auto& v=a[parent];edges.push_back({i,v.link});v.link=int(edges.size())-1;
         };
         for(int z:sources)edge(regs[z]);
         for(int z:dests)regs[z]=i;
         if(x.load){
            x.seq=seq++;
            high+=x.load>0xffffffffULL;
            auto it=latest.find(x.load>>(linewait?6:0));
            if(it!=latest.end()){x.writer=it->second;edge(x.writer);}
         }
         if(x.store)latest[x.store>>(linewait?6:0)]=i;
         if(m.type!=NONE){
             auto g=ref.at(m,i-1);x.miss=m.type==COND&&g.pred!=m.taken;
             errors+=x.miss&&i>warm;
         }
      }
   }
};
}
