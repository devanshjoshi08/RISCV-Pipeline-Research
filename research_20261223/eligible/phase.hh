#pragma once
#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <cstdint>
namespace phase {
struct Event{
    uint64_t pc,target,btb;
    uint32_t id,fetch,done,service;
    uint8_t y,issued,forced,pre,action,warm,hbank,raw;
};
static_assert(sizeof(Event)==48);
struct Replay {
    FILE*tape=std::fopen(std::getenv("PH_INPUT"),"rb");
    unsigned total=0,fallback=0;
    bool next(uint64_t id,uint64_t ip,bool y,uint64_t target,uint64_t btb,bool forced,bool issued){
        Event e;assert(tape);
        if(std::fread(&e,1,sizeof(e),tape)!=sizeof(e)){
            assert(std::feof(tape)&&id>=3500000);fallback++;return issued;
        }
        assert(e.id==id&&e.pc==ip&&e.y==y&&e.forced==forced&&e.btb==btb&&e.target==target);
        total++;
        return e.issued;
    }
    ~Replay(){
        std::fclose(tape);FILE*out=std::fopen(std::getenv("PH_OUTPUT"),"w");assert(out);
        std::fprintf(out,"%u,%u\n",total,fallback);std::fclose(out);
    }
};
inline Replay& instance(){static Replay q;return q;}
}
