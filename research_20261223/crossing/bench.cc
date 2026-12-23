#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <chrono>
#include <vector>
using V=std::uint64_t;
using F=V(V*,V,V,unsigned,int);
#define ITEMS(d) extern "C" F loop##d##0,loop##d##1,loop##d##2,loop##d##3;
ITEMS(1) ITEMS(5)
struct Case{F*func;int depth,mode,h;};
static void fence(){asm volatile("dsb ish\nisb":::"memory");}
struct Ref{V words[2];V aliases;};
static Ref golden(V start,V step,int depth,unsigned threshold,int n){
    Ref ans{{start,0},0};
    for(int i=0;i<n;i++){
        V next=ans.words[0]+1;
        V a=next&0xffffffffu;
        for(int j=0;j<depth;j++)a=((a^(a/65536))*2146121005u)&0xffffffffu;
        bool same=((a^(a/32768))%65536)<threshold;
        ans.words[0]=next;
        if(same){ans.words[0]+=step;ans.aliases++;}else ans.words[1]=next+step;
    }
    return ans;
}
int main(int argc,char**argv){
    assert(argc==2);
    std::mt19937 rng(std::atoi(argv[1]));
    std::vector<Case> cases;
    constexpr int n=48000;
    F*funcs[2][4]={{loop10,loop11,loop12,loop13},{loop50,loop51,loop52,loop53}};
    for(int d:{1,5})for(int m=0;m<4;m++)for(int h:{0,1,16,32,48,60,63,64})
        cases.push_back({funcs[d==5][m],d,m,h});
    std::puts("rep,order,depth,mode,hits,n,start,aliases,final,ns");
    alignas(128) V a[16]{};
    for(int rep=0;rep<23;rep++){
        std::shuffle(cases.begin(),cases.end(),rng);
        V start=(V(rng())<<32)|rng(),step=V(1)<<32;
        int ord=0;
        for(auto [fn,d,m,h]:cases){
            auto ans=golden(start,step,d,h*1024,n);
            fn(a,start-4096,step,h*1024,4096);
            std::fill_n(a,16,0);fence();
            auto t0=std::chrono::steady_clock::now();fence();
            V end=fn(a,start,step,h*1024,n);
            fence();auto t1=std::chrono::steady_clock::now();
            assert(end==ans.words[0]&&std::equal(ans.words,ans.words+2,a));
            assert(std::all_of(a+2,a+16,[](V x){return x==0;}));
            auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(t1-t0).count();
            std::printf("%d,%d,%d,%d,%d,%d,%llu,%llu,%llu,%lld\n",rep,ord++,d,m,h,n,start,ans.aliases,end,ns);
        }
    }
}
