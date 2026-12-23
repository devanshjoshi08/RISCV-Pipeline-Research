#pragma once
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <utility>
namespace dyad {
using u64=std::uint64_t;
inline u64 span(int lo,int length){
    assert(length>=1&&lo>=0&&lo+length<=64);
    return ((~u64(0))>>(64-length))<<lo;
}
// Spatially ordered decoded payload masks. Infer the smallest binary tree
// node containing the union, then separate its two children.
inline std::pair<u64,u64>decode(u64 mask){
    assert(std::popcount(mask)>=2);
    unsigned first=std::countr_zero(mask),last=63u-std::countl_zero(mask);
    unsigned half=std::bit_floor(first^last);
    unsigned cut=(last&-half);
    assert(first<cut&&cut<=last&&cut<64);
    u64 low=mask&((u64(1)<<cut)-1);
    return {low,mask^low};
}
inline std::pair<u64,u64>order(u64 mask,bool earlierHigh){
    auto x=decode(mask);if(earlierHigh)std::swap(x.first,x.second);return x;
}
inline bool natural(u64 address,int length){
    return std::has_single_bit(unsigned(length))&&!(address&(length-1));
}
inline bool accepts(u64 earlier,u64 later){
    if(!earlier||!later||(earlier&later))return false;
    auto[a,b]=order(earlier|later,earlier>later);
    return a==earlier&&b==later;
}
}
