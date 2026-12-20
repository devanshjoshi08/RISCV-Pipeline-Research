#include "tage.hpp"
#include "phase.hpp"
#include <cstdint>
#include <iostream>
#include <random>
#include <cstdlib>

int main(int argc, char **argv){
    if(argc!=2)return 1;
    using U=uint32_t;
    CompactTage table;
    Phase q(30,22,2,std::atoi(argv[1]));
    std::mt19937 rng(4424);
    U history=0,dir=0;
    for(U i=0;i<1024;i++){
        U btb=rng()%4,cond=rng()%4,enable=rng()%4;
        U valid=rng()%4,miss=rng()%4,repaircond=rng()%4,resolved=rng()%4;
        U saved[2]={U(rng())&q.mask,U(rng())&q.mask};
        if(i%16<12){
            // Inject a full run and allow a few unconstrained transitions.
            valid=i%4==0?3:0;
            miss=(i%16==0?1:2);
            if(i%4==0){
                unsigned j=miss>>1;
                saved[j]=q.extend(rng()&3)^((rng()&127)<<22);
                repaircond=0;
            }
            btb=cond=enable=3;
        }
        U next=history;
        for(U lane=0;lane<2;lane++)if(btb&cond&enable&(1u<<lane)){
            const bool y=dir&(1u<<lane);
            next=q.next(next,y);
            if(y)break;
        }
        for(U lane=0;lane<2;lane++)if(valid&miss&(1u<<lane))
            next=(repaircond&(1u<<lane))?q.next(saved[lane],resolved&(1u<<lane)):saved[lane];
        const U pc=(rng()<<2)&(i%16<12?0x3c:0xfffffffcu);
        const U addr=i%4?pc:(rng()<<2);
        const U upd=i%4?next:rng()&q.mask;
        const bool service=(rng()%8)!=0,taken=rng()&1;
        const U expected=table.predict(pc,next)|(table.predict(pc+4,next)<<1);
        std::cout<<std::hex<<pc<<' '<<service<<' '<<addr<<' '<<upd<<' '<<taken<<' '
                 <<btb<<' '<<cond<<' '<<enable<<' '<<valid<<' '<<miss<<' '
                 <<repaircond<<' '<<resolved<<' '<<(uint64_t(saved[1])<<30|saved[0])<<' '
                 <<next<<' '<<expected<<'\n';
        if(service)table.train(addr,upd,taken);
        history=next;
        dir=expected;
    }
}
