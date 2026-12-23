#include <bit>
#include <cassert>
#include <cstdint>
#include <array>
using uint=uint32_t;
using ulong=uint64_t;
#define TH
#define TG
#define DEV
#define CLZ(a) std::countl_zero(a)
inline uint weight(const int*c,uint j){return c[j]-(j?c[j-1]:0);}
#include "rank.inc"
extern "C" int ranked(const int*p,const int*q,const uint*salt,int*ids,const uint*rank,uint*returned){
    uint before[8]={},prefix[8*32]={};
    for(int h=0;h<8;h++){
        uint res=0;
        for(int i=0;i<2048;i++){
            int d=int(weight(p+2048*h,i))-int(weight(q+2048*h,i));
            if(d<0&&i<ids[h])before[h]-=d;
            if(d>0)res+=d;
            if((i+1)%64==0)prefix[h*32+i/64]=res;
        }
    }
    Wide z;
    int n=rank_transport(p,q,prefix,before,salt,ids,rank,z);
    for(int i=0;i<7;i++)returned[i]=z.d[i];
    return n;
}
