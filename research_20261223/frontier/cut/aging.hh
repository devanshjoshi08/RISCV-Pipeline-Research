#pragma once
#include "score.hh"
namespace cut{
void aging(Graph&g,const char*name,int warm){
    auto test=learn(g,warm);
    long totalGain=0,totalMiss=0;
    for(auto&t:test){totalGain+=t.e->miss?t.e->delayed:0;totalMiss+=t.e->miss;}
    int elapsed=g.times[g.n].ret-g.times[warm].ret;
    const char*groups[]={"confidence","pc","front","age","ready","graph","timing","mistake","duration"};
    for(int group:{0,2,4,5,7}){
        vector<Rank>queue;queue.reserve(test.size());
        for(int i=0;i<int(test.size());++i){
            auto&t=test[i];auto&e=*t.e;
            double score=group==7?t.score[2].miss:t.score[group].yield;
            queue.push_back({score,scramble(e.i),i});
        }
        sort(queue.begin(),queue.end(),[](auto&a,auto&b){return a.score!=b.score?a.score>b.score:a.tie>b.tie;});
        for(int delay:{0,3,4,6,8,12,16,24,32,64}){
            int eligible=0;long ceiling=0;
            for(auto&t:test)if(t.e->res>delay){
                ++eligible;
                auto&e=*t.e;
                if(e.miss)ceiling+=min(e.cost,max(0,e.res-delay-2));
            }
            int k=0,selected=0;long sum=0,miss=0;
            bool joint=(group==2||group==5)&&(delay==0||delay==4||delay==8);
            vector<unsigned char>actions(joint?g.n+1:0);
            for(int permille:{1,5,10,20,50,100,250}){
                int end=test.size()*permille/1000;
                while(k<int(queue.size())&&selected<end){
                    auto&e=*test[queue[k++].j].e;
                    if(e.res<=delay)continue;
                    ++selected;
                    if(e.miss){
                        ++miss;sum+=min(e.cost,max(0,e.res-delay-2));
                        if(joint)actions[e.i]=3;
                    }
                }
                int saved=-1;
                if(joint&&(permille==20||permille==100)){
                    g.latency=delay+2;
                    saved=g.times[g.n].ret-g.run(g.n,actions);
                    g.latency=2;
                }
                cout<<name<<','<<groups[group]<<','<<permille<<','<<delay<<','<<test.size()<<','<<totalMiss<<','<<totalGain<<','<<elapsed<<','<<eligible<<','<<ceiling<<','<<selected<<','<<miss<<','<<sum<<','<<saved<<'\n';
            }
        }
    }
}
}
