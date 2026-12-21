#pragma once
#include "../frontier/timing.hpp"
// Cut at the decision tick. Hold each instruction's observed delay from
// operand-ready to issue fixed. Earlier issue never implies a cache hit.
struct Node {
    I n,earliest,wait,latency; // earliest includes uncut external operands
    std::array<I,3> dep; // 1-based indices
    bool terminal;
};
struct Cone {
    I start;
    std::vector<Node> nodes;
    std::set<I> all,term;
    std::vector<I> candidate,times;
    void walk(I n){
        if(!n||v[n].e.ex()<=start)return;
        if(!all.insert(n).second)return;
        for(I p:v[n].src)walk(p);
    }
    // A vertex shared by a memory and a non-memory path can still be a terminal.
    std::set<I> walked;
    void stop(I n){
        if(!n||v[n].e.ex()<=start||!walked.insert(n).second)return;
        if(v[n].e.load()){term.insert(n);return;}
        for(I p:v[n].src)stop(p);
    }
    explicit Cone(I branch):start(v[branch].e.fetch()+4){
        walk(branch);stop(branch);
        std::vector<I> ord(all.begin(),all.end());
        for(I n:ord){
            auto &q=v[n];
            auto &e=q.e;
            I t=e.fetch()+10;
            std::array<I,3> ix{};
            for(I j=0;j<3;j++){
                I k=q.src[j];
                if(!k)continue;
                if(v[k].e.ex()<=start)t=std::max(t,v[k].e.ex());
                else {
                    auto pos=std::lower_bound(ord.begin(),ord.end(),k);
                    assert(pos!=ord.end()&&*pos==k&&k<n);
                    ix[j]=1+I(pos-ord.begin());
                }
            }
            assert(e.issue()>=e.avail()&&e.ex()>=e.issue());
            nodes.push_back({n,t,e.issue()-e.avail(),e.ex()-e.issue(),ix,bool(term.count(n))});
            if(e.load()&&e.ex()>std::max(start,e.issue())+4)candidate.push_back(n);
        }
        times.resize(1+ord.size());
        assert(!nodes.empty()&&nodes.back().n==branch);
    }
    enum Action {NATIVE,SINGLE,TERMINALS,UPSTREAM,ALLLOADS,PRIORITY};
    I saving(Action mode,I first=0,I second=0){
        I i=0;
        for(auto &q:nodes){
            auto &e=v[q.n].e;
            I t=q.earliest;
            for(I dep:q.dep)t=std::max(t,times[dep]);
            if(mode==NATIVE)assert(t==e.avail());
            bool core=e.kind()==0||e.kind()==3;
            I issue=t+q.wait;
            if(mode==PRIORITY&&core)issue=std::min(issue,std::max(start,t));
            I end=issue+q.latency;
            if(e.load()&&(mode==ALLLOADS||(mode==TERMINALS&&q.terminal)||
               (mode==UPSTREAM&&!q.terminal)||(mode==SINGLE&&(first==q.n||second==q.n))))
                end=std::min(end,std::max(start,issue)+4);
            assert(end<=e.ex() && (mode!=NATIVE||end==e.ex()));
            times[++i]=end;
        }
        return v[nodes.back().n].e.ex()-times.back();
    }
};
