// Upper bound on physical register release through existing effective addresses.
// Use raw AArch64 register identities, with timings joined by macro PC and ID.
#include "../memory/cbp.h"
#include "../branches/timing.h"
#include <iostream>
#ifdef UNDO_CONTROL
#include "undo_control.hh"
#endif
struct Version {
    u64 value=0;
    u32 ready=0,last=0,ea_at=0,ea_retire=0;
    bool present=false, exact=false, store=false;
};
struct Totals {
    u64 writes=0,covered=0,live=0,any=0,small=0,ea=0,pin=0,extra=0,exact=0;
    u64 same=0,same_extra=0,same_load=0,same_post=0,eq=0,eq_extra=0,gap=0;
    u64 narrow32=0,ea32=0,retired=0;
} q;
static bool near(u64 a,u64 b,u64 bound) {
    return a-b<=bound||b-a<=bound;
}
static u32 span(u32 from,u32 to){return to>from?to-from:0;}
int main(int argc,char**argv) {
    assert(argc==4);
    Reader raw(argv[1]); Inst a;
    std::array<Version,31> reg{};
    u32 retire=0,issue=0,done=0,ren=0,prior=0;
    u64 next=0;
    stream(argv[2],[&](const Timed& t,int n,int){
        if(!issue) {
            assert(raw.next(a));
            if(n&&next!=a.pc)reg={};
            next=a.branch()?a.target:a.pc+4;
            ren=t.f()+5;
        }
        assert(t.pc==a.pc);
        issue=max(issue,t.issue());done=max(done,t.x());
        if(!t.end())return;
        retire=max(retire,done);
        bool active=n>=400000;
        bool single=(a.load()&&a.nin==1)||(a.store()&&!a.offset&&a.nin>0);
        int base=single?a.src[0]:255;
        bool direct=false;
        for(int k=0;k<a.nin;k++)if(a.src[k]<31){
            Version& v=reg[a.src[k]];
            v.last=max(v.last,issue);
            if(v.present&&base==a.src[k]&&near(a.ea,v.value,4095)){
                v.ea_at=issue+1;v.ea_retire=retire;v.exact=a.ea==v.value;v.store=a.store();
                direct=true;
            }
        }
        u32 written=0;
        for(int k=0;k<a.nout;k++)if(a.dst[k]<31){
            int d=a.dst[k];
            assert(!(written&(1u<<d)));written|=1u<<d;
            Version& v=reg[d];
#ifdef UNDO_CONTROL
            if(v.present){
                u32 at=max({ren,v.ready,v.last})+1;
                if(at<retire)
                    events.push_back({at,retire,v.ea_at?max(at,v.ea_at+1):retire,
                        v.ea_retire,done+1,v.value,a.value[k],v.store,active});
            }
#endif
            if(active){
                ++q.writes;
                q.live+=span(ren,retire);
                if(v.present){
                    ++q.covered;
                    u32 available=max({ren,v.ready,v.last})+1;
                    u32 cap=span(available,retire);
                    q.any+=cap;
                    bool small=v.value<=65535||v.value>=~u64(32767);
                    bool short32=v.value<=0xffffffffULL||v.value>=~u64(0x7fffffff);
                    if(small)q.small+=cap;
                    if(short32)q.narrow32+=cap;
                    if(a.value[k]==v.value){
                        u32 equal=span(max(available,done+1),retire);
                        q.eq+=equal;
                        if(!small)q.eq_extra+=equal;
                    }
                    if(v.ea_at){
                        u32 from=max(available,v.ea_at+1);
                        u32 hits=span(from,retire);
                        q.ea+=hits;
                        if(!small)q.extra+=hits;
                        if(!short32)q.ea32+=hits;
                        if(v.exact)q.exact+=hits;
                        if(v.ea_retire<=from)q.retired+=hits;
                        q.pin+=span(max(from,v.ea_retire),retire);
                        q.gap+=span(from,v.ea_retire);
                        if(direct&&base==d){
                            q.same+=hits;
                            if(!small)q.same_extra+=hits;
                            if(a.upd)q.same_post+=hits;
                            else if(a.load())q.same_load+=hits;
                        }
                    }
                }
            }
            v={a.value[k],done,0,0,0,true,false};
        }
        if(n==400000)prior=ren;
        issue=done=0;
    });
    assert(raw.i==raw.data.size()&&q.ea==q.pin+q.gap);
#ifdef UNDO_CONTROL
    summarize(argv[3],q.live);
#else
    std::cout<<argv[3]<<','<<retire-prior<<','<<q.writes<<','<<q.covered<<','<<q.live<<','<<q.any
        <<','<<q.small<<','<<q.ea<<','<<q.pin<<','<<q.extra<<','<<q.exact<<','<<q.same
        <<','<<q.same_extra<<','<<q.same_load<<','<<q.same_post<<','<<q.eq<<','<<q.eq_extra
        <<','<<q.gap<<','<<q.narrow32<<','<<q.ea32<<','<<q.retired<<'\n';
#endif
}
