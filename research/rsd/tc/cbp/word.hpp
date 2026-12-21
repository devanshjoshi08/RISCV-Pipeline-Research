#pragma once
#include <cstdint>
#include <algorithm>
#include <cassert>
#include <cstdlib>
static unsigned selected() {
    const char *p=std::getenv("HISTORY");
    assert(p);
    unsigned v=std::stoul(p);
    assert(v<4);
    return v;
}
static uint64_t tc_step(uint64_t h,bool y,unsigned mode){
    constexpr uint64_t mask=(1ull<<40)-1, lower=mask>>1, high=mask^lower;
    auto template_of=[](uint64_t a){return (a&3)*0x5555555555ull;};
    auto matches=[&](uint64_t a){return ((a^template_of(a))&0xffffffff)==0;};
    if(!mode)return h*2+y;
    if(mode==3)return ((h&0x7fffffff)<<1)|y|((y==(h&1)?std::min<uint64_t>(255,(h>>32)+1):0)<<32);
    const auto prev=template_of(h);
    const bool full=matches(h) && !((h^prev)&high);
    const uint64_t t=(((full?prev:h)<<1)|y)&mask;
    if(!matches(t))return t;
    const uint64_t pattern=template_of(t);
    if(t!=pattern)return (t&lower)|((~pattern)&high);
    uint64_t left=((h^prev)>>32)&127;
    left=mode==2 ? 0u : !full ? 127u : left ? left-1 : 0;
    return pattern^(left<<32);
}
