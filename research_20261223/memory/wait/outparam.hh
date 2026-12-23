#pragma once
#include <cstdint>
using U=std::uint64_t;
using I=std::uint32_t;
template<class T>using Callback=T*(*)(T*const*,U,U);
template<class T>using Runner=U(*)(Callback<T>,U,U,U,U,U);
template<int d>static inline int select_slot(U x,U threshold){
    I z=x;
    for(int k=0;k<d;k++)z=(z^(z>>16))*I(0x7feb352d);
    return ((z^(z>>15))&65535)>=threshold;
}
template<class T,int d>T* choose(T*const*slots,U x,U threshold);
template<class T,int init,int path>U operate(Callback<T> f,U n,U seed,U threshold,U initial,U mask);
