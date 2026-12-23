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
struct Entry{Fn*f;int d,idx,late,pad;};
#include "m5_silent.inc"
struct Case{int variant,hits,late;};
constexpr U N=40000,W=10000;
static inline void sync_data(){asm volatile("dsb ish\n\tisb":::"memory");}
int main(int argc,char**argv){
    std::mt19937 gen(argc>1?std::strtoul(argv[1],nullptr,0):0x26bf5);
    std::vector<Case> panel;
    for(int j=0;j<int(std::size(probes));j++)for(int h:{0,16,63,64})for(int l:{0,1})panel.push_back({j,h,l});
    puts("rep,variant,length,index,late,pad,hits,redirect,initial,aliases,n,ns,final");
    alignas(128) U area[16]{};
    for(int rep=0;rep<9;rep++){
        std::shuffle(panel.begin(),panel.end(),gen);
        U initial=1000000+(gen()&0x3fffffff);
        for(auto [j,h,l]:panel){
            auto [f,length,idx,late,pad]=probes[j];
            U threshold=h*1024,delta=U(1)<<32;
            area[0]=initial;f(area,area+2*l,delta,initial,threshold,0,W,0);
            std::fill_n(area,3,U(0));area[0]=initial;
            sync_data();auto t0=std::chrono::steady_clock::now();sync_data();
            U result=f(area,area+2*l,delta,initial,threshold,0,N,0);
            sync_data();auto t1=std::chrono::steady_clock::now();
            auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(t1-t0).count();
            unsigned aliases=0;U slots[3]{initial,0,0},r=initial;
            for(U i=0;i<N;i++){
                slots[2*l]=r;I state=I(r)^I(N-i);
                for(int k=0;k<length;k++)state=(state^(state>>16))*0x7feb352du;
                state^=state>>15;
                int choice=(state&65535)>=threshold;
                if(!choice)aliases++;
                slots[choice]=r+delta;
                r=slots[0];
            }
            assert(result==r&&area[0]==slots[0]&&area[1]==slots[1]&&area[2]==slots[2]);
            printf("%d,%d,%d,%d,%d,%d,%d,%d,%llu,%u,%llu,%lld,%llu\n",rep,j,length,idx,late,pad,h,l,initial,aliases,N,ns,result);
        }
    }
}
