// Enumerate every 30-bit encoded state and both inputs of the actual C++ update.
#include "../e23/phase.hpp"
#include <cstdio>
#include <cstdlib>

using U=std::uint32_t;
constexpr U pattern[] = {0u, 0x15555555u, 0x2aaaaaaau, 0x3fffffffu};
constexpr U suffix=0x003fffffu, low=0x1fffffffu, marker=0x20000000u;
[[noreturn]] static void fail(const char* test,U h,U y) {
    std::fprintf(stderr, "%s failed for h=0x%08x, y=%u\n",test,h,y);
    std::exit(1);
}
int main() {
    const Phase phase(30,22,2,1);
    unsigned long long raw=0, short_states=0, long_states=0;
    for(U h=0; h<(1u<<30); ++h) {
        const U t=pattern[h&3u];
        const bool matched=(h&suffix)==(t&suffix);
        const bool rich=matched && (h&marker)==(t&marker);
        const U recent=rich ? (t&low) : (h&low);
        if (!matched) ++raw;
        else if (rich) ++long_states;
        else ++short_states;
        if (phase.decode(h)!=recent || phase.repeat(h)!=matched || phase.full(h)!=rich)
            fail("state interpretation",h,0);
        for (U y=0; y<=1; ++y) {
            const U truth=(recent<<1)|y;
            const U next=phase.next(h,y);
            const U nt=pattern[truth&3u];
            if (phase.decode(next)!=(truth&low)) fail("recent 29",h,y);
            if (phase.full(next)!=(truth==nt)) fail("full marker",h,y);
            if ((truth&suffix)!=(nt&suffix)) {
                if (next!=truth) fail("exact raw exit",h,y);
            } else if (truth!=nt) {
                if ((next&low)!=(truth&low) || (next&marker)==(nt&marker))
                    fail("short marker",h,y);
            } else {
                // Represent age by elapsed events, independently of the countdown.
                const U age=127u-(((h^t)>>22)&127u);
                const U due=rich ? (age==127u ? 127u : age+1u) : 0u;
                if ((next^nt)!=((127u-due)<<22)) fail("elapsed phase",h,y);
            }
        }
    }
    if (raw!=1073740800ull || short_states!=512ull || long_states!=512ull)
        fail("state population",0,0);
    std::printf("PASS raw=%llu short=%llu full=%llu states=%llu transitions=%llu\n",
        raw,short_states,long_states,raw+short_states+long_states,
        2*(raw+short_states+long_states));
}
