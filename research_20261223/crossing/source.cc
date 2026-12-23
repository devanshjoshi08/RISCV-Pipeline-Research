#include <cstdint>
using V=std::uint64_t;
template<int depth,int mode> static inline V update(V *a,V r,V inc,unsigned limit,int n){
    for(int i=0;i<n;i++){
        ++r;
        if constexpr(mode!=3)a[0]=r;
        std::uint32_t x=r;
        for(int j=0;j<depth;j++)x=(x^(x>>16))*0x7feb352du;
        x^=x>>15;
        const unsigned id=(x&65535u)>=limit;
        if constexpr(mode==3)a[0]=r;
        a[id]=r+inc;
        if constexpr(mode==1)r=id?r:r+inc;
        else if constexpr(mode==2)r+=inc&(V(id)-1);
        else r=a[0];
    }
    return r;
}
#define BUILD(d,m) extern "C" __attribute__((noinline)) V loop##d##m(V*a,V r,V inc,unsigned limit,int n){return update<d,m>(a,r,inc,limit,n);}
#define GEN(d) BUILD(d,0) BUILD(d,1) BUILD(d,2) BUILD(d,3)
GEN(1) GEN(5)
