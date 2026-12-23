#pragma once
#include <cstdint>
struct Event {
    uint64_t addr;
    uint32_t parents[10];
    uint8_t count,kind,latency,miss;
    uint8_t fast,center,line2,data;
};
static_assert(sizeof(Event)==56);
// fast is nonzero solely on the branch. 1 signals presence, 2 means t<=a,
// 4 means t<=b, and 8 marks a predicted not-taken branch. The independent
// data comparison is initiated on decode of the pair regardless of its result.
