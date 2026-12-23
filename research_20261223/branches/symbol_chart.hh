#pragma once
#include "full_chart.hh"
namespace symbols {
using namespace aliascheck;
struct Edge{
 u64 pc,next;
 bool operator==(const Edge&x)const{return x.pc==pc&&x.next==next;}
};
inline vector<Edge> ed;
inline vector<uint8_t> taken;
enum Match{OPP=1,DIR=2,DIFFER=4,TRUEOPP=8,OWN=16,HASDIFF=32,ORIG=64,PROBE=128,SEMANTIC=256,SEED=512};
struct Totals{
 long n=0,opp=0,full=0,diff=0,strict=0,known=0,dir=0,dirknown=0,wrongprior=0;
 void step(unsigned f){
   n++;opp+=!!(f&OPP);full+=!!(f&TRUEOPP);diff+=!!(f&DIFFER);
   strict+=!!(f&ORIG);known+=!!(f&PROBE);dir+=!!(f&SEMANTIC);dirknown+=!!(f&SEED);
   wrongprior+=!!(f&HASDIFF);
 }
 void emit(const char*name,int rank){
   fprintf(stderr,"\nSYMBOL,%s,%d",name,rank);
   for(long x:{n,opp,full,diff,strict,known,dir,dirknown,wrongprior})fprintf(stderr,",%ld",x);
   fprintf(stderr,"\n");
 }
};
inline bool same(const Event&a,const Event&b,int n){
 return !memcmp(ed.data()+a.s-n,ed.data()+b.s-n,n*sizeof(Edge));
}
struct Analyze:Chart{
 void init(int n){
   Chart::init(n);static_assert(sizeof(Edge)==16);
   ed.reserve(n+1000);ed.resize(1000);taken.reserve(n+1000);taken.resize(1000);
 }
 void push(u64 pc,bool y,u64 next){
   Chart::push(pc,y,next);ed.push_back({pc,u64(next|u64(y))});taken.push_back(y);
   assert(!(next&1));
 }
 void dump(const char*name,int mode){
   vector<unsigned> all(v.size()),up(v.size()),prov(v.size());
   for(slot=0;slot<NHIST;slot++){
      int n=m[slot+1]/5;unsigned mask=(1u<<min(27,5*n))-1;
      unordered_map<unsigned,Cell,Key,Key> cells;cells.reserve(errors);
      for(unsigned i=0;i<v.size();i++)if(v[i].wrong)cells.try_emplace(i);
      Totals count;
      for(unsigned i=0;i<v.size();i++){
         auto it=cells.find(i);if(it==cells.end())continue;
         auto&e=v[i];auto&c=it->second;
         if(e.wrong){
           unsigned f=0;
           for(auto j:c.group[!e.y]){
              auto&old=v[j];
              if(((old.p^e.p)&mask)||memcmp(codes.data()+e.s-n,codes.data()+old.s-n,n))continue;
              f|=OPP;
              if(!memcmp(taken.data()+e.s-n,taken.data()+old.s-n,n))f|=DIR;
              if(same(old,e,n))f|=TRUEOPP;else f|=DIFFER;
           }
           for(auto j:c.group[e.y]){
              auto&old=v[j];if(((old.p^e.p)&mask))continue;
              if(same(old,e,n))f|=OWN;
              else if(!memcmp(codes.data()+e.s-n,codes.data()+old.s-n,n))f|=HASDIFF;
           }
           if((f&OPP)&&!(f&TRUEOPP))f|=ORIG|((f&OWN)?PROBE:0);
           if((f&OPP)&&!(f&DIR))f|=SEMANTIC|((f&OWN)?SEED:0);
           count.step(f);all[i]|=f;
           if(slot+1==e.hit)prov[i]=f;
           if(slot+1>e.hit)up[i]|=f;
         }
         auto&g=c.group[e.y];bool found=false;
         for(unsigned j:g)if(((v[j].p^e.p)&mask)==0&&same(e,v[j],n)){found=true;break;}
         if(!found)g.push_back(i);
      }
      assert(count.n==errors);count.emit(name,slot+1);
   }
   Totals x,y,z;
   for(unsigned i=0;i<v.size();i++)if(v[i].wrong){
      x.step(all[i]);y.step(up[i]);if(v[i].hit)z.step(prov[i]);
   }
   x.emit(name,0);y.emit(name,30);z.emit(name,29);
 }
};
inline Analyze stream;
}
