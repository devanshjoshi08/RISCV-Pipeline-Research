#pragma once
#include <cstdint>
#include <array>
// Ordered, read-before-advance. State widths MODHIST=16, IMLI=16, THIST=13.
struct OrderedHistory {
    uint16_t filtered=0, iterations=0, votes=0;
    std::array<uint64_t,4> addresses(uint64_t pc, bool taken, bool forward, bool tage) {
        uint64_t h = pc ^ (pc << 5) ^ (pc >> 12) ^ (pc >> 19) ^ (pc >> 44);
        std::array<uint64_t,4> a{
            h ^ filtered ^ (filtered >> 13), h, h ^ iterations, h ^ votes
        };
        if (h%7==0) filtered = uint16_t(2*filtered + taken);
        if (forward) iterations = taken ? 0 : uint16_t(iterations+1);
        votes = (2*votes + tage) & 8191;
        return a;
    }
};
