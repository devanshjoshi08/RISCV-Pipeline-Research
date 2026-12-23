#pragma once
#include <initializer_list>
#include "panel_hooks.h"
namespace throttle {
using U=uint64_t;
inline U mode=std::strtoull(std::getenv("SHORT_FORM"),nullptr,10);
struct Tag {U seq,macro;};
inline Tag ages[4096]{};
inline U writer=0,site=0,cycle=0;
inline U draws=0,gates=0,eligible=0,skips=0,first=0,cursor=0,when=0,pc=0,first_draw=0,other=0;
inline bool measuring(){return panel::ordinal>=400000;}
inline void fetched(U seq){ages[seq%4096]={seq,panel::ordinal};}
inline void enter(U seq,U branch_pc,U now){
    auto t=ages[seq%4096];
    if(writer||seq!=t.seq||!t.macro)std::abort();
    writer=t.macro;site=branch_pc;cycle=now;
}
inline void leave(){writer=0;}
inline void draw(){
    if(measuring()){draws++;other+=!writer;}
}
inline bool consume(bool alloc){
    if(!writer)std::abort();
    if(!measuring())return true;
    gates++;
    if(alloc)return true;
    eligible++;
    if(!first){first=writer;cursor=panel::ordinal;when=cycle;pc=site;first_draw=draws;}
    if(mode==2||(mode==1&&!skips)){skips++;return false;}
    return true;
}
inline void report(){
    if(!first||writer||eligible>gates||skips>eligible||draws+skips<gates)std::abort();
    std::printf("\nTHROTTLE");
    for(U n:{draws,gates,eligible,skips,first,cursor,when,pc,first_draw,other})std::printf(" %llu",(unsigned long long)n);
    std::puts("");
}
}
