#pragma once
#include <cstdint>
struct Example{
    uint64_t pc,cmp,x,y;
    uint32_t n;
    int age_x,age_y;
    uint16_t gap;
    uint8_t base,taken,conf,reg_x,reg_y,flags;
};
static_assert(sizeof(Example)==56);
