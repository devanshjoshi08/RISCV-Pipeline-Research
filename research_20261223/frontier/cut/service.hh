#pragma once
#include "couple.hh"
namespace cut{
// Two cuts per macro. 2*i-1 separates issue readiness from completion. 2*i separates i from i+1.
using Impact=vector<int>;
int discount(const Record&r){return r.lat>4?(int(r.lat)-4)/4:0;}
void impact(Graph&g,int start,int end,Impact&credits,bool verify){
    int total=g.times[end].ret;
    Tree cuts(2*end+1);
    vector<Time>tails(end+1);
    for(int i=end;i>=1;--i){
        auto&a=tails[i];auto&v=g.recs[i];
        auto link=[&](int before,int after,int prefix,int&reverse,int delay){
            reverse=max(reverse,delay);
            cuts.edge(before,after,prefix+delay);
        };
        link(2*i-2,2*i,g.times[i-1].ret,tails[i-1].ret,a.ret);
        if(i>g.width)link(2*(i-g.width),2*i,g.times[i-g.width].ret,tails[i-g.width].ret,a.ret+1);
        a.done=max(a.done,a.ret);
        for(int k=0;k<v.parents;++k){
            int p=v.producer[k];
            link(2*p,2*i-1,g.times[p].done,tails[p].done,a.done+v.lat);
        }
        if(v.store)link(2*v.store,2*i,g.times[v.store].done,tails[v.store].done,a.done+1);
        g.each_fill(v,[&](int p,int delay){link(2*p,2*i,g.times[p].done,tails[p].done,a.done+delay);});
        a.ren=max(a.ren,a.done+2+v.lat);
        if(g.recs[i-1].miss)tails[i-1].done=max(tails[i-1].done,a.ren+g.redirect);
        if(i>1)link(2*i-3,2*i-1,g.times[i-1].ren,tails[i-1].ren,a.ren);
        if(i>g.width)link(2*(i-g.width)-1,2*i-1,g.times[i-g.width].ren,tails[i-g.width].ren,a.ren+1);
        if(i>g.rob)link(2*(i-g.rob),2*i-1,g.times[i-g.rob].ret,tails[i-g.rob].ret,a.ren+1);
    }
    cuts.settle();
    int checked=0;
    for(int i=start;i<=end;++i){
        auto&r=g.recs[i];if(r.lat<=4)continue;
        int issue=g.times[i].ren+2;
        for(int k=0;k<r.parents;++k)issue=max(issue,g.times[r.producer[k]].done);
        int best=cuts[2*i-1],use=issue+r.lat+tails[i].done;
        assert(max(best,use)==total);
        int saved=min(discount(r),total-best);
        credits[i]=saved;
        if(verify&&checked<18&&(scramble(i)%157==0||saved)){
            auto lat=r.lat;
            r.lat-=discount(r);
            assert(g.alternate(end,-1,0)==total-saved);
            r.lat=lat;++checked;
        }
    }
    if(verify)cerr<<"verified "<<checked<<" isolated load reductions\n";
}
static void set_regime(Graph&g,int which){
    for(auto&e:g.events)g.recs[e.i].miss=e.miss&&(which==0||(which==1&&(scramble(e.i^913)&1)));
    for(int i=1;i<=g.n;++i)g.times[i]=g.step(i,g.times);
}
struct Benefit{double hits=0,saved=0;};
struct Profile{
    unordered_map<U,Benefit>frequency;
    Benefit all[256];
    void train(const Graph&g,int end,const Impact&credit){
        for(int i=1;i<=end;++i){
            auto&r=g.recs[i];if(r.lat<=4)continue;
            auto&f=frequency[(r.pc<<8)|r.lat];f.hits++;f.saved+=credit[i];
            auto&t=all[r.lat];t.hits++;t.saved+=credit[i];
        }
    }
    double at(const Record&r)const{
        auto&t=all[r.lat];double mean=t.saved/max(1.,t.hits);
        auto it=frequency.find((r.pc<<8)|r.lat);
        return it==frequency.end()?mean:(it->second.saved+mean*8)/(it->second.hits+8);
    }
};
struct Rated{double score;U order;int pos;};
struct Selection{
    vector<int>ids;
    int cost=0;
    void select(const Graph&g,int warm,const Impact*credit,const Profile*profile,int budget){
        array<vector<Rated>,256>q;
        for(int i=warm+1;i<=g.n;++i){
            auto&r=g.recs[i];if(r.lat<=4)continue;
            double score=credit?double((*credit)[i]):profile?profile->at(r):0.;
            q[r.lat].push_back({score,scramble(i^173),i});
        }
        for(auto&group:q){
            int want=int(group.size())*budget/100;
            partial_sort(group.begin(),group.begin()+want,group.end(),[](auto&a,auto&b){return a.score==b.score?a.order>b.order:a.score>b.score;});
            for(int i=0;i<want;++i){
                int id=group[i].pos;
                ids.push_back(id);cost+=discount(g.recs[id]);
            }
        }
        sort(ids.begin(),ids.end());
    }
};
void service(Graph&g,const char*name,int warm){
    const char*stable[]={"base","half","perfect"};
    const char*policy[]={"random","base_pc","half_pc","perfect_pc","base_oracle","half_oracle","perfect_oracle"};
    array<Profile,3>profile;
    array<Impact,3>credit;
    array<int,3>cycles{};
    for(int k=0;k<3;++k){
        set_regime(g,k);cycles[k]=g.times[g.n].ret-g.times[warm].ret;
        auto&v=credit[k];v.resize(g.n+1);
        impact(g,1,warm,v,false);impact(g,warm+1,g.n,v,bool(getenv("CHECK")));
        profile[k].train(g,warm,v);
    }
    int budget=getenv("BUDGET")?atoi(getenv("BUDGET")):10;
    array<Selection,7>sel;
    for(int q=0;q<7;++q)sel[q].select(g,warm,q>=4?&credit[q-4]:nullptr,q>=1&&q<=3?&profile[q-1]:nullptr,budget);
    vector<Time>tmp(g.n+1);
    for(int k=0;k<3;++k){
        set_regime(g,k);
        copy(g.times.begin(),g.times.begin()+warm+1,tmp.begin());
        int total=accumulate(credit[k].begin()+warm+1,credit[k].end(),0);
        for(int q=0;q<7;++q){
            auto&chosen=sel[q];
            vector<B>previous;int sum=0;
            for(int i:chosen.ids){
                auto&r=g.recs[i];previous.push_back(r.lat);
                sum+=credit[k][i];r.lat-=discount(r);
            }
            for(int i=warm+1;i<=g.n;++i)tmp[i]=g.step(i,tmp);
            int joint=g.times[g.n].ret-tmp[g.n].ret;
            assert(joint>=0);
            for(size_t j=0;j<chosen.ids.size();++j)g.recs[chosen.ids[j]].lat=previous[j];
            cout<<name<<','<<g.n-warm<<','<<stable[k]<<','<<policy[q]<<','<<budget<<','<<cycles[k]<<','<<total<<','<<chosen.ids.size()<<','<<chosen.cost<<','<<sum<<','<<joint<<'\n';
        }
    }
}
}
