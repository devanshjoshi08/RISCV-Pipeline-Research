#pragma once
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cassert>
namespace steer {
struct Event{
    uint64_t pc;
    uint32_t id,fetch,done,trained;
    uint8_t y,p,forced,bank,warm,issued,first,alt;
};
static_assert(sizeof(Event)==32);
struct State{
    std::vector<Event> t[2];
    unsigned n=0,fetched=0,warm=0,warm_cond=0,lastcycle=0,stop=0,late=0;
    unsigned dp=0,ds=0,warm_miss=0,obs=0,flipped=0;
    int prefix,suffix,mode;
    uint64_t warm_hash=0,issue_hash=0;
    State(){
        prefix=std::atoi(std::getenv("PRE"));suffix=std::atoi(std::getenv("POST"));mode=std::atoi(std::getenv("STEER"));
        assert(prefix>=0&&prefix<=1&&suffix>=0&&suffix<=1&&mode>=0&&mode<=2);
        for(int i:{0,1}){
            auto*f=std::fopen(std::getenv(i?"TAPE_B":"TAPE_A"),"rb");assert(f);
            Event e;
            while(std::fread(&e,sizeof(e),1,f))t[i].push_back(e);
            assert(!t[i].empty()&&std::feof(f)&&std::fclose(f)==0);
        }
    }
    bool record(unsigned id,uint64_t pc,bool cond,bool y,bool forced,bool fallback,bool fast,unsigned cycle){
        assert(id==fetched++);
        if(fast){warm++;lastcycle=cycle;warm_hash=(warm_hash^(uint64_t(id)<<32)^cycle)*0x9e3779b97f4a7c15ULL;}
        else assert(id>=500000);
        if(!cond)return fallback;
        if(fast)warm_cond++;
        int which=id<500000?prefix:suffix;
        unsigned k=n++;
        if(k>=t[which].size()){assert(id>=1500000);late++;return fallback;}
        auto&z=t[which][k];
        assert(z.id==id&&z.pc==pc&&z.y==y&&z.forced==forced&&(z.p||forced)==z.issued);
        if(id<500000){
            auto&u=t[1-which].at(k);
            assert(z.id==u.id&&pc==u.pc&&u.y==y&&u.forced==forced);
            dp+=z.issued!=u.issued;
        }else if(id<1500000)issue_hash=(issue_hash^((uint64_t(id)<<1)|z.issued))*0x9e3779b97f4a7c15ULL;
        return z.issued;
    }
    bool group(unsigned id,bool fast,bool cond,bool y,bool issued,bool hit,bool original){
        if(!fast||!cond)return original;
        assert(original==(y&&issued&&hit));
        bool replacement=original;
        warm_miss+=(y!=issued);
        if(id<500000){
            const auto&other=t[1-prefix].at(n-1);
            bool alternate=y&&hit&&other.issued;
            ds+=original!=alternate;
            if(mode==1)replacement=alternate;
        }
        if(mode==2)replacement=y;
        flipped+=original!=replacement;
        stop+=replacement;obs+=original;
        return replacement;
    }
    ~State(){
        auto*f=std::fopen(std::getenv("METRICS"),"w");assert(f);
        std::fprintf(f,"%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%llx,%llx\n",n,fetched,warm,warm_cond,lastcycle,stop,late,dp,ds,warm_miss,obs,flipped,
        static_cast<unsigned long long>(warm_hash),static_cast<unsigned long long>(issue_hash));
        assert(std::fclose(f)==0);
    }
};
inline State&state(){static State s;return s;}
}
