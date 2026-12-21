// Experimental single-period placement of the 127 collisions per phase.
// W=30, 21 literal bits. Keeps raw words for all 22 <= L < 30.
#pragma once
#include <cassert>
#include <cstdint>
struct OneShot {
    using U = std::uint32_t;
    static constexpr U width = 30, cap = 157;
    static constexpr U top = 1u << 29, flag = 1u << 21, field = 127u << 22;
    static constexpr U mask = (top<<1)-1;
    const U p;
    U copies = 0;
    explicit OneShot(U period) : p(period) {
        assert(p >= 1 && p <= 21);
        for (U i = 0; i < width; i += p) copies |= U(1) << i;
    }
    U pattern(U h) const { return (copies * (h & ((1u << p)-1))) & mask; }
    static bool occupied(U delta) {
        return (delta & ~field) == flag && (delta & field);
    }
    U decode(U h) const {
        const U r = pattern(h);
        return (occupied(h ^ r) ? r : h) & (top-1);
    }
    U length(U h) const {
        const U d = h ^ pattern(h);
        if (occupied(d)) return cap - ((d & field) >> 22);
        return d ? U(__builtin_ctz(d)) : cap;
    }
    U next(U h, bool y) const {
        const U r = pattern(h), d = h ^ r;
        const bool active = occupied(d);
        const U raw = (((active ? r : h) << 1) | U(y)) & mask;
        const U s = pattern(raw), e = raw ^ s;
        if (e) return occupied(e) ? raw ^ top : raw;
        const U remain = !d ? 0 : active ? ((d & field) >> 22) - 1 : 127;
        return remain ? s ^ flag ^ (remain << 22) : s;
    }
};
