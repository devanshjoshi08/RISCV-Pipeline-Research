#pragma once
#include "roleproof.hh"
namespace roles {
struct Facts {
   struct Low {H bits=0;bool conflict=false;};
   std::unordered_map<int,Low> known;
   int warnings=0;
   void set(int name,U bits){
      auto [it,added]=known.try_emplace(name,Low{H(bits),false});
      auto&x=it->second;
      if(!added&&!x.conflict&&H(bits)!=x.bits){warnings++;x.conflict=true;}
   }
   int get(int name)const{
      auto it=known.find(name);if(it==known.end()||it->second.conflict)return -1;
      return it->second.bits;
   }
};
static bool duplicate(U key){
   for(int i=0;i<4;i++){
      int s=(key>>(32+8*i))&255;if(!s||s==26)continue;
      for(int j=0;j<i;j++)if(s==int((key>>(32+8*j))&255))return true;
   }
   return false;
}
static void filter(Proof& p){
   for(auto& [pc,z]:p.state.table)if(z.simple&&duplicate(z.key))z.stable=false;
}
// Optional x86-64 push/call/pop/ret signatures. Keep separate from general algebra.
static Facts stack_refs(const char*file,int n,std::unordered_map<U,int>&weights,int warm){
   Facts result;
   v2::Stream input(file);
   int sp=7;
   for(int i=1;i<=n;i++){
      auto&r=input.next();auto*b=r.bytes;
      if(i>warm&&r.address(4))weights[r.pc()]++;
      int to=b[10]==6?256+2*i:b[11]==6?257+2*i:0;
      bool has=std::find(b+12,b+16,6)!=b+16;
      if(has){
         bool call=b[8]&&(b[120]==3||b[120]==4);
         bool push=to&&!b[11]&&!r.address(0)&&!b[8];
         bool ret=b[8]&&b[120]==5;
         bool pop=to&&b[11]&&!r.address(4)&&!b[8]&&(getenv("LEGACY_POP")||(!b[13]&&!b[14]&&!b[15]&&b[12]==6));
         if(r.address(4)&&r.size(4)==8&&(call||push)){
             result.set(sp,r.address(4)+8);
             if(to)result.set(to,r.address(4));
         }
         if(r.address(0)&&r.size(0)==8&&(ret||pop)){
             result.set(sp,r.address(0));
             if(pop)result.set(to,r.address(0)+8);
         }
      }
      if(to)sp=to;
   }
   return result;
}
struct Propagate {
    Proof& p;int rounds=0,empty=0,noise=0,signals=0,derived=0,tokens=0,conflicts=0;
    Propagate(Proof&p):p(p){}
    // mode bit 0 additional one-GPR witnesses, bit 1 direct data low16, bit 2 SP facts.
    bool step(int mode,const Facts& stack){
       rounds++;
       std::vector<Result> before(p.pc.size());
       for(int j=0;j<int(p.pc.size());j++)if(p.result[j].initialized)
           before[j]=Result(p.result[j],p.state.table[p.pc[j]].count,false,0);
       std::unordered_map<int,std::vector<Observation>> extra;
       Facts fixed;
       if(mode&4)fixed=stack;
       int named=0,additional=0;
       for(auto& e:p.events){
          auto& r=before[e.pc];if(!r.valid)continue;
          if((mode&1)&&r.unique&&std::has_single_bit(unsigned(r.allowed))){
             int k=std::countr_zero(unsigned(r.allowed));
             auto& list=extra[e.names[k]];
             if(list.empty()||list.back().pc!=e.pc||list.back().ea!=e.address)
               list.push_back({e.pc,e.address});
             additional++;
          }
          if((mode&2)&&std::has_single_bit(unsigned(r.datas))&&r.datas<8){
             int k=std::countr_zero(unsigned(r.datas));
             fixed.set(e.names[k],e.value);named++;
          }
       }
       conflicts+=fixed.warnings;
       signals=additional;derived=named;tokens=fixed.known.size();
       std::vector<int> last(p.pc.size(),-1);
       bool changed=false;
       for(int i=0;i<int(p.events.size());i++){
          auto&e=p.events[i];auto& cand=p.result[e.pc].free;if(cand.empty())continue;
          auto old=cand.size();
          int j=last[e.pc];last[e.pc]=i;
          array<int,3> here{};
          for(int k=0;k<3;k++)here[k]=fixed.get(e.names[k]);
          // A direct data source imposes equality of low 16 bits on every occurrence.
          cand.erase(std::remove_if(cand.begin(),cand.end(),[&](const Equation&q){
             return q.from<3&&here[q.from]>=0&&H(e.value)!=here[q.from];
          }),cand.end());
          if(j>=0){
             auto& prev=p.events[j];array<Diff,3> bits;bool active=false;
             for(int k=0;k<3&&e.names[k];k++){
                int a=e.names[k],b=prev.names[k];auto& t=bits[k];
                if(a==b){t.exact(0);continue;}
                int v=fixed.get(b);
                if(v>=0&&here[k]>=0){t.exact(H(here[k]-v));active=true;}
                if(mode&1){
                   auto u=extra.find(a),w=extra.find(b);
                   if(u!=extra.end()&&w!=extra.end())
                     for(auto& x:u->second)for(auto& y:w->second)if(x.pc==y.pc){t.witness(x.ea-y.ea);active=true;}
                }
                if(t.n>=0){
                   auto weak=p.compare(a,b,true);
                   if(weak.n>=0)t.keep(weak);
                   if(t.n==0){noise++;t.n=-1;}
                }
             }
             if(active)p.result[e.pc].apply(bits,H(e.address-prev.address),H(e.value-prev.value),e.value==prev.value);
          }
          if(cand.empty())empty++;
          changed|=old!=cand.size();
       }
       return changed;
    }
};
}
