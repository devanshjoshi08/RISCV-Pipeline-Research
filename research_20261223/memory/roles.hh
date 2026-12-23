#pragma once
// SPEC26 ordinary-register store hypothesis tests, no assumptions about Pin operand ordering.
#include "../frontier/cross/v2.hh"
#include <algorithm>
#include <cassert>
#include <bit>
#include <iostream>
#include <unordered_map>
#include <vector>
namespace roles {
using U=uint64_t;using B=unsigned char;
struct Form {
    int count=0,width=0;
    int src[4]{};
    bool simple=false,ip=false;
    U key=0;
    Form(const v2::Raw& r){
        auto*b=r.bytes;width=r.size(4);
        bool regular=(width==2||width==4||width==8)&&!r.address(0)&&!b[8]&&!b[10]&&!b[11]&&!b[118+1];
        key=r.read(8,8);
        for(int j=12;j<16;j++)if(int s=b[j]){
           if(s==26){ip=true;continue;}
           if(s<3||s>18)regular=false;
           src[count++]=s;
        }
        simple=regular&&count>=1&&count<=3;
    }
};
struct Roles {
   enum Bits {VAR=1, SINGLE=2, BOTH=4};
   U key=0,ea=0,value=0;int ver[4]{};
   int seen=0,width=0,count=0;
   bool stable=true,simple=false,ip=false;
   int legal=0,excluded=0,needed=0;
   int contradictory=0,observed=0,compared=0,solo=0,changed=0;
   // legal = possible mask of direct data sources, with an extra bit at count for a literal.
   // excluded = inputs proven not in address under the model, needed = inputs required.
   int observe(const v2::Raw&r,const int* version){
      Form form(r);
      if(!seen){
         key=form.key;simple=form.simple;count=form.count;width=form.width;ip=form.ip;
         legal=(1<<(count+1))-1;
      }else if(key!=form.key||width!=form.width||simple!=form.simple)stable=false;
      seen++;
      if(!simple||!stable)return 0;
      int diff=0;
      for(int j=0;j<count;j++){
         int s=version[form.src[j]];diff|=(s!=ver[j])<<j;ver[j]=s;
      }
      U a=r.address(4),v=r.data(4);int status=0;
      if(seen>1){
         observed++;
         if(a!=ea){
           if(!diff)contradictory++;
           if(std::has_single_bit(unsigned(diff)))needed|=diff;
         }
         if(v!=value){
            legal&=diff;
            status|=VAR;changed++;
            if(std::has_single_bit(unsigned(diff))){
               status|=SINGLE;compared++;
               if(a==ea&&((v^value)&0xffff)){
                  excluded|=diff;status|=BOTH;solo++;
               }
            }
         }
      }
      ea=a;value=v;return status;
   }
   bool bad()const{return contradictory||!legal||bool(excluded&needed);}
};
struct State {
   int version[256]{};
   std::unordered_map<U,Roles> table;
   int observe(int i,const v2::Raw&r){
      int status=r.address(4)?table[r.pc()].observe(r,version):0;
      if(r.bytes[10])version[r.bytes[10]]=i;
      if(r.bytes[11])version[r.bytes[11]]=i;
      return status;
   }
};
}
