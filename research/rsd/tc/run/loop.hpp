// Compact four-way loop adjunct. Compare with CBP2016_TAGE_SC_L, pinned
// CBP2025 source's getloop / loopupdate, and E25's three-way learner.
// Speculative counters advance at valid fetch. Restore on clear or redirect
// to the prior service edge as for E27. Service may be out of program order.
#pragma once
#include <cstdint>
#include <algorithm>
struct LocalLoop {
    using U=uint32_t;
    struct Slot{
        U tag=0, trip=0, observed=0, live=0, conf=0, age=0;
        bool valid=false, body=false;
        U choose=4;
        bool ready()const{return trip>=3 && (conf==15 || conf*trip>128);}
        bool dir(U c)const{return c+1==trip?!body:body;}
    } entries[8];
    uint8_t generator=0x5b;
    static_assert(8*(12+10+10+10+4+4+1+1+3)+8==448);
    // Diagnostic counts have no effect on decisions.
    uint64_t reads=0,eligible=0,overrides=0,disagree=0,advances=0,flushes=0,allocations=0;
    static U tag(U p){U w=p>>2;return ((w>>1)^(w>>13)^(w>>25))&4095u;}
    Slot& at(U pc,U way){
        U w=pc>>2;
        return entries[4*((w^(w>>(1+3*way)))&1)+way];
    }
    Slot* find(U pc){
        for(U i=0;i<4;i++){
            Slot& s=at(pc,i);
            if(s.valid && s.tag==tag(pc))return &s;
        }
        return nullptr;
    }
    bool predict(U pc,bool base){
        reads++;
        auto s=find(pc);
        if(!s||!s->ready())return base;
        eligible++;
        if(s->choose<4)return base;
        overrides++;
        bool y=s->dir(s->live);disagree+=base!=y;
        return y;
    }
    void advance(U pc,bool y){
        auto s=find(pc);if(!s)return;
        advances++;
        s->live=(s->body!=y)?0:((s->live+1)&1023u);
    }
    void restore(){
        flushes++;
        for(auto &s:entries)s.live=s.observed;
    }
    void train(U pc,bool y,bool base){
        auto s=find(pc);
        generator=uint8_t((generator>>1)^((generator&1u)?0xb8u:0u));
        if(!s){
            if(y==base || (generator&3u))return;
            U first=(generator>>2)&3;
            for(U j=0;j<4;j++){
                Slot &q=at(pc,(first+j)&3);
                if(!q.valid || !q.age){
                    q=Slot{};q.valid=true;q.tag=tag(pc);q.age=7;q.body=!y;
                    allocations++;return;
                }
            }
            --at(pc,first).age;
            return;
        }
        bool guess=s->dir(s->observed);
        if(s->ready()){
            if(guess!=base){
                if(guess==y)s->choose=std::min(7u,s->choose+1);
                else if(s->choose)s->choose--;
            }
            if(guess!=y){*s=Slot{};return;}
            if(base!=guess || !(generator&7))s->age=std::min(s->age+1,15u);
        }
        if(s->observed==1023){*s=Slot{};return;}
        ++s->observed;
        if(s->body==y){
            if(s->trip && s->observed>=s->trip){s->trip=0;s->conf=0;s->age=1;}
            return;
        }
        if(s->observed<3){*s=Slot{};return;}
        if(s->observed==s->trip)s->conf=std::min(s->conf+1,15u);
        else {s->trip=s->observed;s->conf=0;}
        s->observed=0;
    }
};
