#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <vector>
using U=uint64_t;
using I=uint32_t;
using Fn=U(U*,U*,U,U,U,U,U,U);
extern "C" {Fn alias_wait0,alias_wait1,alias_wait2,alias_wait3,alias_wait4,alias_wait5,alias_wait6,alias_wait7,alias_wait8,alias_wait9;
            Fn alias_wait10,alias_wait11,alias_wait12,alias_wait13,alias_wait14,alias_wait15,alias_wait16,alias_wait17,alias_wait18,alias_wait19;}
static Fn* probes[]={alias_wait0,alias_wait1,alias_wait2,alias_wait3,alias_wait4,alias_wait5,alias_wait6,alias_wait7,alias_wait8,alias_wait9,
                    alias_wait10,alias_wait11,alias_wait12,alias_wait13,alias_wait14,alias_wait15,alias_wait16,alias_wait17,alias_wait18,alias_wait19};
struct Case{int variant,hits;};
constexpr U N=50000,W=10000;
static inline void sync_data(){asm volatile("dsb ish\n\tisb":::"memory");}
int main(int argc,char**argv){
    std::mt19937 gen(argc>1?std::strtoul(argv[1],nullptr,0):0xa58c2);
    std::vector<Case> panel;
    for(int j=0;j<20;j++)for(int h:{0,1,4,16,32,48,60,63,64})if(j<10||h==64)panel.push_back({j,h});
    puts("rep,variant,length,route,first,hits,initial,aliases,n,ns,final");
    alignas(128) U area[16]{};
    for(int rep=0;rep<15;rep++){
        std::shuffle(panel.begin(),panel.end(),gen);
        U initial=1000000+(gen()&0x3fffffff);
        for(auto [j,h]:panel){
            int length=(j/5)&1?5:1;
            U threshold=h*1024,delta=U(1)<<32;
            auto f=probes[j];
            f(area,area,delta,initial-W,threshold,0,W,0);
            std::fill_n(area,3,U(0));
            sync_data();auto t0=std::chrono::steady_clock::now();sync_data();
            U result=f(area,area,delta,initial,threshold,0,N,0);
            sync_data();auto t1=std::chrono::steady_clock::now();
            auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(t1-t0).count();
            unsigned aliases=0;U slots[3]{},r=initial;
            for(U i=0;i<N;i++){
                ++r;slots[j>=10?2:0]=r;I state=I(r);
                for(int k=0;k<length;k++)state=(state^(state>>16))*0x7feb352du;
                state^=state>>15;
                int choice=(state&65535)>=threshold;
                if(!choice)aliases++;
                slots[choice]=r+delta;
                r=slots[0];
            }
            assert(result==r&&area[0]==slots[0]&&area[1]==slots[1]&&area[2]==slots[2]);
            printf("%d,%d,%d,%d,%d,%d,%llu,%u,%llu,%lld,%llu\n",rep,j,length,j%5,j>=10,h,initial,aliases,N,ns,result);
        }
    }
}
