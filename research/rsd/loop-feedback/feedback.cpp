// Decouple eligibility of the main and loop tables. Prediction is on a
// correct-path stream. No component uses a future or same-instance outcome.
#include "../compact/tage.hpp"
#include "../compact/loop.hpp"
#include "../e23/phase.hpp"
#include "smaller.hpp"
#include <algorithm>
#include <array>
#include <cassert>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
#ifdef NDEBUG
#error Assertions required
#endif
using U=std::uint32_t;
using L=std::uint64_t;
struct Event { U pc,ord,raw,phase; bool y; };
struct Edge { U lookup,service; };
using Events=std::vector<Event>;
using Edges=std::vector<Edge>;
template<typename T> void read(std::istream& f,T& x) {
    f.read(reinterpret_cast<char*>(&x),sizeof(x));
    assert(f);
}
Events trace(const char *path) {
    std::ifstream f(path,std::ios::binary);
    assert(f);
    Events v;
    U raw=0,h=0;
    Phase code(30,22,2,1);
    while(f.peek()!=EOF){
        U p,i; std::uint8_t y;
        read(f,p); read(f,i); read(f,y);
        assert(i && (v.empty()||v.back().ord<i) && !(p&3) && p<65536 && y<2);
        assert(code.decode(h)==(raw&code.low));
        v.push_back({p,i,raw,h,bool(y)});
        h=code.next(h,y);
        raw=((raw<<1)|y)&code.mask;
    }
    assert(f.eof() && !v.empty());
    return v;
}

Edges observed(const char *path,U n) {
    std::ifstream f(path,std::ios::binary);
    assert(f);
    Edges edges(n);
    for(U i=0;i<n;++i){
        auto &e=edges[i];
        read(f,e.lookup);read(f,e.service);
        assert(e.lookup<e.service && (!i||edges[i-1].lookup<=e.lookup));
    }
    assert(f.peek()==EOF);
    return edges;
}

struct Prediction {
    bool smallR,smallP;
    std::int8_t vote;
    U pendingSite;
};
struct Delay {
    std::string id;
    bool forward;
    std::vector<Prediction> v;
    U raw=0,phase=0,smallR=0,smallP=0;
    U used=0,bad=0,pending=0,late=0,one=0,many=0,maxSite=0,peak=0;
    L siteSum=0,backlogSum=0,tieReady=0;
    U minCycles=UINT32_MAX,maxCycles=0,reorders=0;
    L cycleSum=0;
};

// In the prefix schedule the first unavailable older conditional blocks
// younger updates. The observed schedule uses the original physical service
// order after discarding requests with no matching retirement.
Delay run(const Events &stream,const Edges &edges,int fixed,bool forward,bool prefix) {
    const bool measured=fixed<0;
    const U n=stream.size();
    assert(measured ? n==edges.size() : edges.empty());
    Delay d;
    d.forward=forward;
    d.id=measured?(prefix?"prefix":"observed"):std::to_string(fixed);
    d.v.reserve(n);
    std::vector<U> order(n);
    std::iota(order.begin(),order.end(),0);
    if(measured&&!prefix)std::sort(order.begin(),order.end(),[&](U i,U j){return edges[i].service<edges[j].service;});
    std::array<U,16384> pending{};
    LoopControl loop;
    SmallerTage smallR,smallP;
    CompactTage raw,phase;
    U head=0;
    for(U i=0;i<n;++i) {
        const Event &e=stream[i];
        const U now=measured ? edges[i].lookup : e.ord;
        if(measured) {
            const U cycles=edges[i].service-now;
            d.minCycles=std::min(d.minCycles,cycles);
            d.maxCycles=std::max(d.maxCycles,cycles);
            d.cycleSum+=cycles;
            d.reorders+=i && edges[i].service<edges[i-1].service;
        }
        while(head<n) {
            const U j=order[head];
            const U ready=measured ? edges[j].service : stream[j].ord+unsigned(fixed);
            if(ready>now || (!forward && ready==now) || j>=i) break;
            assert(j<i && stream[j].ord<e.ord);
            const Event &x=stream[j];
            raw.train(x.pc,x.raw,x.y); phase.train(x.pc,x.phase,x.y);
            smallR.train(x.pc,x.raw,x.y); smallP.train(x.pc,x.phase,x.y);
            loop.train(x.pc,x.y);
            assert(pending[x.pc>>2]);
            --pending[x.pc>>2]; ++head;
            d.tieReady+=ready==now;
        }
        const U q=pending[e.pc>>2]++;
        const int vote=loop.predict(e.pc);
        const bool a=smallR.predict(e.pc,e.raw),b=smallP.predict(e.pc,e.phase);
        d.v.push_back({a,b,std::int8_t(vote),q});
        d.raw+=raw.predict(e.pc,e.raw)!=e.y;
        d.phase+=phase.predict(e.pc,e.phase)!=e.y;
        d.smallR+=a!=e.y;
        d.smallP+=b!=e.y;
        d.pending+=q>0; d.one+=q==1; d.many+=q>1;
        d.siteSum+=q; d.backlogSum+=i-head;
        d.maxSite=std::max(d.maxSite,q); d.peak=std::max(d.peak,i-head);
        if(vote>=0){
            ++d.used; d.bad+=bool(vote)!=e.y; d.late+=q>0;
        }
    }
    if(!measured)d.minCycles=0;
    assert(d.one+d.many==d.pending && d.bad<=d.used);
    if(fixed==0)assert(!d.pending && !d.peak);
    return d;
}

void delay_stats(const Delay& d,const std::string &tag) {
    std::cout<<"D,"<<tag<<','<<d.id<<','<<d.forward<<','<<d.pending<<','<<d.one<<','<<d.many
      <<','<<d.maxSite<<','<<d.siteSum<<','<<d.peak<<','<<d.backlogSum<<','<<d.used<<','<<d.bad
      <<','<<d.late<<','<<d.tieReady<<','<<d.minCycles<<','<<d.maxCycles<<','<<d.cycleSum<<','<<d.reorders<<'\n';
}
struct Override {
    U saved=0,cost=0,lateSaved=0,lateCost=0;
    void count(bool main,bool loop,bool y,bool pending) {
        saved+=main!=y && loop==y;
        cost+=main==y && loop!=y;
        lateSaved+=pending && main!=y && loop==y;
        lateCost+=pending && main==y && loop!=y;
    }
};
void join(const Events& s,const Delay& main,const Delay& loop,const std::string& tag) {
    Override raw,phase;
    U rawErrors=0,phaseErrors=0;
    for(U i=0;i<s.size();++i) {
        auto m=main.v[i], l=loop.v[i];
        bool y=s[i].y;
        if(l.vote>=0) {
            raw.count(m.smallR,l.vote,y,l.pendingSite>0);
            phase.count(m.smallP,l.vote,y,l.pendingSite>0);
            rawErrors+=bool(l.vote)!=y; phaseErrors+=bool(l.vote)!=y;
        } else {
            rawErrors+=m.smallR!=y; phaseErrors+=m.smallP!=y;
        }
    }
    assert(rawErrors+raw.saved==main.smallR+raw.cost && phaseErrors+phase.saved==main.smallP+phase.cost);
    std::cout<<"R,"<<tag<<','<<main.id<<','<<main.forward<<','<<loop.id<<','<<loop.forward
      <<','<<main.raw<<','<<main.phase<<','<<main.smallR<<','<<main.smallP<<','<<rawErrors<<','<<phaseErrors
      <<','<<loop.used<<','<<loop.bad<<','<<loop.late<<','<<raw.saved<<','<<raw.cost<<','<<raw.lateSaved
      <<','<<raw.lateCost<<','<<phase.saved<<','<<phase.cost<<','<<phase.lateSaved<<','<<phase.lateCost<<'\n';
}

int main(int argc,char**argv) {
    assert(argc>=3 && (argc-3)%2==0);
    const Events s=trace(argv[2]);
    const std::string tag=std::string(argv[1])+','+std::to_string(s.size())+',';
    {
        std::vector<Delay> curves;
        for(int d:{0,4,8,12,16,24})for(bool forward:{false,true}) {
            if(!d&&forward) continue;
            curves.push_back(run(s,{},d,forward,true));
            delay_stats(curves.back(),tag+"fixed");
        }
        for(const auto &m:curves)for(const auto &l:curves)
            join(s,m,l,tag+"fixed");
    }
    for(int a=3;a<argc;a+=2) {
        auto data=observed(argv[a+1],s.size());
        std::string id=tag+argv[a];
        const Delay instant=run(s,{},0,false,true);
        for(bool fifo:{true,false}) {
            const Delay main=run(s,data,-1,false,fifo);
            const Delay same=run(s,data,-1,true,fifo);
            delay_stats(main,id); delay_stats(same,id);
            join(s,main,instant,id); join(s,main,main,id); join(s,main,same,id);
        }
    }
}
