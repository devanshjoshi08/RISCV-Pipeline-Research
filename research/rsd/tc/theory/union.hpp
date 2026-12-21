// History state for a union of periods, saturating policy only.
// Mask bit p requests period p. Newest input is the least significant bit.
// Precondition: 1 <= p <= k < w <= 31 and k >= p+q-gcd(p,q) for each pair.
// This is an experimental software implementation, not the original E23.
#pragma once
#include <array>
#include <cassert>
#include <cstdint>
#include <numeric>

struct PhaseUnion {
    using U = std::uint32_t;
    const U w, k, periods, mask, low, high, age_mask, cap;
private:
    struct Template { U p, bits, checks, copies; };
    std::array<Template, 30> kinds{};
    U n = 0;
    static U ones(U s) { assert(s <= 31); return (U(1) << s) - 1; }
    // Unique template if there is a match. Otherwise the high sentinel.
    U find(U h) const {
        for (U i = 0; i < n; ++i) {
            const auto &a = kinds[i];
            if (((h ^ (h >> a.p)) & a.checks) == 0)
                return ((h & a.bits) * a.copies) & mask;
        }
        return U(1) << 31;
    }
    bool rich(U h, U r) const { return r <= mask && !((h ^ r) & high); }
public:
    PhaseUnion(U width, U suffix, U pm)
        : w(width), k(suffix), periods(pm), mask(ones(w)), low(mask >> 1),
          high(mask ^ low), age_mask(low >> k), cap(w + age_mask) {
        assert(1 <= k && k < w && w <= 31 && pm && !(pm & 1) && (pm >> (k + 1)) == 0);
        for (U p = 1; p <= k; ++p) if ((pm >> p) & 1) {
            bool subsumed = false;
            for (U q = p + 1; q <= k; ++q) if ((pm >> q) & 1) {
                assert(p + q - std::gcd(p, q) <= k);
                if (q % p == 0) subsumed = true;
            }
            if (subsumed) continue;
            U copies = 0;
            for (U j = 0; j < w; j += p) copies |= U(1) << j;
            kinds[n++] = {p, ones(p), ones(k - p), copies};
        }
    }
    bool repeat(U h) const { return find(h) <= mask; }
    bool full(U h) const { return rich(h, find(h)); }
    U decode(U h) const {
        const U r = find(h);
        return (rich(h, r) ? r : h) & low;
    }
    // Returns min(cap,L_p), where L_p is length of longest suffix with period p.
    U length(U h, U p) const {
        assert(p && p <= k && ((periods >> p) & 1));
        U r = find(h);
        const bool extended = rich(h, r);
        U u = (extended ? r : h) & low;
        U failures = (u ^ (u << p)) & (low ^ ones(p));
        if (failures) return U(__builtin_ctz(failures));
        if (!extended) return w - 1;
        return cap - (((h ^ r) >> k) & age_mask);
    }
    U next(U h, bool y) const {
        const U r = find(h);
        const bool extended = rich(h, r);
        const U t = (((extended ? r : h) << 1) | U(y)) & mask;
        const U s = find(t);
        if (s > mask) return t;
        if (s != t) return (t & low) | ((~s) & high);
        const U a = ((h ^ r) >> k) & age_mask;
        return s ^ ((extended ? a - U(a != 0) : age_mask) << k);
    }
};
