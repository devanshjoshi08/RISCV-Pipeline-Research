#pragma once
#include "../leverage/cone.hpp"
#include <unordered_map>
#include <deque>
struct Token {I load=0,gain=0;};
using Labels=std::array<Token,3>;
std::vector<Labels> tokens(1);
enum Policy {Terminal,Oldest,Longest,Plain,Merge,Quant,Perfect,Count};
using Choices=std::array<I,Count>;
struct Note {I ready;U pc;Choices labels;};
std::deque<Note> studying;
std::unordered_map<U,Choices> lastmiss;
static I service(I n){return v[n].e.ex()-v[n].e.issue();}
static Labels label(I n){
    auto &r=v[n];
    auto &e=r.e;
    Labels out{};
    I src=latest(n);
    // Score the latest input's token, with and without shared dynamic identity.
    for(I k=0;k<3;k++){
        Token t=tokens[src][k];
        I other=e.fetch()+10;
        bool skipped=false;
        for(I s:r.src){
            auto u=tokens[s][k];
            bool share=k&&t.load&&u.load==t.load;
            bool primary=!skipped&&s==src;
            skipped|=primary;
            I t0=v[s].e.ex();
            if(primary||share)t0-=u.gain;
            other=std::max(other,t0);
        }
        assert(e.avail()>=other);
        t.gain=e.avail()-other;
        if(e.load()&&service(n)>4&&service(n)-4>=t.gain)t={n,service(n)-4};
        if(k==2)t.gain=std::min(252u,t.gain&~3u);
        if(!t.gain)t.load=0;
        out[k]=t;
    }
    return out;
}
