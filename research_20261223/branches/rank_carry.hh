#pragma once
#include "rank_branch.hh"
// A one-state, branch-only competitor. For a candidate prior rank,
// the count of successive occupied slots must equal the number of f1d0
// controls reached between that visit and the next f184.
namespace heapctrl {
inline int carry_only(int j,const Model &a=model){
  int current=a.key(j);
  if(current<0||j<0||j>=64||j!=a.visits)return -1;
  U mask=0;
  for(int h=0;h<j;h++){
    int length=a.carry[h];
    if(length<0||length>=32)return -1;
    U ones=(U(1)<<length)-1;
    auto ok=[&](int d){return d>=0&&d<32&&((mask>>d)&(2*ones+1))==ones;};
    int d=a.guess(h);
    if(h<a.c+a.k){
       if(h<a.c-1&&d>16)d=-1;
       if(!ok(d)&&h<a.c-1&&ok(h+1)&&h+1<=16)d=h+1;
       if(!ok(d)){
          d=0;while(d<=16&&!ok(d))d++;
          if(d>16)return -1;
       }
    }
    if(!ok(d))return -1;
    mask+=U(1)<<d;
  }
  return !(mask>>current&1);
}
}
