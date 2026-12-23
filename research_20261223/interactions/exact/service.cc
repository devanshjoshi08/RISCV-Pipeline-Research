#include "feed.hh"
int main(int argc,char**argv){
    auto [events,miss,cost]=collect(argc,argv);
    vector<u32> ordered(events.size());iota(ordered.begin(),ordered.end(),0);
    auto sortkey=[&](auto&v,auto f){sort(v.begin(),v.end(),[&](u32 i,u32 j){auto u=f(events[i]),w=f(events[j]);return u<w||(u==w&&i<j);});};
    sortkey(ordered,[](auto&e){return e.x;});
    cout<<"name,cycles,errors,charge,stage,key,policy,asked,miss,covered,attempt,fix,breaks,earned,lost,late,oracle,supported\n";
    for(int h=0;h<H;h++){
        vector<u32> gate;
        for(u32 i=0;i<events.size();i++)if(events[i].roi&&events[i].gate(h))gate.push_back(i);
        sortkey(gate,[h](auto&e){return e.trigger(h);});
        for(int k=0;k<K;k++){
            unordered_map<u64,History> bank;
            u32 ix=0;
            Score s[2];
            for(u32 i:gate){
                auto&e=events[i];u32 t=e.trigger(h);
                while(ix<ordered.size()&&events[ordered[ix]].x<t){
                    auto&old=events[ordered[ix++]];
                    auto&b=bank[old.key(k)];
                    b.all.update(old.wrong);
                    if(old.gate(h))b.longonly.update(old.wrong);
                }
                auto&z=bank[e.key(k)];
                s[0].score(e,h,z.all.flip());s[1].score(e,h,z.longonly.flip());
                z.hindsight+=e.wrong?e.span(h):-(e.span(h)+8);
                z.support++;
            }
            int64_t oracle=0,supported=0;
            for(auto&[key,v]:bank)if(v.hindsight>0){
                oracle+=v.hindsight;
                if(v.support>=16)supported+=v.hindsight;
            }
            for(int mode=0;mode<2;mode++){
                auto&q=s[mode];
                cout<<argv[2]<<","<<getenv("ROI_CYCLES")<<","<<miss<<","<<cost<<","<<A[h]<<","<<labels[k]<<","<<mode<<","<<q.asked<<","<<q.miss<<","<<q.covered<<","<<q.act<<","<<q.fix<<","<<q.breaks<<","<<q.earned<<","<<q.lost<<","<<q.late<<","<<oracle<<","<<supported<<"\n";
            }
        }
    }
}
