#include "outparam.hh"
#include <vector>
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <random>
struct Result{U value;I kind,extra,tag,pad;};
static_assert(sizeof(Result)==24);
using Fn=Result*(*)(Result*const*,U,U);
struct Request{Fn call;U data,kind;};
template<int what>
__attribute__((noinline))Result* generic(Result*const*list,U src,U kind){
   Result* p=list[0];
   if constexpr(what==0){
      if(kind==0){p->extra=6;return p;}
      p->value=src;p->kind=6;p->tag=1;
   }else if constexpr(what==1){
      Result* dest=list[!kind];dest->value=src;
      p->kind=kind?6:0;p->extra=kind?0:6;p->tag=kind;
      return dest;
   }else{
      p->value=src;p->kind=6;p->tag=6;
   }
   return p;
}
template<int clear,int mode>
__attribute__((noinline))U invoke(const Request* requests,U n,U repeats,U mask){
    U total=0;Result result[2];
    Result* const list[2]={result,result+1};
    for(U rep=0;rep<repeats;rep++){
      for(U i=0;i<n;i++){
        if constexpr(clear)result[0]={};
        else{result[0].value=0;result[0].tag=0;}
        auto& op=requests[i];auto* written=op.call(list,op.data,op.kind);
        U index=mode==0?0:(mask&(mode==1?U(result):U(written)));
        total+=result[0].tag+result[index].value;
      }
    }
    return total;
}
using Test=U(*)(const Request*,U,U,U);
Test funcs[]={invoke<0,0>,invoke<0,1>,invoke<0,2>,invoke<1,0>,invoke<1,1>,invoke<1,2>};
static inline void fence(){asm volatile("dsb ish\n\tisb":::"memory");}
struct Stream{
    std::vector<Request>warm,data;U check=0,prior=0;
    void add(int t,U x,U tag,bool roi,int mode){
       if((mode&2)&&t==2)return;
       Fn f=t==2?generic<2>:(mode&1?generic<1>:generic<0>);
       // Scratch receives a harmless nonzero value in the record that originally omitted a write.
       (roi?data:warm).push_back({f,t==0?U(17):x,U(t)});
       (roi?check:prior)+=x+tag;
    }
};
int main(int argc,char**argv){
    assert(argc==2);std::mt19937 rng(std::strtoul(argv[1],nullptr,0));
    int roi,t;U x,tag;
    Stream streams[4];
    while(std::scanf("%d %d %llu %llu",&roi,&t,&x,&tag)==4){
        assert(roi==0||roi==1);assert(t>=0&&t<=2);
        assert((t==0)==(x==0));assert((t==0&&tag==0)||(t==1&&tag==1)||(t==2&&tag==6));
        for(int m=0;m<4;m++)streams[m].add(t,x,tag,roi,m);
    }
    assert(streams[0].data.size()==1108&&streams[2].data.size()==874);
    constexpr U reps=64;
    std::vector<int> order;
    for(int i=0;i<24;i++)order.push_back(i);
    std::puts("rep,mode,clear,route,items,reps,ns,sum");
    for(int rep=0;rep<21;rep++){
       std::shuffle(order.begin(),order.end(),rng);
       for(auto z:order){
           auto& q=streams[z/6];auto f=funcs[z%6];
           U prior=f(q.warm.data(),q.warm.size(),8,0);assert(prior==q.prior*8);
           fence();auto a=std::chrono::steady_clock::now();fence();
           U total=f(q.data.data(),q.data.size(),reps,0);
           fence();auto b=std::chrono::steady_clock::now();
           assert(total==q.check*reps);
           auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(b-a).count();
           std::printf("%d,%d,%d,%d,%zu,%llu,%lld,%llu\n",rep,z/6,z%6/3,z%3,q.data.size(),reps,ns,total);
       }
    }
}
