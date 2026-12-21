// Test each independent state component over its entire domain and all input bits.
// No use of the upstream predictor or a trace.
#include "replay.hpp"
#include <cassert>
#include <cstdio>
#include <initializer_list>

static uint64_t folded(unsigned history, unsigned size, unsigned block) {
    uint64_t out=0;
    for(unsigned i=0; i<size; i+=block) {
        for(unsigned j=0; j<block && i+j<size; ++j)
            if ((history>>(i+j))&1) out ^= uint64_t(1) << (i%13+j);
        out ^= out>>13;
    }
    return out;
}
int main(){
    unsigned cases=0;
    for(uint64_t pc : {0ULL, 4ULL, 0x1234567812345678ULL, 0xffffffffffffffffULL}) {
        const uint64_t key=(pc*32) ^ pc ^ (pc/4096) ^ (pc/524288) ^ (pc/(1ULL<<44));
        for (unsigned x=0; x<65536; ++x) {
            unsigned t=x%8192;
            const std::array<uint64_t,4> want{key^folded(x,16,8),key,key^x,key^folded(t,13,4)};
            for(unsigned b=0; b<8; ++b) {
                bool y=b&1, f=b&2, vote=b&4;
                OrderedHistory h{uint16_t(x),uint16_t(x),uint16_t(t)};
                auto a=h.addresses(pc,y,f,vote);
                assert(want==a);
                assert(h.filtered==(key%7 ? x : ((x<<1)|y)%65536));
                assert(h.iterations==(!f ? x : y ? 0u : (x+1)%65536));
                assert(h.votes==((t<<1)|vote)%8192);
                // Low 12 bits of votes/iterations suffice for physical addresses.
                OrderedHistory shortH{uint16_t(x),uint16_t(x%4096),uint16_t(t%4096)};
                auto v=shortH.addresses(pc,y,f,vote);
                for(int i=0;i<4;i++) assert(!((a[i]^v[i]) & (i<2?8191:4095)));
                assert(shortH.iterations%4096==h.iterations%4096);
                assert(shortH.votes%4096==h.votes%4096);
                ++cases;
            }
        }
    }
    std::printf("checked %u state/input cases\n",cases);
}
