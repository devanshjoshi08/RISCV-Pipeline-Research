#include "feed.hh"
struct Sample{
    OverrideBias b;
    u32 age=0;
    u64 hit=0,fail=0,lead=0,mature=0;
    void add(const Event&e,u32 t){
        age+=t-e.f;lead+=e.x-t;mature+=e.l.done>t;
        b.update(e.wrong);
        hit+=e.wrong&&(e.x>t+2);
        fail+=!e.wrong&&(e.x>t+2);
    }
};
struct Mode{
    const char*name;
    u32 delay;
    bool load=false,wait=false;
    u32 trigger(const Event&e)const{return load?max(e.f+4,e.l.issue+delay):e.f+delay;}
    bool active(const Event&e)const{return e.x>trigger(e)&&(!wait||e.l.done>trigger(e));}
};
int main(int argc,char**argv){
    auto [events,miss,cost]=collect(argc,argv);
    vector<u32> ordered(events.size());iota(ordered.begin(),ordered.end(),0);
    auto sortkey=[&](auto&v,auto f){sort(v.begin(),v.end(),[&](u32 i,u32 j){auto u=f(events[i]),w=f(events[j]);return u<w||(u==w&&i<j);});};
    
    cout<<"name,cycles,errors,charge,mode,commit,pc,load,asked,miss,covered,attempt,fix,breaks,earned,lost,late,pending,age,lead\n";
    constexpr Mode modes[]={{"signal",17,true,true},{"issue",17,true},{"young",4},{"age17",17},{"age25",25},{"age28",28},{"age40",40},{"age67",67},{"L1",5,true,true},{"LLC",67,true,true}};
    for(int commit=0;commit<2;commit++){
    auto when=[=](auto&e){return commit?e.ret:e.x;};
    sortkey(ordered,when);
    for(auto h:modes){
        vector<u32> gate;
        for(u32 i=0;i<events.size();i++)if(events[i].roi&&h.active(events[i]))gate.push_back(i);
        sortkey(gate,[h](auto&e){return h.trigger(e);});
        unordered_map<u64,OverrideBias> bank;
        u32 ix=0;
        map<pair<u64,u64>,pair<Score,Sample>> group;group.try_emplace({0,0});
        for(u32 i:gate){
            auto&e=events[i];u32 t=h.trigger(e);
            while(ix<ordered.size()&&when(events[ordered[ix]])<t){
                auto&old=events[ordered[ix++]];
                assert(!commit||old.id<e.id);
                if(h.active(old))bank[old.key(4)].update(old.wrong);
            }
            bool flip=bank[e.key(4)].flip();
            for(auto key:{pair<u64,u64>{0,0},pair<u64,u64>{e.pc,e.l.pc}}){
                auto&[q,y]=group[key];
                q.asked++;q.miss+=e.wrong;int span=max(0,int(e.x)-int(t)-2);
                if(e.wrong)q.covered+=span;
                if(!flip)continue;
                y.add(e,t);
                q.act++;if(!span){q.late++;continue;}
                if(e.wrong){q.fix++;q.earned+=span;}
                else{q.breaks++;q.lost+=span;}
            }
        }
        for(auto&[key,item]:group){
            auto&[q,y]=item;
            if(q.act<4&&key.first)continue;
            assert(y.hit==q.fix&&y.fail==q.breaks);
            cout<<argv[2]<<","<<getenv("ROI_CYCLES")<<","<<miss<<","<<cost<<","<<h.name<<","<<commit<<","<<hex<<key.first<<","<<key.second<<dec
                <<","<<q.asked<<","<<q.miss<<","<<q.covered<<","<<q.act<<","<<q.fix<<","<<q.breaks<<","<<q.earned<<","<<q.lost<<","<<q.late<<","<<y.mature<<","<<y.age<<","<<y.lead<<"\n";
        }
    }
}
}
