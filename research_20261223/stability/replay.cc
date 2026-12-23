// One reference per process. Replay identical correct-path macro edges in timestamp order.
// Perturbations never change a branch label, PC or target in the training stream.
#include "../memory/cbp.h"
#ifdef INTERVENTION
#include <cassert>
#include "intervention.hpp"
#endif
#include "../branches/refbp.h"
struct Step{u64 pc,target;unsigned n;u8 kind,taken;uint16_t reserved;};
static_assert(sizeof(Step)==24);
struct RawEdge{u64 pc,target,start;unsigned n;u8 kind,taken,broken,pad;};
static_assert(sizeof(RawEdge)==32);
static void convert(const string&file,FILE *out){
    if(file.ends_with(".gz")){
        Reader rdr(file);Inst a;int n=0;
        while(rdr.next(a)){
            if(a.branch()){
                static constexpr Type types[]={NONE,NONE,NONE,COND,JMP,IJMP,NONE,NONE,NONE,CALL,ICALL,RET};
                Step x{a.pc,a.target,unsigned(n),types[a.type],a.taken,0};
                assert(fwrite(&x,sizeof(x),1,out)==1);
            }
            n++;
        }
        assert(n==2400000);
    }else{
        FILE*in=fopen(file.c_str(),"rb");assert(in);
        RawEdge a;
        while(fread(&a,sizeof(a),1,in)){
            Step x{a.pc,a.target,a.n,a.kind,a.taken,0};
            assert(fwrite(&x,sizeof(x),1,out)==1);
        }
        assert(feof(in));fclose(in);
    }
}
struct Response{unsigned n;u8 actual,pred,conf,bank;int16_t sum;u8 tage,alternate;unsigned marker;};
static_assert(sizeof(Response)==16);
int main(int argc,char**argv){
    assert(argc>=4);
    FILE*out=fopen(argv[3],"wb");assert(out);
    if(string(argv[1])=="convert"){convert(argv[2],out);assert(!fclose(out));return 0;}
    assert(argc==10);
    int lag=stoi(argv[4]);random_mode=stoi(argv[5]);seed_key=stoull(argv[6]);
    unsigned fired=0,trigger=stoul(argv[7]),kind=stoul(argv[8]),skip=stoul(argv[9]);
#ifdef TRACK_RANDOM
    choices.setup();
#ifdef ONE_DRAIN
    choices.start=UINT32_MAX;
    if(auto x=getenv("DRAW_LOG")){choices.log=fopen(x,"w");assert(choices.log);}
#endif
#ifdef INTERVENTION
    action_stats.mode=kind;action_stats.threshold=trigger;kind=0;
#endif
#endif
    Reference r(lag,true,0);Seed=seed_key;
    if(getenv("REPORT_SIZE")){int n=predictorsize();cerr<<"report_bits="<<n<<endl;}
    FILE*in=fopen(argv[2],"rb");assert(in);
    Step e;long nc=0,errors=0;
    while(fread(&e,sizeof e,1,in)){
        auto c=Type(e.kind);unsigned n=e.n;
#ifdef ONE_DRAIN
        choices.clock=n;
#endif
        Macro a;a.pc=e.pc;a.target=e.target;a.type=c;a.taken=e.taken;
        if(c!=COND){r.at(a,n);continue;}
        r.drain(n);
        bool ready=!r.pending.empty()&&r.pending.front().n+lag==int(n+1);
#ifdef ONE_DRAIN
        if(n>=trigger&&ready&&choices.start==UINT32_MAX)choices.start=n;
#endif
        if(!fired&&n>=trigger&&(kind!=5||ready)){
            if(kind==5){
                auto len=r.pending.size();
                r.drain(n+1);assert(r.pending.size()+1==len);
            }
            fired=n;
            if(kind==1)Seed^=1;
            if(kind==2)r.drain(INT_MAX-lag);
            if(kind==3)seed_key^=1;
        }
        auto&bp=r.bp;
        bool p=bp.predict(n,0,e.pc);
        int sum=LSUM,conf=bp.HighConf?2:bp.LowConf?0:1;
        Response x{n,e.taken,u8(p),u8(conf),u8(bp.HitBank),int16_t(sum),u8(bp.tage_pred),u8(bp.alttaken),unsigned(Seed)};
        if(n>=skip){
            ++nc;errors+=p!=a.taken;
            assert(fwrite(&x,sizeof x,1,out)==1);
        }
        if(e.taken)r.backward[e.pc]=e.target<e.pc;
        auto target=(!e.taken&&r.backward[e.pc])?e.pc-1:e.target;
        bp.history_update(n,0,e.pc,1,p,e.taken,target);
        r.pending.push_back({int(n),e.pc,e.target,bool(e.taken),p});
        bool flush=p!=a.taken;
        if(n>=trigger&&fired==n&&kind==4)flush=!flush;
        if(flush)r.drain(INT_MAX-lag);
    }
    assert(feof(in));fclose(in);assert(!fclose(out));
#ifdef ONE_DRAIN
    if(choices.log){assert(!fclose(choices.log));choices.log=nullptr;}
#endif
    cout<<nc<<','<<errors<<','<<fired;
#ifdef TRACK_RANDOM
    r.drain(INT_MAX-lag);choices.finish();
    cout<<','<<choices.calls<<','<<choices.used<<','<<choices.different<<','<<choices.miss<<','<<choices.wrote;
#ifdef INTERVENTION
    cout<<','<<action_stats.first<<','<<action_stats.eligible<<','<<action_stats.suppressed;
#endif
#endif
    cout<<'\n';
}
