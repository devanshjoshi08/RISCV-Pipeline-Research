// Independent stream oracle for the fixed-width periodic history game.
// Build with assertions enabled. Input words in traces are newest first.
#ifdef NDEBUG
#error Assertions are part of this test
#endif
#include "union.hpp"
#include "../../e23/phase.hpp"
#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

using U = std::uint32_t;
using Count = unsigned long long;
using Word = std::vector<unsigned char>;
static U ones(U n) { return (U(1) << n) - 1; }
static U pack(const Word &x, U n) {
    U v = 0;
    for (U i = n; i > 0; --i) v = v * 2 + x[i - 1];
    return v;
}
static U length(const Word &x, U p) {
    U i = p;
    while (i < x.size() && x[i] == x[i - p]) ++i;
    return i;
}
struct Oracle {
    const U w, k, cap, high, low, raw_mask, pm;
    const PhaseUnion impl;
    std::vector<U> pp;
    std::vector<int> template_p;
    Count words = 0, matched = 0;
    Oracle(U w, U k, U pm) :
        w(w), k(k), cap(w - 1 + (U(1) << (w - 1 - k))),
        high(1u << (w - 1)), low(high - 1), raw_mask(ones(w)), pm(pm),
        impl(w,k,pm), template_p(1u << k, 0) {
        assert(cap == impl.cap);
        for (U p = 1; p <= k; ++p) if ((pm >> p) & 1) {
            pp.push_back(p);
            for (U s = 0; s <= ones(p); ++s) {
                auto x = copies(s,p);
                auto &q = template_p[pack(x, k)];
                if (q) assert(x == copies(pack(x,U(q)),U(q)));
                q = int(p);
            }
        }
    }
    Word copies(U seed, U p) const {
        Word x(cap);
        for (U i = 0; i < cap; ++i) x[i] = (seed >> (i % p)) & 1;
        return x;
    }
    // Specified code from an uncompressed bit stream, independent of next().
    U encode(const Word &x) const {
        U raw = pack(x,w), best = 0, which = 0;
        for (U p : pp) {
            U ell = length(x,p);
            if (ell > best) best = ell, which = p;
        }
        if (best < k) return raw;
        if (best < w) return (raw & low) + (x[(w - 1) % which] ? 0 : high);
        return raw ^ ((cap - best) << k);
    }
    // Every matching code is reached by a concrete witness. Verify both
    // successors directly on the streams, without assuming any age recurrence.
    void witness(U expected_literal, const Word &x, std::vector<bool> &seen) {
        U h = encode(x);
        assert((h & ones(k)) == expected_literal);
        assert(!seen[h >> k]);
        seen[h >> k] = true;
        ++matched;
        assert(impl.decode(h) == pack(x,w-1));
        assert(impl.repeat(h));
        bool rich = false;
        for (U p : pp) {
            U l = length(x,p);
            assert(impl.length(h,p) == l);
            rich |= (l >= w);
        }
        assert(impl.full(h) == rich);
        Word t(cap);
        std::copy_n(x.begin(), cap - 1, t.begin()+1);
        for (U y : {0u,1u}) {
            t[0] = y;
            assert(impl.next(h,y) == encode(t));
        }
    }
    void verify_matches() {
        assert(encode(Word(cap,0)) == 0);
        assert(impl.next(0,0) == 0);
        for (U b = 0; b < template_p.size(); ++b) if (auto p = template_p[b]) {
            ++words;
            auto ideal = copies(b,U(p));
            std::vector<bool> seen(1u << (w-k),false);
            for (U extra = 0; extra < (1u << (w-1-k)); ++extra) {
                Word x(ideal);
                for (U i=k; i<w-1; ++i) x[i] = (extra >> (i-k)) & 1;
                if (x == ideal) continue;
                U h = encode(x);
                x[w-1] ^= 1;
                assert(encode(x) == h);
                witness(b,x,seen);
            }
            for (U l=w-1; l<=cap; ++l) {
                Word x(ideal);
                if (l < cap) x[l] ^= 1;
                witness(b,x,seen);
            }
            assert(std::all_of(seen.begin(), seen.end(), [](bool t){return t;}));
        }
        assert(matched == (words << (w - k)));
    }
    // Every nonmatching word can be treated as a raw W-bit stream. If its
    // successor matches at K, it still cannot match at K+1 (shift back one).
    // Compute that successor's forced top bit by modular indexing only.
    void verify_raw() const {
        Count ordinary = 0;
        for (U h=0; h<=raw_mask; ++h) {
            if (template_p[h & ones(k)]) continue;
            ++ordinary;
            assert(!impl.repeat(h));
            assert(impl.decode(h) == (h & low));
            if (w <= 10) {
                Word x = copies(h,w);
                for (auto p : pp) assert(impl.length(h,p) == length(x,p));
            }
            for (U y : {0u,1u}) {
                U t = (2*h+y) & raw_mask;
                if (U p = template_p[t & ones(k)]) {
                    U bit = (t >> ((w-1)%p)) & 1;
                    t = (t & low) + (bit ? 0 : high);
                }
                assert(impl.next(h,y) == t);
            }
        }
        assert(ordinary + matched == (1ull << w));
    }
};
static bool compatible(U k,U pm) {
    for (U p=1; p<=k; ++p) if ((pm>>p)&1)
        for (U q=p; q<=k; ++q) if ((pm>>q)&1)
            if (p+q-std::gcd(p,q)>k) return false;
    return true;
}
// Compare to the original C++ implementation on all small legal singletons.
// The earlier proof/ does the 30/22/2 enumeration of the original C++.
int main(int argc,char **argv) {
    bool small = argc==2 && std::string(argv[1])=="small";
    Count groups = 0, states = 0, singletons = 0;
    for (U w=2; w<=10; ++w) for (U k=1; k<w; ++k)
        for (U pm=2; pm<(1u << (k+1)); pm+=2) if (compatible(k,pm)) {
            Oracle a(w,k,pm);
            a.verify_matches();
            a.verify_raw();
            ++groups;
            states += U(1) << w;
            if (a.pp.size() == 1 && k >= 2*a.pp[0] && k+1<w) {
                Phase old(w,k,a.pp[0]);
                ++singletons;
                for (U h=0; h<(1u<<w); ++h)
                    for (bool y : {false,true}) assert(a.impl.next(h,y)==old.next(h,y));
            }
        }
    std::printf("PASS W=2..10 groups=%llu states=%llu transitions=%llu original_singletons=%llu\n",
                groups,states,2*states,singletons);
    if (small) return 0;
    for (U pm : {4u, 6u, 60u, 62u, 4096u, 4190u, 8190u}) {
        Oracle a(30,22,pm);
        a.verify_matches();
        a.verify_raw();
        std::printf("PASS W=30 K=22 mask=0x%x phases=%llu matching=%llu raw=%llu oldest_bit_losses=%llu states=%llu transitions=%llu\n",
                    pm,a.words,a.matched,(1ull<<30)-a.matched,a.words*127,1ull<<30,2ull<<30);
        std::fflush(stdout);
    }
}
