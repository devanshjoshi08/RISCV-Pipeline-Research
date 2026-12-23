#pragma once
// Fixed-schedule MDP opportunity measurements. Actual timestamps depend on all inputs.
// Alternate address readiness is measured for stores only on this identical schedule.
#include "roles.hh"
#include "writemodel.hh"
enum Policy{All,Certified,LastMixed,LastAll,Push,Vector,Common,Best,Count};
struct Stats {
  int stores=0,moved=0,loads=0,alias=0,late=0,late1=0,late3=0,late8=0,late20=0,same=0,stack=0,rmw=0;
  int pure=0,cert=0,vector=0,two=0,forced=0,adv=0;
  long long cycles=0;
};
struct Hazard {
 Graph&g;Replay&raw;int n,warm;
 struct Store {int address[Count]{},ready[4]{};B branch=NONE;bool taken=false;bool stackAny=false;bool stack=false,rmw=false,plain=false,cert=false,vector=false,two=false,forced=false;};
 vector<Store> slots;
 roles::State patterns;
 Hazard(Graph&g,Replay&raw,string file):g(g),raw(raw),n(g.n),warm(raw.warm),slots(n+1){
    v2::Stream f(file.c_str());
    int versions[256]{};
    for(int i=1;i<=n;i++){
       auto&r=f.next();patterns.observe(i,r);
       if(r.bytes[8]){slots[i].branch=r.bytes[120];slots[i].taken=r.bytes[9];}
       if(r.address(4)){
          auto& z=slots[i];auto& p=patterns.table[r.pc()];roles::Form form(r);
          bool hasSP=false,vec=false,other=false;
          int values[4]{},sps[4]{};
          int k=0;
          for(int j=0;j<form.count;j++){
             int s=form.src[j],source=versions[s];
             if(source){assert(source==g.recs[i].producer[k]);++k;}
             hasSP|=s==6;vec|=s>32;other|=s<3||(s>18&&s<=32);
             values[j]=source?g.times[source].done:0;sps[j]=s;
          }
          assert(k==g.recs[i].parents);
          z.rmw=r.address(0);
          bool push=hasSP&&!z.rmw&&r.size(4)==8&&r.bytes[10]==6&&!r.bytes[11];
          bool branch=hasSP&&!z.rmw&&r.size(4)==8&&r.bytes[8]&&
                  (r.bytes[120]==CALL||r.bytes[120]==ICALL);
          z.stack=push||branch;
          z.stackAny=hasSP&&r.size(4)==8&&((r.bytes[10]==6&&!r.bytes[11])||
               (r.bytes[8]&&(r.bytes[120]==CALL||r.bytes[120]==ICALL)));
          z.vector=!z.rmw&&vec&&!other&&!r.bytes[8]&&!r.bytes[10]&&!r.bytes[11];
          z.plain=form.simple;
          z.two=form.simple&&form.count>=2;
          for(int q=0;q<Count;q++)z.address[q]=g.times[i].ren+2;
          for(int j=0;j<form.count;j++){
             z.ready[j]=values[j];auto accept=[&](int q){z.address[q]=max(z.address[q],values[j]);};
             accept(All);
             if(j+1!=form.count)accept(LastAll);
             if(sps[j]==6)accept(Push);
             if(sps[j]>=3&&sps[j]<=18)accept(Vector);
          }
          z.address[Best]=g.times[i].ren+2;
          if(z.stackAny&&z.address[Push]!=z.address[Best])z.stackAny=false;
          z.cert=!p.bad()&&p.excluded;
       }
       // Keep aligned with SP_ENGINE=1. All branches, memory and SP-only instructions.
       bool other=false;
       for(int j=12;j<16;j++)if(r.bytes[j]&&r.bytes[j]!=6&&r.bytes[j]!=25&&r.bytes[j]!=26)other=true;
       for(int k=10;k<12;k++)if(int s=r.bytes[k]){
          if(s==6&&(r.bytes[8]||r.address(0)||r.address(4)||!other))continue;
          if(s!=26)versions[s]=i;
       }
    }
    for(int i=1;i<=n;i++)if(raw.m[i].write){
       auto& z=slots[i];auto&p=patterns.table[g.recs[i].pc];auto*a=z.address;
       bool scoped=p.simple&&p.stable&&!p.bad(),last=scoped&&p.count>=1&&(p.legal&(1<<(p.count-1)));
       z.cert=last&&p.excluded==(1<<(p.count-1));z.forced=last&&(p.needed&(1<<(p.count-1)));
       bool plausible=last&&p.count>=2&&p.changed&&!z.forced;
       int trimmed=a[LastAll],all=a[All];
       a[Certified]=z.cert?trimmed:all;
       a[LastMixed]=plausible?trimmed:a[Certified];
       a[LastAll]=last&&p.count>=2&&!z.forced?trimmed:a[Certified];
       if(!z.stack)a[Push]=all;
       if(!z.vector)a[Vector]=all;
       a[Common]=min({a[Push],a[Vector],a[LastMixed]});
    }
 }
 void run(string id){
    Stats stats[Count]{};
    for(int i=warm+1;i<=n;i++){
       auto&x=raw.m[i];auto&r=g.recs[i];auto&s=slots[i];
       if(x.write)for(int q=0;q<Count;q++){
          auto&t=stats[q];t.stores++;t.moved+=s.address[q]<s.address[All];
       }
       if(!x.read)continue;
       int issue=g.times[i].ren+2;for(int k=0;k<r.parents;k++)issue=max(issue,g.times[r.producer[k]].done);
       for(int q=0;q<Count;q++){
          auto&t=stats[q];t.loads++;int p=0,late=0;
          for(int j=x.begin;j<x.limit;j++){
             int k=raw.producers[j];
             int d=slots[k].address[q]-issue;
             if(d>late){late=d;p=k;}
          }
          t.alias+=x.begin!=x.limit;
          if(late){
              auto& origin=slots[p];
              t.late++;t.late1+=late>1;t.late3+=late>3;t.late8+=late>8;t.late20+=late>20;
              t.stack+=origin.stack;t.rmw+=origin.rmw;t.pure+=origin.plain;t.cert+=origin.cert;
              t.vector+=origin.vector;t.two+=origin.two;t.forced+=origin.forced;
              t.same+=raw.m[p].store_addr==x.address&&raw.m[p].write>=x.read;
              t.cycles+=late;
          }
       }
    }
    for(int q=0;q<Count;q++){
       auto&t=stats[q];
       cout<<id<<","<<q<<","<<t.stores<<","<<t.moved<<","<<t.loads<<","<<t.alias<<","<<t.late<<","<<t.late1<<","<<t.late3<<","<<t.late8<<","<<t.late20
         <<","<<t.same<<","<<t.stack<<","<<t.rmw<<","<<t.pure<<","<<t.cert<<","<<t.vector<<","<<t.two<<","<<t.forced<<","<<t.cycles<<endl;
    }
    assert(stats[Best].late==0);
 }
};
