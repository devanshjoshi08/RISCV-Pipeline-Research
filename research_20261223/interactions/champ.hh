#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
#include <lzma.h>
using U = uint64_t;
using I = int64_t;
struct Inst {
    U ip;
    uint8_t br, tk, dst[2], src[4];
    U wr[2], rd[4];
    bool has(uint8_t r, bool dest=false) const {
        const uint8_t* b=dest?dst:src;
        auto end=b+(dest?2:4);
        return std::find(b,end,r)!=end;
    }
    int brtype() const {
        if(!br) return -1;
        bool sp = has(6,true) || has(6), rip=has(26), other=false;
        for(auto v:src) if(v && v!=6 && v!=26) other=true;
        if(!has(26,true)) return 0;
        if(rip && !sp && other) return 1;
        if(sp && !rip) return 2;
        return other?2:0;
    }
};
static_assert(sizeof(Inst)==64);
inline std::vector<Inst> read_records(const char *file, size_t count) {
    std::ifstream f(file,std::ios::binary | std::ios::ate);
    assert(f);
    size_t bytes=f.tellg();
    std::vector<uint8_t> compressed(bytes);
    f.seekg(0);
    f.read((char*)compressed.data(), bytes); assert(f);
    std::vector<Inst> out(count);
    lzma_stream z=LZMA_STREAM_INIT;
    auto res=lzma_stream_decoder(&z,UINT64_MAX,0); assert(res==LZMA_OK);
    z.next_in=compressed.data(); z.avail_in=compressed.size();
    z.next_out=(uint8_t*)out.data(); z.avail_out=count*sizeof(Inst);
    res=lzma_code(&z,LZMA_RUN);
    if((res!=LZMA_OK && res!=LZMA_STREAM_END) || z.avail_out){
        std::cerr<<"Failed to decode "<<file<<" "<<res<<" remaining "<<z.avail_out<<std::endl; exit(1);
    }
    lzma_end(&z);
    for(auto& i:out) assert(i.br<=1 && i.tk<=1 && i.ip);
    return out;
}
template<int sets,int ways>
struct Cache {
    static_assert((sets & (sets-1))==0);
    std::vector<std::array<U,ways>> table;
    Cache(): table(sets) {for(auto &s:table) s.fill(~0ULL);}
    bool hit(U line) const {
        const auto &s=table[line&(sets-1)];
        return std::find(s.begin(),s.end(),line)!=s.end();
    }
    bool access(U line){
        auto &s=table[line&(sets-1)];
        int i=0; while(i<ways && s[i]!=line) ++i;
        bool found=i<ways;
        if(!found) --i;
        while(i>0) {s[i]=s[i-1]; --i;} s[0]=line;
        return found;
    }
};
