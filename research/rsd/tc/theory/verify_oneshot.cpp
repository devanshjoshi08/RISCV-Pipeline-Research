#ifdef NDEBUG
#error Assertions are part of this test
#endif
#include "oneshot.hpp"
#include <algorithm>
#include <cstdio>
#include <vector>

using U = std::uint32_t;
using Count = unsigned long long;
constexpr U top = 1u << 29, mask = (top << 1) - 1;

// Enumerate the full *uncompressed* windows. Split periodic ones by
// every possible suffix length and check the independent age recurrence.
template<U p> void run() {
    const OneShot f(p);
    constexpr U kinds = 1u << p;
    std::vector<U> repeat(kinds);
    for (U b=0; b<kinds; ++b) {
        for (U i=0; i<30; ++i) repeat[b] |= ((b >> (i%p)) & 1) << i;
    }
    auto encode = [&](U x,U ell) {
        if (ell == 21) {
            const U r = repeat[x % kinds];
            if (((r ^ x) >> 22) % 128)
                return U((x % top) + (r >= top ? 0 : top));
        } else if (ell >= 30 && ell < 157) {
            U h = x ^ (1u << 21);
            for (U j=22; j<29; ++j) h ^= (((157-ell)>>(j-22)) & 1) << j;
            return h;
        }
        return x;
    };
    Count windows=0, displaced=0;
    for (U x=0; x<=mask; ++x) {
        U err = (x ^ (x << p)) & (mask - (kinds-1));
        U first = err ? U(__builtin_ctz(err)) : 30, last = err ? first : 157;
        for (U ell=first; ell<=last; ++ell) {
            ++windows;
            const U h=encode(x,ell);
            if (ell < 30 && h!=x) ++displaced;
            assert(f.length(h)==ell);
            assert(f.decode(h)==x%top);
            for (U y : {0u,1u}) {
                U target = (2*x+y) & mask;
                U age = ((x>>(p-1))&1)==y ? std::min(157u,ell+1) : p;
                assert(f.next(h,y)==encode(target,age));
            }
        }
    }
    assert(windows==(1ull<<30)+127*kinds && displaced==127*kinds);
    std::printf("PASS OneShot p=%u raw_age_pairs=%llu displaced=%llu transitions=%llu\n",
                p,windows,displaced,2*windows);
    std::fflush(stdout);
}
int main() {
    run<2>();
    run<12>();
}
