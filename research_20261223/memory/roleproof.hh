#pragma once
#include "roles.hh"
#include <array>
#include <numeric>
#include <set>
namespace roles {
// One source register at a variable-EA site, with other address state held constant.
// Width may be 32 or 64. Conservatively compare only low 16 bits.
using H=uint16_t;
using std::array;
struct Diff {
  array<H,8> values{};
  int n=-1;
  void add(H v){
      if(std::find(values.begin(),values.begin()+n,v)==values.begin()+n)values[n++]=v;
  }
  bool has(H x) const{return n<0||std::find(values.begin(),values.begin()+n,x)!=values.begin()+n;}
  void keep(Diff q){
      if(n<0)*this=q;
      else {int k=0;for(int j=0;j<n;j++)if(q.has(values[j]))values[k++]=values[j];n=k;}
  }
  void exact(H x){n=1;values[0]=x;}
  void witness(U d){
      // EA=B+S*I+constant. Either field can be absent, both can name the same register.
      // For 2/4/8 an extra 1/2/3 bits determine the low 16 of the register difference.
      Diff q;q.n=0;
      for(int j=0;j<=3;j++)if(!(d&((1<<j)-1)))q.add(H(d>>j));
      q.add(H(d*43691));q.add(H(d*52429));q.add(H(d*36409));
      keep(q);
  }
};
struct Equation {
    B from=0;array<B,3> factor{};
    int mask()const{return int(factor[0]!=0)+2*int(factor[1]!=0)+4*int(factor[2]!=0);}
    bool operator<(const Equation& q)const{return from<q.from||(from==q.from&&factor<q.factor);}
    bool permits(const array<Diff,3>& bits,H addr,H data,bool equal) const{
       if(from==3&&!equal)return false;
       if(from<3&&!bits[from].has(data))return false;
       int modulus=65536,a=-1,b=-1;
       for(int j=0;j<3;j++)if(factor[j]){
          auto& z=bits[j];
          if(j==from)addr-=factor[j]*data;
          else if(z.n<0)modulus=std::gcd(modulus,int(factor[j]));
          else if(z.n==1)addr-=factor[j]*z.values[0];
          else if(a<0)a=j;else b=j;
       }
       if(modulus==1)return true;
       if(a<0)return addr%modulus==0;
       for(int i=0;i<bits[a].n;i++){
          int m=addr-int(factor[a])*bits[a].values[i];
          if(b<0){if(m%modulus==0)return true;continue;}
          for(int j=0;j<bits[b].n;j++)if((m-int(factor[b])*bits[b].values[j])%modulus==0)return true;
       }
       return false;
    }
};
struct Trial {
   bool initialized=false;
   std::vector<Equation> free;
   void build(int count,bool ip){
      initialized=true;std::set<Equation> unique;
      for(int data=-1;data<count;data++)for(int base=-1;base<count;base++)for(int index=-1;index<count;index++)
      for(int scale:{1,2,4,8}){
         if(ip&&(base>=0||index>=0))continue;
         Equation q;q.from=data<0?3:data;
         if(base>=0)q.factor[base]++;
         if(index>=0)q.factor[index]+=scale;
         unique.insert(q);
      }
      free.assign(unique.begin(),unique.end());
   }
   void apply(const array<Diff,3>& bits,H addr,H data,bool equal){
      free.erase(std::remove_if(free.begin(),free.end(),[&](const auto&q){return !q.permits(bits,addr,data,equal);}),free.end());
   }
};
struct Result {
  int valid=0,allowed=0,unique=0,possible=0,required=0,datas=0;
  int allvalid=0,allallowed=0;
  Result()=default;
  explicit Result(const Trial&t,int count,bool strict,int ordered){
      int all=(1<<count)-1;
      required=all;
      for(auto&q:t.free){
         int addr=q.mask(),data=q.from==3?0:1<<q.from;
         if(strict&&(addr|data)!=all)continue;
         if(ordered&&data&&data!=(1<<(count-1)))continue;
         valid++;allowed|=addr;datas|=1<<q.from;required&=addr;
         possible|=1<<addr;
      }
      unique=std::has_single_bit(unsigned(possible));
  }
};
struct Single {
   U address=0,form=0;
   int last=-1;bool stable=true,vary=false;
   bool use()const{return stable&&vary;}
};
struct Observation {int pc=0;U ea=0;};
struct Occurrence {
   U address=0,value=0;
   int pc=0;
   array<int,3> names{};
};
struct Proof {
  State state;
  std::unordered_map<U,int> index;
  std::vector<U> pc;
  std::vector<Single> one;
  std::vector<Occurrence> events;
  std::unordered_map<int,std::vector<Observation>> values;
  std::vector<Trial> result;
  int noise=0,training=0,solo=0,constrained=0;
  Proof()=default;
  Proof(const char*file,int n){
     int names[256]{};std::iota(names,names+256,1);
     v2::Stream stream(file);
     for(int i=1;i<=n;i++){
        auto&r=stream.next();state.observe(i,r);
        if((r.address(0)||r.address(4))&&!r.bytes[8]){
           auto [it,newkey]=index.try_emplace(r.pc(),int(pc.size()));
           if(newkey){pc.push_back(r.pc());one.emplace_back();}
           int p=it->second;Form form(r);
           int gpr=0,v=0;
           for(int k=0;k<form.count;k++)if(int s=form.src[k];s>=3&&s<=18){gpr++;v=names[s];}
           auto& o=one[p];
           if(!form.ip&&gpr==1&&form.count==1&&(!r.address(0)||!r.address(4))){
              U addr=r.address(0)?r.address(0):r.address(4);
              if(o.last!=-1){
                 o.vary|=addr!=o.address;
                 if((o.last==v&&addr!=o.address)||o.form!=form.key)o.stable=false;
              }
              o.last=v;o.address=addr;o.form=form.key;
              auto& list=values[v];
              if(list.empty()||list.back().pc!=p||list.back().ea!=addr)list.push_back({p,addr});
           }else o.stable=false;
           if(r.address(4)&&form.simple){
              Occurrence e{r.address(4),r.data(4),p,{}};
              for(int k=0;k<form.count;k++)e.names[k]=names[form.src[k]];
              events.push_back(e);
           }
        }
        for(int k=10;k<12;k++)if(r.bytes[k])names[r.bytes[k]]=256+2*i+(k-10);
     }
     result.resize(pc.size());
     for(auto&q:one)solo+=q.use();
  }
  Diff compare(int a,int b,bool witnesses){
     Diff d;if(a==b){d.exact(0);return d;}
     if(!witnesses)return d;
     auto x=values.find(a),y=values.find(b);
     if(x!=values.end()&&y!=values.end())for(auto& p:x->second)if(one[p.pc].use())
          for(auto& q:y->second)if(p.pc==q.pc)d.witness(p.ea-q.ea);
     if(d.n==0){noise++;d.n=-1;}
     constrained+=d.n>=0;
     return d;
  }
  void solve(int depth,bool witnesses){
     noise=training=constrained=0;
     result.assign(pc.size(),Trial{});
     std::vector<std::vector<int>> old(pc.size());
     int at=0;
     for(auto&e:events){
        auto& z=state.table[pc[e.pc]];auto& t=result[e.pc];
        if(z.stable){
            if(!t.initialized)t.build(z.count,z.ip);
            auto& prev=old[e.pc];
            for(int off=1;off<=std::min(depth,int(prev.size()));off++){
               auto& q=events[prev[prev.size()-off]];
               array<Diff,3> bits;
               for(int j=0;j<z.count;j++)bits[j]=compare(e.names[j],q.names[j],witnesses);
               training++;
               t.apply(bits,H(e.address-q.address),H(e.value-q.value),e.value==q.value);
            }
            prev.push_back(at);
        }
        at++;
     }
  }
  Result get(U p,bool strict=false,int ordered=0){
     auto i=index.find(p);if(i==index.end())return {};
     auto& t=result[i->second];if(!t.initialized)return {};
     return Result(t,state.table[p].count,strict,ordered);
  }
};
}
