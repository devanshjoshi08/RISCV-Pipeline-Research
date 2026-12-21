// Produce expected registered outputs for the complete predictor wrapper.
// Deliberately expand patterns by bit, independently of the RTL reductions.
#include "tage.hpp"
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <random>

using U = uint32_t;
constexpr U mask=(1u<<30)-1;
U pattern(U x, U p) {
    U v=0;
    for (U i=0; i<30; ++i) v |= ((x>>(i%p)) & 1u) << i;
    return v;
}
U advance(U x, bool bit, U p) {
    if (!p) return ((x<<1)|bit)&mask;
    const U eq=((1u<<22)-1), high=1u<<29, motif=pattern(x,p);
    const bool rich=((motif^x)&(eq|high))==0;
    U z=(((rich ? motif : x)<<1)|bit)&mask;
    const U want=pattern(z,p);
    if ((z^want)&eq) return z;
    if (z!=want) return (z&(high-1))|(~want&high);
    U age=((motif^x)>>22)&127;
    return want ^ ((rich ? (age ? age-1 : 0) : 127)<<22);
}
int main(int argc, char **argv) {
    assert(argc==2 || argc==3);
    const bool directed=(argc==3);
    const U p=std::atoi(argv[1]);
    assert(p==0 || p==2 || p==12);
    CompactTage table;
    std::mt19937 g(7291);
    U h=0, dir=0, stall=0, packet[2]={}, result[2]={}, iq[16]={};
    U suppress=0, repairs=0, advanced=0;
    U fetch_delta=0, repair_delta=0;
    auto step=[&](U x,bool bit,U &count) {
        U out=advance(x,bit,p);
        if(out!=advance(x,bit,0)) ++count;
        return out;
    };
    for (U i=0; i<(directed?512u:2048u); ++i) {
        U pc=g()&~3u, rw=g()&~3u, rename=g()&~3u, btb[2]={U(g())&~3u,U(g())&~3u};
        U red0=g()%8==0, red1=g()%8==0, begin=g()%8==0, stalled=g()%8==0;
        U capture=g()%4, enqueue=g()%4, dispatch=g()%256, issue=g()%256;
        U service=g()%8!=0, update=g()&~3u, uh=g()&mask, outcome=g()%2;
        U hits=g()%4, cond=g()%4, enable=stalled?0:g()%4, valid=g()%4, miss=g()%4;
        U conditional=g()%4, actual=g()%4;
        if (i<512) {
            hits=cond=enable=valid=actual=begin=stalled=0;
            capture=enqueue=3;
            dispatch=issue=0x10;
            if (directed && i>=4) {
                if (i%168>=160) {
                    hits=cond=enable=3;
                } else {
                    valid=miss=conditional=1;
                    actual= i<168 ? ((i/4)%2) : i<336 ? ((i/4)%3==1) : 1;
                }
            } else if (!directed && i>=256) {
                valid=miss=conditional=1;
                actual=(i/4) % 3 == 2;
            }
        }
        if (i%4==0) update=pc;
        if (!directed && i%4!=1) uh=h;
        if (directed) {
            pc=update=btb[0]=btb[1]=0x4000;
            red0=red1=0;
            service=1;
            uh=(i&1) ? 0x15555555u : 0x2aaaaaaau;
        }
        U pred_pc=pc, next=h;
        for (U lane=0; lane<2; ++lane) {
            const U m=1u<<lane;
            if (!(m&hits&enable)) continue;
            if (m&cond) {
                next=step(next,dir&m,fetch_delta);
                if (!(dir&m)) continue;
            } else if (!lane && (2&hits&enable&cond)) ++suppress;
            pred_pc=btb[lane];
            break;
        }
        if (red0) pred_pc=rw;
        else if (red1) pred_pc=rename;
        for (U lane=0; lane<2; ++lane) {
            const U m=1u<<lane;
            if (m&valid&miss) {
                next=result[lane];
                ++repairs;
                if (conditional&m) {
                    next=step(next,actual&m,repair_delta);
                    ++advanced;
                }
            }
        }
        const U expected=table.predict(pred_pc,next)|(table.predict(pred_pc+4,next)<<1);
        for(U value : {pc,rw,rename,btb[0],btb[1],red0,red1,begin,stalled,capture,enqueue,dispatch,issue,
                       service,update,uh,outcome,hits,cond,enable,valid,miss,conditional,actual,next,expected})
            std::cout << std::hex << value << ' ';
        std::cout << '\n';
        if (service) table.train(update,uh,outcome);
        for(U lane=0;lane<2;++lane) result[lane]=iq[(issue>>(4*lane))&15];
        for(U lane=0;lane<2;++lane) if ((enqueue>>lane)&1)
            iq[(dispatch>>(4*lane))&15]=packet[lane];
        for(U lane=0;lane<2;++lane) if ((capture>>lane)&1)
            packet[lane]=stalled?stall:h;
        if(begin) stall=h;
        h=next;
        dir=expected;
    }
    if (directed) {
        std::cerr<<"p="<<p<<" fetch updates differing from raw="<<fetch_delta
                 <<" repair updates differing from raw="<<repair_delta<<"\n";
        assert(!p || (fetch_delta && repair_delta));
        return 0;
    }
    assert(suppress>0 && repairs>0 && advanced>0);
    std::cerr<<"p="<<p<<" discarded conditional lane 1="<<suppress
             <<" repair requests="<<repairs<<" conditional repairs="<<advanced<<"\n";
}
