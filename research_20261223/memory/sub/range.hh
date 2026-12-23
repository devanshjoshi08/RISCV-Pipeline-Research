#pragma once
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <vector>
#include <cstdlib>
namespace watch {
struct Stage {std::uint32_t exec,done,issue,start,accept,respond,receipt,deliver,use,child,source,own,leader;};
struct Range {
    std::uint64_t addr=0;
    std::uint32_t version=0,stores=0;
    std::uint8_t bytes=0,kind=0;
    bool valid()const{return bytes&&((addr&63)+bytes<=64);}
    bool includes(const Range&r)const{return valid()&&r.valid()&&addr<=r.addr&&addr+bytes>=r.addr+r.bytes;}
    bool same(const Range&r,int n)const{
        auto block=addr&~std::uint64_t(n-1);
        return valid()&&r.valid()&&block<=r.addr&&addr+bytes<=block+n&&r.addr+r.bytes<=block+n;
    }
};
struct Payload{std::uint32_t id;std::uint8_t bytes[64];};
inline std::vector<Range> ranges(){
    const char*name=std::getenv("WATCH_WIDTH");
    if(!name)return {};
    auto*f=std::fopen(name,"rb");assert(f);
    std::vector<Range> out(1008192);
    assert(std::fread(out.data(),sizeof(Range),out.size(),f)==out.size());
    assert(std::fclose(f)==0);return out;
}
}
