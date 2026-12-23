#pragma once
#include "dyad.hh"
#include <array>
namespace dyad {
// K <= 4. Fragment order in the array is chronological, oldest to youngest.
// The time tag is the youngest logical store. The array is an interchange
// form for tests and modeling, not storage in the proposed entry.
using Parts=std::array<u64,4>;
constexpr int shapes[]={0,1,1,2,5};
constexpr int factorial[]={1,1,2,6,24};
constexpr int offset[]={0,0,1,3,15,135};
inline bool dyadic(u64 a){
    if(!a)return false;
    int n=std::popcount(a),b=std::countr_zero(a);
    return natural(b,n)&&span(b,n)==a;
}
inline int shape(const Parts&v,int begin,int n){
    if(n==1){assert(dyadic(v[begin]));return 0;}
    u64 all=0;
    for(int j=0;j<n;++j){
        assert(!(all&v[begin+j]));all|=v[begin+j];
    }
    auto[l,r]=decode(all);
    int left=0;
    while(left<n&&(v[begin+left]&l))++left;
    assert(left&&left<n);
    int base=0;
    for(int x=1;x<left;++x)base+=shapes[x]*shapes[n-x];
    return base+shape(v,begin,left)*shapes[n-left]+shape(v,begin+left,n-left);
}
inline void recover(Parts&v,int begin,int n,int rank,u64 all){
    if(n==1){assert(rank==0&&dyadic(all));v[begin]=all;return;}
    int left=1;
    while(rank>=shapes[left]*shapes[n-left]){
        rank-=shapes[left]*shapes[n-left];
        ++left;assert(left<n);
    }
    auto[a,b]=decode(all);
    recover(v,begin,left,rank/shapes[n-left],a);
    recover(v,begin+left,n-left,rank%shapes[n-left],b);
}
inline int encode(const Parts&p,int n){
    assert(n>=1&&n<=4);
    Parts sorted=p;
    std::sort(sorted.begin(),sorted.begin()+n);
    int order=0;
    for(int i=0;i<n;++i){
        int less=0;for(int j=i+1;j<n;++j)less+=p[j]<p[i];
        order+=less*factorial[n-i-1];
    }
    int code=offset[n]+shape(sorted,0,n)*factorial[n]+order;
    assert(code>=offset[n]&&code<offset[n+1]);return code;
}
inline Parts unpack(u64 all,int code){
    assert(code>=0&&code<offset[5]);
    int n=1;while(code>=offset[n+1])++n;
    code-=offset[n];
    Parts src{},result{};
    recover(src,0,n,code/factorial[n],all);
    int order=code%factorial[n];
    for(int i=0;i<n;++i){
        int x=order/factorial[n-i-1];order%=factorial[n-i-1];
        result[i]=src[x];
        for(int j=x+1;j<n-i;++j)src[j-1]=src[j];
    }
    return result;
}
}
