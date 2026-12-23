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
using Fn=U(U*,U*,U,U,U,U*,U,U);
struct Entry{Fn*f;int d,fp,mix,pad,extra;};
#include "m5_dist.inc"
struct Case{int variant,redirect,obs;};
constexpr U N=16000,W=4096;
static inline void sync_data(){asm volatile("dsb ish\n\tisb":::"memory");}
int main(int argc,char**argv){
    std::mt19937 gen(argc>1?std::strtoul(argv[1],nullptr,0):0xc38f1);
    std::vector<Case> panel;
    for(int j=0;j<int(std::size(probes));j++)for(int l:{0,1})for(int a:{0,1})if(!a||probes[j].extra)panel.push_back({j,l,a});
    puts("rep,variant,length,fp,mix,pad,extra,redirect,obs,initial,aliases,n,ns,final");
    alignas(128) U area[128]{};
    for(int rep=0;rep<9;rep++){
        std::shuffle(panel.begin(),panel.end(),gen);
        U initial=1000000+(gen()&0x3fffffff);
        for(auto [j,l,a]:panel){
            auto [f,length,fp,mix,pad,extra]=probes[j];
            U threshold=63*1024,delta=U(1)<<32;
            area[0]=initial;f(area,area+2*l,delta,initial,threshold,area+3*a,W,0);
            std::fill_n(area,128,U(0));area[0]=initial;
            sync_data();auto t0=std::chrono::steady_clock::now();sync_data();
            U result=f(area,area+2*l,delta,initial,threshold,area+3*a,N,0);
            sync_data();auto t1=std::chrono::steady_clock::now();
            auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(t1-t0).count();
            unsigned aliases=0;U slots[3]{initial,0,0},r=initial,old=0;
            for(U i=0;i<N;i++){
                slots[2*l]=r;old=r;I state=I(r)^I(N-i);
                for(int k=0;k<length;k++)state=(state^(state>>16))*0x7feb352du;
                state^=state>>15;
                int choice=(state&65535)>=threshold;
                if(!choice)aliases++;
                slots[choice]=r+delta;
                r=slots[0];
            }
            assert(result==r&&area[0]==slots[0]&&area[1]==slots[1]&&area[2]==slots[2]);
            if(mix)for(int k=0;k<pad/4;k++)assert(area[k+4]==old);
            printf("%d,%d,%d,%d,%d,%d,%d,%d,%d,%llu,%u,%llu,%lld,%llu\n",rep,j,length,fp,mix,pad,extra,l,a,initial,aliases,N,ns,result);
        }
    }
}
