#pragma once
#include "service.hh"
namespace cut {
void head(Graph&g,const char*name,int warm){
    int budget=getenv("BUDGET")?atoi(getenv("BUDGET")):10;
    Impact v(g.n+1);
    impact(g,1,warm,v,false);impact(g,warm+1,g.n,v,false);
    Mask linked(g.n+1);vector<int>seen(g.n+1,-1);
    for(auto&e:g.events)if(e.i!=warm&&e.miss)
        mark(g,e.i,max(e.i>warm?warm:0,e.i-g.rob),16,true,linked,seen);
    const char*mode[]={"random","any","stall","clip","duration","combined","linked","creditpc","oracle"};
    vector<Time>tmp=g.times;
    int total=0,critical=0,invisible=0,hiddencost=0,linkedhidden=0;
    vector<int>stall(g.n+1);
    for(int i=1;i<=g.n;++i){
        auto&r=g.recs[i];if(r.lat<=4)continue;
        int gate=max(g.times[i-1].ret,i>g.width?g.times[i-g.width].ret+1:0);
        stall[i]=max(0,g.times[i].done-gate);
        if(i>warm&&v[i]){
            total+=v[i];++critical;
            if(stall[i]==0){++invisible;hiddencost+=v[i];if(linked[i])linkedhidden+=v[i];}
        }
    }
    for(int q=0;q<9;++q){
        Impact y(warm+1);Profile policy;
        for(int i=1;i<=warm;++i){
            auto&r=g.recs[i];if(r.lat<=4)continue;
            int s=stall[i],d=discount(r);
            y[i]=q==1?(s>0):q==2?s:q==3?min(s,d):q==4?g.times[i].done-g.times[i].ren:
                 q==5?(linked[i]?d:min(s,d)):q==6?linked[i]:v[i];
        }
        policy.train(g,warm,y);
        Selection sel;
        sel.select(g,warm,q==8?&v:nullptr,q==0?nullptr:&policy,budget);
        vector<B>old;int sum=0;
        for(int i:sel.ids){
            auto&r=g.recs[i];old.push_back(r.lat);
            sum+=v[i];r.lat-=discount(r);
        }
        for(int i=warm+1;i<=g.n;++i)tmp[i]=g.step(i,tmp);
        int joint=g.times[g.n].ret-tmp[g.n].ret;
        assert(joint>=0);
        for(size_t j=0;j<sel.ids.size();++j)g.recs[sel.ids[j]].lat=old[j];
        cout<<name<<','<<g.n-warm<<','<<mode[q]<<','<<budget<<','<<g.times[g.n].ret-g.times[warm].ret<<','<<total<<','<<sel.ids.size()<<','<<sel.cost<<','<<sum<<','<<joint<<','<<critical<<','<<invisible<<','<<hiddencost<<','<<linkedhidden<<'\n';
    }
}
}
