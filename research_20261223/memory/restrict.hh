#pragma once
#include "fuse.hh"
#include "byteorder.hh"
namespace fuse {
// Conditional x86 shape rules for one-memory operand scalar flag operations.
// Modes operate incrementally. No constraint on store data, address payload or unknown opcodes.
struct Shape {
    int d=0,tie=0,width=0;
    array<int,3> reg{};
    bool ip=false,wide=false,pat=false,accumulator=false;
    roles::Length len;
    unsigned allowed=0;
    static unsigned keep(unsigned input,auto f){
       unsigned out=0;for(unsigned w=input;w;w&=w-1){
          int mask=countr_zero(w);if(f(mask))out|=1U<<mask;
       }return out;
    }
    void build(const Inputs&x,const v2::Raw&r){
       d=x.gprs;tie=x.output;width=r.size(0);auto*b=r.bytes;
       int p=0;bool a=false,c=false;
       for(int j=12;j<16;j++){
          int k=b[j];if(k==26)ip=true;
          if(k>=3&&k<=18){
             reg[p++]=k;wide|=k>=11;a|=k==10;c|=k==8;
          }
       }
       accumulator=a&&c;
       pat=!x.rmw&&p==d&&width&&width<=8&&(b[10]==25||b[11]==25);
       allowed=x.masks;
    }
    bool handle(int mode,int mask)const{
       if(!mode||!pat)return true;
       if(ip&&mask)return false;
       int size=popcount(unsigned(mask));
       bool tied=tie&&has_single_bit(unsigned(tie));
       bool special=accumulator&&width>=2;
       int cost=2+int(width==8||wide); // omit prefixes beyond minimal REX
       if(!size)cost+=4;
       if(size==2)cost++;
       if(size==1){
          int r=reg[countr_zero(unsigned(mask))];
          cost+=(r==6||r==15||r==5||r==16);
       }
       if(cost>len.bound())return false;
       if(!special&&size<d-1)return false;
       // If one GPR data operand is possible and a GPR is also written, reserve the
       // tied name unless encoding budget allows a BMI-style third operand.
       if(mode>=2&&tied&&!special&&size<d&&len.bound()<5+int(d==3)&&(mask|tie)!=(1<<d)-1)return false;
       if(mode>=3&&tied&&!special&&size<d&&(mask|tie)!=(1<<d)-1)return false;
       // Strong sensitivity only: distinct dest-read data and AGU names.
       if(mode>=4&&tied&&!special&&d>=2&&mask!=(((1<<d)-1)^tie))return false;
       return true;
    }
};
struct Constrain {
    Model& m;
    unordered_map<U,Shape> sites;
    unordered_map<U,unsigned> active;
    int empty=0,nonempty=0,exact=0,changed=0,pat=0,tied=0,forced=0;
    Constrain(Model&m,const char*file):m(m){
       v2::Stream f(file);U prev=0;
       for(int i=1;i<=m.n;i++){
          auto&r=f.next();if(prev)sites[prev].len.observe(r.pc()-prev);
          if(!m.inputs[i].masks){prev=0;continue;}
          auto&z=sites[r.pc()];if(!z.allowed)z.build(m.inputs[i],r);
          assert(z.allowed==m.inputs[i].masks);prev=r.pc();
       }
    }
    void choose(int mode){
       active.clear();
       for(auto&[pc,z]:sites){
           active[pc]=Shape::keep(z.allowed,[&](int mask){return z.handle(mode,mask);});
       }
       empty=nonempty=exact=changed=pat=tied=forced=0;
       for(int i=1;i<=m.n;i++)if(m.inputs[i].masks){
          U pc=m.g.recs[i].pc;
          auto& x=m.inputs[i];auto&z=sites.at(pc);auto w=active.at(pc);
          x.masks=w?w:z.allowed;
          if(i<=m.warm)continue;
          pat+=z.pat;tied+=z.pat&&z.tie;
          empty+=!w;nonempty+=bool(w);exact+=has_single_bit(w);
          changed+=x.masks!=z.allowed;
          forced+=z.pat&&z.tie&&!Shape::keep(x.masks,[&](int mask){return (mask&z.tie)!=0;});
       }
    }
    // Select one global mask per PC using raw schedule AGU release sums,
    // not claiming these are optimal or physically decodable.
    void fixed(bool low){
       unordered_map<U,array<long long,8>> local;
       for(int i=m.warm+1;i<=m.n;i++){
          auto& x=m.inputs[i];if(!x.masks)continue;
          auto& l=local[m.g.recs[i].pc];
          for(unsigned w=x.masks;w;w&=w-1){
             int mask=countr_zero(w),t=m.g.times[i].ren+2;
             for(int j=0;j<x.gprs;j++)if(mask&(1<<j))t=max(t,m.g.times[x.producer[j]].done);
             l[mask]+=t;
          }
       }
       for(int i=m.warm+1;i<=m.n;i++){
          auto& x=m.inputs[i];if(!x.masks)continue;
          auto&l=local.at(m.g.recs[i].pc);
          int best=countr_zero(x.masks);
          for(unsigned w=x.masks;w;w&=w-1){
             int mask=countr_zero(w);
             if(low?l[mask]<l[best]:l[mask]>l[best])best=mask;
          }
          x.truth=best;
       }
    }
};
}
