// A single explicit intervention. Predictor code and native RNG remain unchanged.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
namespace panel {
using U=uint64_t;
inline U ordinal=0,start=0,fired=0;
inline U threshold=std::strtoull(std::getenv("TARGET_ORDINAL"),nullptr,10);
inline FILE* out=nullptr;
inline void fetched(unsigned piece,U now){
    if(!piece&&++ordinal==400001)start=now;
}
inline bool delay(){
    if(threshold&&!fired&&ordinal>=threshold){fired=ordinal;return true;}
    return false;
}
inline void record(U pc,U fetch,U execution,bool label,bool missed){
    if(!out)out=std::fopen("panel.bin","wb");
    if(!out||fetch>=execution||execution>UINT32_MAX||ordinal>2400000)std::abort();
    struct Record { U pc; uint32_t fetch,execution,ordinal,flags; };
    static_assert(sizeof(Record)==24);
    Record r{pc,uint32_t(fetch),uint32_t(execution),uint32_t(ordinal),uint32_t(label+2*(label!=missed))};
    if(std::fwrite(&r,sizeof(r),1,out)!=1)std::abort();
}
inline void report(U cycle){
    if(ordinal!=2400000||!out||std::fclose(out)||!start||(threshold&&!fired))std::abort();
    std::printf("\nPANEL %llu %llu %llu\n",(unsigned long long)start,(unsigned long long)cycle,(unsigned long long)fired);
}
}
