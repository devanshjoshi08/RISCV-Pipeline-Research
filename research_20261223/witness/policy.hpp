#pragma once
#include "sketch.hpp"
#include <memory>
#include <fstream>
namespace gate {
using namespace tiny;
inline std::unique_ptr<Map> policy;
inline U mask=0;
inline long attempts=0,probes=0,denials=0,affected=0;
inline bool active=false;
inline I first=0;
inline void setup(unsigned skip){
    first=skip;
    int which=std::atoi(std::getenv("GATE"));
    assert(which>=0&&which<N);
    policy=std::make_unique<Map>(which);
}
inline void step(const Event&e,bool a){
    mask=policy->access(e);
    active=e.n>=first;
    if(active&&a)attempts++,affected+=mask!=0;
}
inline bool allow(int i){
    assert(i>=1&&i<=36);
    bool blocked=(mask>>i)&1;
    if(active){probes++;denials+=blocked;}
    return !blocked;
}
inline void finish(){
    std::ofstream f(std::getenv("GATE_LOG"));
    auto&q=*policy;
    f<<q.m.name<<','<<q.m.bits()<<','<<attempts<<','<<probes<<','<<denials<<','<<affected<<','<<q.count<<','<<q.hits<<','<<q.trained<<','<<q.evict<<'\n';
    assert(f.good());
}
}
