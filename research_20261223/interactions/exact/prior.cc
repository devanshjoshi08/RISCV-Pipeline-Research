#define PRIOR
#include "feed.hh"
struct R{
    u64 n=0,wrong=0,sentinel=0,nt=0,sHit=0;
    Score q;
};
int main(int argc,char**argv){
    auto [events,miss,cost]=collect(argc,argv);
    cout<<"name,cycles,policy,key,scope,n,basewrong,sentinel,nt,s_and_nt,flips,fix,breaks,earned,lost,late\n";
    constexpr u64 special=0xfffff0d8eefcULL;
    for(int stage:{0,2}){
        vector<u32> gate;
        for(u32 i=0;i<events.size();i++)if(events[i].roi&&events[i].gate(stage))gate.push_back(i);
        sort(gate.begin(),gate.end(),[&](u32 i,u32 j){return events[i].trigger(stage)<events[j].trigger(stage);});
        for(u32 mask:{0,1,2,4,8,15}){
            auto key=[&](const Event&e){return e.key(4)^mix((e.l.prior&mask)+0x118a0ull);};
            unordered_map<u64,OverrideBias> bank;u32 ix=0;
            map<string,R> by;
            for(u32 i:gate){
                const auto&e=events[i];auto t=e.trigger(stage);
                while(ix<events.size()&&events[ix].ret<t){
                    auto&old=events[ix++];assert(old.id<e.id);
                    if(old.gate(stage))bank[key(old)].update(old.wrong);
                }
                bool flip=bank[key(e)].flip();
                auto add=[&](string label){
                    auto& r=by[label];r.q.score(e,stage,flip);r.n++;r.wrong+=e.wrong;
                    bool s=e.l.actual==0x7fffffff,nt=e.pred==e.wrong;
                    r.sentinel+=s;r.nt+=nt;r.sHit+=s&&nt;
                };
                add("overall");if(e.pc==special){
                    add("site");add(e.l.prior&1?"seen":"unseen");add(e.l.prior&4?"written":"unwritten");
                    add(e.l.prior&2?"seenL":"unseenL");
                    if(e.pred)add("predT");
                    if(flip)add("decision");
                }
            }
            for(auto&[k,r]:by){auto&s=r.q;
                cout<<argv[2]<<","<<getenv("ROI_CYCLES")<<","<<A[stage]<<","<<mask<<","<<k<<","<<r.n<<","<<r.wrong<<","<<r.sentinel<<","<<r.nt<<","<<r.sHit<<","<<s.act<<","<<s.fix<<","<<s.breaks<<","<<s.earned<<","<<s.lost<<","<<s.late<<"\n";
            }
        }
    }
}
