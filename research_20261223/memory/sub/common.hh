#pragma once
#include "../../interactions/aliases/common.hh"
#include "../../frontier/trace.hh"
#include <numeric>
#include <bit>
using namespace std;
namespace sub {
struct Mem {U load,store;};
struct Config {
    int rob,lq;
};
template<class F>
void each(const char* path,int count,F f){
    if(string(path).ends_with(".gz")){
       Source s(path);
       for(int i=0;i<count;i++){
          Rec r;bool ok=s.read(r);assert(ok);
          f(i,Mem{r.kind==1?r.ea:0,r.kind==2?r.ea:0});
       }
    }else{
       regcheck::Data data(path,count);
       for(int i=0;i<count;i++){
          auto&r=data.q[i];
          f(i,Mem{r.rd[0],r.wr[0]});
       }
    }
}
}
