#pragma once
#include "score.hh"
namespace cut{
// An action reverses the primary conditional decision at rename+2. One-shot predictor labels stay frozen.
void override_test(Graph&g,const char*name,int warm){
    auto test=learn(g,warm);
    long totalGain=0,totalMiss=0;
    for(auto&t:test){totalGain+=t.e->miss?t.e->delayed:0;totalMiss+=t.e->miss;}
    int elapsed=g.times[g.n].ret-g.times[warm].ret;
    const char*groups[]={"confidence","pc","front","age","ready","graph","timing"};
    const char*targets[]={"mistakes","age","utility"};
    for(int group:{2,4,5,6})for(int measure:{0,1,2})for(double alpha:{1.,1.5}){
        long win=0,loss=0,profit=0,risk=0;
        vector<unsigned char>actions(g.n+1);
        for(auto&t:test){
            auto&s=t.score[group];
            double benefit=measure==0?s.miss:measure==1?s.age:s.yield;
            double harm=measure==0?(1-s.miss):measure==1?s.delayrisk:s.risk;
            if(benefit<=alpha*harm)continue;
            auto&e=*t.e;
            if(e.miss){++win;profit+=e.delayed;actions[e.i]=3;}
            else {++loss;risk+=e.cost;actions[e.i]=2;}
        }
        int joint=win+loss?g.times[g.n].ret-g.run(g.n,actions):0;
        cout<<name<<','<<groups[group]<<','<<targets[measure]<<','<<alpha<<','<<test.size()<<','<<totalMiss<<','<<totalGain<<','<<elapsed<<','<<win<<','<<loss<<','<<profit<<','<<risk<<','<<joint<<'\n';
    }
}
}
