#pragma once
#include <cstdint>
#include <algorithm>
#include <cassert>
struct Phase {
    using U=uint32_t;
    U w,k,p,mode,mask,suffix,low,high,phase,pattern;
    Phase(U width,U prefix,U period,U policy=1):w(width),k(prefix),p(period),mode(policy){
        assert(w<32 && w>k+1 && k>=2*p && p);
        mask=(1u<<w)-1;suffix=(1u<<k)-1;low=mask>>1;high=low+1;phase=low>>k;
        pattern=0;for(U i=0;i<w;i+=p)pattern|=1u<<i;
    }
    bool repeat(U h)const{return ((h^(h>>p))&(suffix>>p))==0;}
    U extend(U h)const{return (pattern*(h&((1u<<p)-1)))&mask;}
    bool full(U h)const{return repeat(h)&&!((h^extend(h))&high);}
    U decode(U h)const{return (full(h)?extend(h):h)&low;}
    U next(U h,bool y)const{
        U raw=((h<<1)|unsigned(y))&mask;
        if(!mode)return raw;
        const bool rich=full(h);
        U prev=rich?extend(h):h;
        U t=((prev<<1)|unsigned(y))&mask;
        if(!repeat(t))return t;
        U r=extend(t);
        if(t!=r)return (t&low)|((~r)&high);
        U excess=rich?(((h^prev)>>k)&phase):phase;
        // Remaining steps to saturation, mapped to a zero delta once saturated.
        if(rich)excess=mode==2?((excess-1)&phase):(excess?excess-1:0u);
        if(mode==3)excess=0;
        return r^(excess<<k);
    }
};
