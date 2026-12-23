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
using Fn=U(U*,U*,U,U,U,U,U);
extern "C" {Fn probe0,probe1,probe2,probe3,probe4,probe5,probe6,probe7;}
static Fn* probes[]={probe0,probe1,probe2,probe3,probe4,probe5,probe6,probe7};
struct Case{int variant,mode;U high;};
constexpr U N=100000,W=8192;
static inline void sync_data(){asm volatile("dsb ish\n\tisb":::"memory");}
int main(){
    std::mt19937 gen(0x72b35);
    std::vector<Case> panel;
    for(int j=0;j<8;j++)for(int m=0;m<3;m++)for(U h=0;h<2;h++)panel.push_back({j,m,h});
    puts("rep,variant,length,source,base,width,mode,high,initial,aliases,n,ns,final");
    alignas(128) U area[16]{};
    for(int rep=0;rep<15;rep++){
        std::shuffle(panel.begin(),panel.end(),gen);
        U initial=gen()&0x3fffffff;
        for(auto [j,m,h]:panel){
            int length=j&1?5:1;
            U mask=m==2?8:0,bias=m==1?8:0,delta=h<<32;
            auto f=probes[j];
            U ignored=f(area,area,delta,initial-W,mask,bias,W);(void)ignored;
            area[0]=0;area[1]=0;
            sync_data();auto t0=std::chrono::steady_clock::now();sync_data();
            U result=f(area,area,delta,initial,mask,bias,N);
            sync_data();auto t1=std::chrono::steady_clock::now();
            auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(t1-t0).count();
            unsigned aliases=0;U slots[2]{},r=initial;
            for(U i=0;i<N;i++){
                ++r;slots[0]=r;I state=I(r);
                for(int k=0;k<length;k++)state=(state^(state>>16))*0x7feb352du;
                state^=state>>15;
                int choice=((state&mask)^bias)/8;
                if(!choice)aliases++;
                slots[choice]=j>=6?r:r+delta;
                r=(j==4||j==5)?I(slots[0]):slots[0];
            }
            assert(result==r&&area[0]==slots[0]&&area[1]==slots[1]);
            printf("%d,%d,%d,%s,%d,%d,%d,%llu,%llu,%u,%llu,%lld,%llu\n",rep,j,length,j>=6?"reg":"add",j==2||j==3,j==4||j==5?32:64,m,h,initial,aliases,N,ns,result);
        }
    }
}
