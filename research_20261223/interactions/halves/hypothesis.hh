#pragma once
#include "../../frontier/trace.hh"
#include <algorithm>
enum SourceType{NONE,ZERO_PAGE,ZERO_REGION,SIMD};
constexpr const char* kinds[]={"none","page","region","simd"};
struct Hidden{
    SourceType type=NONE;
    U ea=0,bytes=0,lo=0,hi=0;
};
inline Hidden infer(const Rec&r,const U*reg,const bool*ok,const U*high){
    if(r.nout)return {};
    if(r.kind==0&&r.nin==1&&ok[r.in[0]]){
        U b=reg[r.in[0]];
        if(r.pc==0xffffd48a9000ULL&&r.in[0]==3&&!(b%64))return {ZERO_REGION,b,64};
        if((r.pc==0xffff0000085ba75cULL||r.pc==0xffff800010567134ULL||r.pc==0xffff800008523d7cULL)
           &&r.in[0]==0&&!(b%64))return {ZERO_PAGE,b,64};
    }
    if(r.kind==6&&r.nin==3&&r.in[1]==9&&r.in[2]==32&&ok[r.in[0]]&&ok[9]&&ok[32]&&
       ((r.pc==0xffff7fc54480ULL&&r.in[0]==23)||(r.pc==0xffff7fc54484ULL&&r.in[0]==10))){
        return {SIMD,reg[r.in[0]]+(reg[9]<<3),16,reg[32],high[32]};
    }
    return {};
}
