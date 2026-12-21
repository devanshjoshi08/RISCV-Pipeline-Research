// Exercise extreme parameters without materializing up to 536,870,942 bits.
// Each witness is periodic to stop, then disagrees at stop if unsaturated.
#ifdef NDEBUG
#error enable assertions
#endif
#include "../theory/union.hpp"
#include <algorithm>
#include <array>
#include <cstdio>
#include <random>
using U = std::uint32_t;
using V = std::uint64_t;
using Ages = std::array<U,31>;
static std::mt19937 gen(8381);
static U groups=0,edges=0;
static V mask(U n){return (V(1)<<n)-1;}

static void test(U w,U k,U periods,U origin){
    ++groups;
    PhaseUnion f(w,k,periods);
    const U m=w-1, c=m+(V(1)<<(m-k));
    assert(c==f.cap);
    auto check = [&](V h,V x,const Ages &age){
        assert(h<=mask(w) && f.decode(h)==(x&mask(m)) && (h&mask(k))==(x&mask(k)));
        U longest=0;
        for(U p=1;p<=k;p++) if(periods&(1u<<p)){
            assert(f.length(h,p)==age[p]);
            longest=std::max(longest,age[p]);
        }
        assert(f.full(h)==(longest>=w) && f.repeat(h)==(longest>=k));
        if(longest<k) assert(x==h);
        if(longest>=w) assert((h^x)==((V(c)-longest)<<k));
    };
    for(int trial=0;trial<6;++trial){
        V seed=(trial<2 ? trial?mask(origin):0 : gen()&mask(origin));
        for(U stop:{k,std::max(k,m-1),m,w,std::min(w+1,c),std::max(w,c-1),c}){
            V x=0;
            for(U i=0;i<w;++i) x|=((((seed>>(i%origin))&1)^(i==stop))<<i);
            V h=x;
            if(stop<m) h^=V(1)<<m;
            if(stop>=w) h^=(V(c)-stop)<<k;
            Ages age{};
            for(U p=1;p<=k;++p) if(periods&(1u<<p)){
                U i=p;
                while(i<w && !(((x>>i)^(x>>(i-p)))&1)) ++i;
                age[p]=i<w?i:stop;
            }
            check(h,x,age);
            for(U y:{0u,1u}){
                Ages next{};
                for(U p=1;p<=k;++p) if(periods&(1u<<p))
                    next[p]=(y==((x>>(p-1))&1))?std::min(c,age[p]+1):p;
                check(f.next(h,y),((x<<1)|y)&mask(w),next);
                ++edges;
            }
        }
    }
}

int main(){
    for(U w=2;w<=31;++w)for(U k=1;k<w;++k){
        for(U p=1;p<=k;++p) test(w,k,1u<<p,p);
        const U d=(k+2)/2;
        test(w,k,U(mask(d+1)-1),d);
        U pm=0;
        for(U p=1;p<=k;++p) if(k%p==0) pm|=1u<<p;
        test(w,k,pm,k);
    }
    std::printf("PASS width 2..31 groups=%u transitions=%u max_cap=%u\n",
                groups,edges,PhaseUnion(31,1,2).cap);
}
