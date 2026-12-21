// Static variants. The caller passes only native TAGE mixed stream bits.
#include <algorithm>
#include <cstdint>
#include <cassert>
#include <iostream>

namespace tap37 {
static_assert(TC_READOUT>=0 && TC_READOUT<=2);
constexpr unsigned mode=TC_READOUT;
constexpr unsigned width=mode==2?61:63;
static_assert(HISTBUFFERLENGTH>=63 && !(HISTBUFFERLENGTH&(HISTBUFFERLENGTH-1)));
static_assert(MAXHIST>=63 && LOGG==10 && TBITS==8 && BORN==13);
struct Stats {
    uint64_t calls=0, changes=0, index11=0, index12=0, tag=0;
    void sample(unsigned delta,unsigned i,unsigned t) {
        ++calls;
        changes+=delta!=0;
        index11+=i!=0;
        index12+=(i^t)!=0;
        tag+=t!=0;
    }
    void print() const {
        std::cerr<<" "<<calls<<" "<<changes<<" "<<index11<<" "<<index12<<" "<<tag;
    }
};
static Stats current,saved;
static uint64_t word(const cbp_hist_t& h) {
    uint64_t bits=0;
    for (unsigned j=0;j<width;++j)
        bits|=uint64_t(h.ghist[(unsigned(h.ptghist)+j)&(HISTBUFFERLENGTH-1)])<<j;
    return bits;
}
// An independent rescan for every query, including the saved-history one.
static unsigned reference_mask(uint64_t x) {
    unsigned n=12;
    while (n<width && ((x>>n)&1)==((x>>(n-12))&1)) ++n;
    if (!mode) return 0;
    if (mode==1) return n<32?0:159-n;
    return n<=32?0:(1u<<(1+(n-33)/4))-1;
}
static unsigned mask(uint64_t x) {
    if (!mode) return 0;
    const uint64_t errors=(x^(x<<12))&(((uint64_t(1)<<width)-1)^4095);
    if (mode==1) {
        unsigned first=errors?__builtin_ctzll(errors):63;
        return first<32?0:159-first;
    }
    unsigned byte=0;
    for (unsigned i=0;i<8;++i)
        if (!(errors & ((uint64_t(1)<<(33+4*i))-1))) byte|=1u<<i;
    return byte;
}
static unsigned fold(uint64_t v,unsigned bits) {
    unsigned acc=0;
    for (;v;v>>=bits) acc^=unsigned(v)&((1u<<bits)-1);
    return acc;
}
// This deliberately folds bit by bit instead of combining chunks.
static unsigned direct(uint64_t x,unsigned bits) {
    unsigned code=0;
    for (unsigned j=0;j<37;++j) code^=unsigned((x>>j)&1)<<(j%bits);
    return code;
}
static void finish() {
    std::cerr<<"TC_TAPS";
    for (int i=1;i<=NHIST;++i) if (NOSKIP[i]) std::cerr<<" "<<i<<"="<<m[i];
    std::cerr<<"\nTC_G "<<Gm[0]<<" "<<Gm[1]<<" "<<Gm[2]<<"\nTC_COUNTS "<<mode;
    current.print(); saved.print(); std::cerr<<"\n";
}
} // namespace tap37
