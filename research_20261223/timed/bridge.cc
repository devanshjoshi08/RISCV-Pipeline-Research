// TAGE hooks for one ChampSim core. This translation unit uses the pinned
// reference, with ordered updates after execution. Never add any wrong paths.
#include "../memory/cbp.h"
#include "../witness/ledger.hpp"
#include "../witness/policy.hpp"
#include "../branches/refbp.h"
#include <memory>
namespace {
struct Event {
    u64 pc=0;
    uint32_t id=0,fetch=0,done=0,trained=0;
    uint8_t actual=0,pred=0,forced=0,bank=0;
    uint8_t warm=0,issued=0,lookup=0,alt=0;
};
static_assert(sizeof(Event)==32);
struct Driver{
    CBP2016_TAGE_SC_L&bp=cbp2016_tage_sc_l;
    unsigned shift=2,ports=1,begin=500000,ceiling=1500000;
    unsigned max_depth=0,count=0,limit=0,now=0;
    size_t head=0;
    bool uniform=false,immediate=false;
    vector<Event> q;
    vector<u64> targets;
    vector<uint32_t> ordinal;
    unordered_map<u64,bool> backwards;
    FILE*events=nullptr;
    Driver(){
        auto set=[](const char*name,unsigned fallback){const char* value=getenv(name);return value?unsigned(stoul(value)):fallback;};
        random_mode=set("CHOICES",4);seed_key=set("DRAW_SEED",0);assert(random_mode==0||random_mode==4||random_mode==8);
        choices.setup();ledger::setup();bp.setup();Seed=seed_key;
        begin=set("CUT",500000);ceiling=set("END",1500000);shift=set("SHIFT",2);ports=set("SLOTS",1);
        uniform=set("FIXED",0);immediate=set("IMMEDIATE",0);
        assert(!uniform||!immediate);
        gate::setup(begin);
        ordinal.resize(ceiling+65536,UINT32_MAX);
        q.reserve(ceiling/4);targets.reserve(ceiling/4);
        events=fopen(getenv("TIMED_RECORD"),"wb");assert(events);
    }
    void apply(unsigned t){
        assert(head<q.size());auto&e=q[head];assert(!e.trained);
        bp.update(e.id,0,e.pc,e.actual,e.pred,targets[head]);
        e.trained=t;
        if(!immediate&&!uniform&&e.id>=begin)assert(e.done&&t>=e.done+shift);
        head++;
    }
    void advance(unsigned t){
        if(uniform||immediate)return;
        for(unsigned k=0;k<ports&&head<q.size()&&q[head].done&&q[head].done+shift<=t;k++)apply(t);
    }
    void retire(uint64_t n,unsigned t){
        assert(n<ordinal.size()&&ordinal[n]!=UINT32_MAX);
        auto&x=q[ordinal[n]];
        assert(!x.done&&x.id==n&&x.fetch<=t);x.done=t;
    }
    bool forecast(uint64_t id,u64 pc,int type,bool y,u64 dst,bool forced,bool fallback,unsigned t,bool warm){
        assert(id==count++&&id<ordinal.size()&&t>=now);now=t;
        if(warm)limit=count;
        if(type==int(NONE))return fallback;
        if(uniform){
            while(head<q.size()&&q[head].id+64<=id)apply(t);
        }
        if(type!=int(COND)){
            bp.TrackOtherInst(pc,(type==int(IJMP)||type==int(ICALL)||type==int(RET))?2:0,true,true,dst);
            return fallback;
        }
        assert(ordinal[id]==UINT32_MAX);ordinal[id]=q.size();
        bool p=bp.predict(id,0,pc);
        bool issued=p||forced;
        auto&x=q.emplace_back();
        x.pc=pc;x.id=id;x.fetch=t;x.actual=y;x.pred=p;x.forced=forced;x.bank=bp.HitBank;x.warm=warm;x.issued=issued;x.lookup=bp.tage_pred;x.alt=bp.alttaken;
        targets.push_back(dst);
        if(y)backwards[pc]=dst<pc;
        u64 synthetic=y?dst:(backwards[pc]?pc-1:pc+1);
        bp.history_update(id,0,pc,1,p,y,synthetic);
        if(uniform){
            if(p!=y)while(head<q.size())apply(t);
        }else if(immediate||id<begin){
            assert(head+1==q.size());apply(t);
        }
        max_depth=max(max_depth,unsigned(q.size()-head));
        return issued;
    }
    ~Driver(){
        assert(count>=ceiling&&head<=q.size());
        // No trailing updates are injected. Their outcomes are out of scope.
        assert(bp.pred_time_histories.size()==q.size()-head);
        assert(fwrite(q.data(),sizeof(Event),q.size(),events)==q.size()&&fclose(events)==0);
        gate::finish();
        ofstream f(getenv("TIMED_TOTAL"));
        f<<count<<','<<limit<<','<<q.size()<<','<<head<<','<<max_depth<<','<<choices.calls<<'\n';assert(f.good());
        bp.terminate();
    }
};
Driver&driver(){static Driver d;return d;}
}
extern "C" bool timed_direction(uint64_t id,uint64_t pc,int type,bool y,uint64_t target,bool forced,bool fallback,unsigned t,bool warm){
    return driver().forecast(id,pc,type,y,target,forced,fallback,t,warm);
}
extern "C" void timed_ready(uint64_t id,unsigned t){driver().retire(id,t);}
extern "C" void timed_tick(unsigned t){driver().advance(t);}
