#pragma once
// Structural ceiling only. No ISA operation is inferred from the CBP class.
#include <cstdio>
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <array>
#include <vector>
#include <set>
using U=uint64_t;
using I=uint32_t;
struct Event {
    U pc,fields,addr,val,time,ready,cost;
    I reg(I i)const{return (fields>>(8*i))&255;}
    I kind()const{return reg(4);}
    I fetch()const{return time>>32;}
    I ex()const{return time;}
    I issue()const{return ready;}
    I avail()const{return ready>>32;}
    bool load()const{return (fields>>49)&1;}
    bool end()const{return (fields>>48)&1;}
};
struct Item {
    Event e;
    std::array<I,3> src;
    bool unknown;
};
static std::vector<Item> v(1);
struct Slice {
    I by;
    explicit Slice(I t):by(t){}
    bool bad=false,overflow=false;
    std::set<I> ops,memory,other;
    void visit(I n){
        if(!n||v[n].e.ex()<=by||overflow)return;
        auto &p=v[n];
        if(p.e.load()){memory.insert(n);return;}
        if(p.e.kind()!=0){other.insert(n);return;}
        if(!ops.insert(n).second)return;
        if(ops.size()>4){overflow=true;return;}
        bad|=p.unknown;
        for(auto s:p.src)visit(s);
    }
    // 0 available directly, 1 ordinary suffix only, 2 one outstanding load,
    // 3 several loads, 4 another operation, 5 too large, 6 unknown.
    int type()const{
        if(bad)return 6;
        if(overflow)return 5;
        if(!other.empty())return 4;
        if(memory.size()>1)return 3;
        if(!memory.empty())return 2;
        return int(!ops.empty());
    }
};
static inline I latest(I n){
    I best=0;
    for(auto s:v[n].src)if(v[s].e.ex()>v[best].e.ex()||(v[s].e.ex()==v[best].e.ex()&&s>best))best=s;
    return best;
}
