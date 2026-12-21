// Structural diagnostics only. The synthetic ring is seeded directly.
#include "lib/sim_common_structs.h"
#include "cbp2016_tage_sc_l.h"
#include <set>
static unsigned expected_literal(unsigned n) {
    return n<32?0:159-std::min(n,63u);
}
static unsigned expected_quantized(unsigned n) {
    unsigned b=0;
    for (unsigned i=0;i<8;++i) if (n>=33+4*i) b+=1u<<i;
    return b;
}
int main() {
    auto& predictor=cbp2016_tage_sc_l;
    auto& h=predictor.active_hist;
    std::set<unsigned> masks,rows11,rows12,tags;
    unsigned trials=0;
    for (unsigned seed : {0u,1u,0x555u,0xea1u,0xfffu})
    for (unsigned n=12;n<=64;++n)
    for (int end : {0,-4093,-4096,-8193}) {
        uint64_t x=0;
        for (unsigned j=0;j<64;++j)
            x|=uint64_t(((seed>>(j%12))&1)^(j==n))<<j;
        unsigned byte=TC_READOUT==1?expected_literal(n):TC_READOUT==2?expected_quantized(n):0;
        masks.insert(byte);
        const uint64_t delta=uint64_t(byte)<<24;
        unsigned di=tap37::direct(delta,10);
        unsigned dt=tap37::direct(delta,8)^(tap37::direct(delta,7)<<1);
        rows11.insert(di); rows12.insert(di^dt); tags.insert(dt);
        h.ghist.fill(0);
        h.ptghist=end+64;
        h.phist=(seed*1021u+n)&((1u<<PHISTWIDTH)-1);
        for (int k=1;k<=NHIST;++k) {
            h.ch_i[k].comp=0; h.ch_t[0][k].comp=0; h.ch_t[1][k].comp=0;
        }
        for (int j=63;j>=0;--j) {
            --h.ptghist;
            h.ghist[h.ptghist&(HISTBUFFERLENGTH-1)]=(x>>j)&1;
            for (int k=1;k<=NHIST;++k) {
                h.ch_i[k].update(h.ghist,h.ptghist);
                h.ch_t[0][k].update(h.ghist,h.ptghist);
                h.ch_t[1][k].update(h.ghist,h.ptghist);
            }
        }
        assert(tap37::word(h)==(x&((uint64_t(1)<<tap37::width)-1)));
        assert(tap37::mask(tap37::word(h))==byte);
        uint64_t pc=0xf012345674ull+((seed+n)*4);
        auto saved=h;
        h.ghist.fill(0); // Recover from the saved copy with different live data.
        predictor.Tagepred(pc,saved,false);
        unsigned hi=(pc^(saved.phist&((uint64_t(1)<<m[BORN])-1)))%NBANKHIGH;
        unsigned lo=(pc^(saved.phist&((1u<<m[1])-1)))%NBANKLOW;
        for (int k=1;k<=NHIST;k+=2) {
            unsigned idx=predictor.gindex(pc,k,saved.phist,saved.ch_i);
            unsigned tag=predictor.gtag(pc,k,saved.ch_t[0],saved.ch_t[1]);
            if (k==11) {idx^=di;tag^=dt;}
            for (int j=k;j<=k+1;++j) {
                unsigned ideal=idx^((j==k)?0:(tag & ((1u<<LOGG)-1)));
                if (NOSKIP[j]) {
                    if (j<BORN) {ideal+=lo<<LOGG; lo=(lo+1)%NBANKLOW;}
                    else {ideal+=hi<<LOGG; hi=(hi+1)%NBANKHIGH;}
                }
                assert(unsigned(predictor.GI[j])==ideal && predictor.GTAG[j]==tag);
            }
        }
        // Existing folded checkpoint fields suffice for lookup-only replay.
        // This does not modify the scored implementation or the live recurrences.
        for (unsigned k: {11u,12u}) {
            saved.ch_i[k].comp^=di;
            saved.ch_t[0][k].comp^=tap37::direct(delta,8);
            saved.ch_t[1][k].comp^=tap37::direct(delta,7);
        }
        unsigned compact=predictor.gindex(pc,11,saved.phist,saved.ch_i);
        unsigned paired=predictor.gtag(pc,11,saved.ch_t[0],saved.ch_t[1]);
        assert(compact==(unsigned(predictor.GI[11])&1023));
        assert((compact^paired)==(unsigned(predictor.GI[12])&1023));
        assert(paired==predictor.GTAG[11] && paired==predictor.GTAG[12]);
        ++trials;
    }
    assert(masks.size()==(TC_READOUT==1?33:TC_READOUT==2?9:1));
    std::cout<<"PASS mode="<<TC_READOUT<<" trials="<<trials<<" masks="<<masks.size()
             <<" row11="<<rows11.size()<<" row12="<<rows12.size()<<" tag="<<tags.size()<<"\n";
}
