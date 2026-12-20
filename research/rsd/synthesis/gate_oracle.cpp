#include "tage.hpp"
#include <cstdint>
#include <iostream>
#include <random>
int main(){
    CompactTage t;
    std::mt19937 rng(2401);
    for(unsigned i=0;i<2048;i++){
        const bool service=(rng()%8)!=0;
        auto pc=(rng()<<2)&((i%512<420)?0x3cu:0xfffffffcu);
        auto hist=rng()&((i%512<420)?0xffu:0x3fffffffu);
        auto lookup=i%2?pc:(rng()<<2)&0xfffffffcu;
        auto query=i%2?hist:rng()&0x3fffffffu;
        const bool taken=rng()&1u;
        const unsigned predicted=t.predict(lookup,query)|(t.predict(lookup+4,query)<<1);
        std::cout<<std::hex<<lookup<<' '<<query<<' '<<service<<' '<<pc<<' '<<hist<<' '
                 <<taken<<' '<<predicted<<'\n';
        if(service)t.train(pc,hist,taken);
    }
}
