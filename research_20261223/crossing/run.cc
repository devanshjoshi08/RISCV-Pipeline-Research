#include <algorithm>
#include <array>
#include <cstdint>
#include <random>
#include <cassert>
#include <cstdio>
#include <vector>
#include <chrono>
using namespace std;
using U=uint64_t;
using Fn=U(U*,U*,U,U,U,U,U,U);
extern "C" Fn probe0,probe1;
constexpr U inc=1ull<<32;
struct Test{int layout,old,load,hits,offset;};
struct Answer{U value,aliases;array<U,3> slots;};
inline void fence(){asm volatile("dsb ish\n isb":::"memory");}
Answer ref(U init,int h,int off,int n){
    Answer a{init,0,{}};
    for(int i=0;i<n;i++){
        U next=a.value+1;
        uint32_t r=next;
        for(int k=0;k<5;k++)r=(r^(r>>16))*0x7feb352du;
        r^=r>>15;
        int index=(r&65535)>=uint32_t(h*1024);
        a.slots[off]=next;a.slots[index]=next+inc;
        a.value=a.slots[0];a.aliases+=!index;
    }
    return a;
}
#ifndef CROSSING_ONLY
int main(int argc,char**argv){
    assert(argc==4);mt19937 gen(atoi(argv[1]));
    int n=atoi(argv[2]),reps=atoi(argv[3]);
    assert(n>=1000&&n<=500000&&reps>0);
    vector<Test> tests;
    for(int layout=0;layout<2;layout++)for(int old=0;old<8;old++)for(int load=0;load<8;load++){
        for(int h:{0,32,63,64})tests.push_back({layout,old,load,h,0});
        tests.push_back({layout,old,load,64,2});
    }
    alignas(128) U mem[16]{};
    printf("rep,order,layout,old,load,hits,offset,n,initial,aliases,final,ns\n");
    for(int i=0;i<reps;i++){
        shuffle(tests.begin(),tests.end(),gen);
        U init=1000000+(gen()&0x3fffffff);
        Answer known[65][3]{};
        for(auto h:{0,32,63,64})known[h][0]=ref(init,h,0,n);
        known[64][2]=ref(init,64,2,n);
        int order=0;
        for(auto [layout,old,load,h,off]:tests){
            Fn* fn=layout?probe1:probe0;
            int slot=old*8+load;
            if(layout)slot=63-slot;
            fn(mem,mem+off,inc,init-4096,h*1024,slot,4096,0);
            fill_n(mem,3,0);fence();
            auto t0=chrono::steady_clock::now();fence();
            U result=fn(mem,mem+off,inc,init,h*1024,slot,n,0);
            fence();auto t1=chrono::steady_clock::now();
            auto&v=known[h][off];assert(v.value==result&&equal(v.slots.begin(),v.slots.end(),mem));
            auto elapsed=chrono::duration_cast<chrono::nanoseconds>(t1-t0).count();
            printf("%d,%d,%d,%d,%d,%d,%d,%d,%llu,%llu,%llu,%lld\n",i,order++,layout,old,load,h,off,n,init,v.aliases,result,elapsed);
        }
        fflush(stdout);
    }
}

#endif
