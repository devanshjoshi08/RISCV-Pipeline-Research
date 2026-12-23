#include <array>
#include <cstdint>
#include <chrono>
#include <cassert>
#include <cstdio>
#include <random>
#include <algorithm>
#include <vector>
using namespace std;
using B=uint8_t;
using U=uint32_t;
using Clock=chrono::steady_clock;
using Chain=U(U,U);
using Br=U(U,const B*);
extern "C" Chain dataSel,oldSel,projSel,freeSel,dataAdc,oldAdc,projAdc,freeAdc;
extern "C" Br lateBoth,projectZero,projectTwo,guardZero,guardTwo,freeBoth;
static Chain* const funcs[]={dataSel,oldSel,projSel,freeSel,dataAdc,oldAdc,projAdc,freeAdc};
static Br* const arms[]={lateBoth,projectZero,projectTwo,guardZero,guardTwo,freeBoth};
static const char*names[]={"dataSel","oldSel","projSel","freeSel","dataAdc","oldAdc","projAdc","freeAdc"};
static const char*alts[]={"lateBoth","projectZero","projectTwo","guardZero","guardTwo","freeBoth"};
static int64_t ns(Clock::time_point a,Clock::time_point b){
    return chrono::duration_cast<chrono::nanoseconds>(b-a).count();
}
int main(){
    mt19937 rng(4101317);
    constexpr U repeats=32768;
    array<B,repeats> data{};
    array<int,8> ci{};array<int,6> bi{};
    for(int i=0;i<8;i++)ci[i]=i;
    for(int i=0;i<6;i++)bi[i]=i;
    puts("kind,round,order,mode,parameter,iterations,check,ns");
    for(int r=-2;r<41;r++){
        shuffle(ci.begin(),ci.end(),rng);
        int order=0;
        for(int i:ci){
            int rev=rng()&1;
            for(int flag:{rev,1-rev}){
                auto begin=Clock::now();
                U out=funcs[i](repeats,2*flag);
                auto end=Clock::now();
                assert(out==11);
                if(r>=0)printf("chain,%d,%d,%s,%d,%u,%u,%lld\n",r,order++,names[i],flag,repeats,out,ns(begin,end));
            }
        }
        for(int p:{0,1,4,7,8}){
            U expected=0;
            for(auto&v:data){v=2*((rng()&7)<p);expected+=v/2;}
            shuffle(bi.begin(),bi.end(),rng);order=0;
            for(int i:bi){
                auto begin=Clock::now();
                U out=arms[i](repeats,data.data());
                auto end=Clock::now();
                assert(out==expected);
                if(r>=0)printf("br,%d,%d,%s,%d,%u,%u,%lld\n",r,order++,alts[i],p,repeats,out,ns(begin,end));
            }
        }
    }
}
