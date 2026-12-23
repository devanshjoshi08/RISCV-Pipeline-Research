#pragma once
#include "service.hh"
namespace cut {
struct Flow{
    double calibrated=0;
    int index=0,distance=0,span=0,age=0,prior=0,direct=0,fan=0,chain=0,nload=0,branch=0,risk=0,wrong=0;
};
struct Children{
    struct Link{int child,next;};
    vector<int>first,seen;
    vector<Link>edges;
    vector<int>confidence,following;
    vector<double>cal;
    bool conservative=false;
    const Graph&g;
    explicit Children(const Graph&graph):first(graph.n+1,-1),seen(graph.n+1),confidence(graph.n+1),g(graph){
        edges.reserve(graph.n*2);
        for(int i=1;i<=g.n;++i){
            auto&r=g.recs[i];
            for(int k=0;k<r.parents;k++){
                int p=r.producer[k];
                edges.push_back({i,first[p]});first[p]=int(edges.size())-1;
            }
        }
        for(auto&e:g.events)confidence[e.i]=1+(2-e.confidence)*2+(abs(e.score)<32);
        conservative=bool(getenv("FIRST"));
        following.resize(g.n+1);cal.resize(g.n+1);
        int next=g.n;
        for(int i=g.n;i>=1;--i){
            following[i]=next;if(confidence[i])next=i;
        }
        unordered_map<U,Benefit>rates[3];
        for(auto&e:g.events){
            U features=e.pred|(e.confidence<<1)|(bucket(abs(e.score))<<3);
            U pc=scramble(e.pc);
            U k[]={features,pc^e.pred,pc^features};
            double p=.04;
            for(int j=0;j<3;++j){
                auto&s=rates[j][k[j]];
                p=(s.saved+8*p)/(s.hits+8);
                if(e.i<g.n/3){++s.hits;s.saved+=e.miss;}
            }
            cal[e.i]=p;
        }
    }
    int issued(int i)const{
        int q=g.times[i].ren+2;auto&r=g.recs[i];
        for(int k=0;k<r.parents;++k)q=max(q,g.times[r.producer[k]].done);
        return q;
    }
    Flow see(int i,bool future){
        auto&r=g.recs[i];auto&time=g.times;
        int request=issued(i),t=request+(r.lat==13?4:r.lat==42?13:42);
        assert(t<time[i].done&&t<=time[i].done-discount(r));
        int begin=max(1,i-g.rob);
        auto head=lower_bound(time.begin()+begin,time.begin()+i,t,[](auto&e,int t){return e.ret<t;});
        auto tail=upper_bound(time.begin()+i,time.begin()+min(g.n+1,i+g.rob),t,[](int t,auto&e){return t<e.ren;});
        Flow o;o.index=i;o.distance=i-(head-time.begin());o.span=(tail-time.begin())-i-1;o.age=t-time[i].ren;
        for(int j=i-o.distance;j<i;++j)o.prior+=g.recs[j].lat>4&&time[j].done>t&&issued(j)+4<=t;
        int cap=future?min(g.n,i+g.rob-1):i+o.span;
        if(conservative){cap=min(cap,following[i]);o.span=0;}
        int q[2048];int count=1;q[0]=i;
        assert(g.rob<2048);seen[i]=i;
        int offset=0;
        for(int depth=1;depth<=8&&offset<count;++depth){
            int edgecount=count;
            for(;offset<edgecount;++offset){
                for(int p=first[q[offset]];p>=0;p=edges[p].next){
                    int j=edges[p].child;
                    if(j>cap||seen[j]==i)continue;
                    seen[j]=i;q[count++]=j;
                    ++o.fan;o.direct+=depth==1;o.chain=depth;
                    o.nload+=g.recs[j].lat>=4;
                    if(confidence[j]){
                        o.branch++;o.calibrated=max(o.calibrated,cal[j]);o.risk=max(o.risk,confidence[j]);o.wrong+=g.recs[j].miss;
                    }
                }
            }
        }
        return o;
    }
};
using Memo=unordered_map<U,Benefit>;
struct Agent{
    Memo map[10];
    Profile pc;
    array<U,10>keys(const Graph&g,const Flow&x)const{
        U level=g.recs[x.index].lat;
        U p=scramble(g.recs[x.index].pc)^level;
        U near=bucket(x.distance),age=bucket(x.age),prior=bucket(x.prior),span=bucket(x.span);
        U state=near|(prior<<4)|(age<<8)|(span<<12);
        U fan=bucket(x.fan)|(bucket(x.nload)<<4)|(bucket(x.chain)<<8);
        U risk=x.risk|(bucket(x.branch)<<4);
        U bad=bool(x.wrong);
        return {(state<<8)|level,p^(near<<8)^(prior<<16),
                ((fan|(near<<12))<<8)|level,p^(fan<<8),
                ((risk|(near<<8))<<8)|level,p^(risk<<8),
                ((bad|(near<<4))<<8)|level,p^(bad<<8),
                ((risk|(fan<<8)|(near<<20))<<8)|level,p^(fan<<8)^(risk<<24)};
    }
    void observe(const Graph&g,const Flow&x,int credit){
        auto codes=keys(g,x);
        for(int k=0;k<10;++k){
            auto&y=map[k][codes[k]];
            ++y.hits;y.saved+=credit;
        }
    }
    double blend(const array<U,10>&codes,int k,double prior)const{
        double mass=24,result=mass*prior;
        for(int j=k;j<k+2;++j){
            auto it=map[j].find(codes[j]);
            if(it==map[j].end())continue;
            auto&r=it->second;
            double w=min(1.,(j==k?16.:48.)/r.hits);
            mass+=w*r.hits;result+=w*r.saved;
        }
        return result/mass;
    }
};
void flight(Graph&g,const char*name,int warm){
    bool future=bool(getenv("FUTURE"));int budget=getenv("BUDGET")?atoi(getenv("BUDGET")):10;
    Impact v(g.n+1);
    impact(g,1,warm,v,false);impact(g,warm+1,g.n,v,false);
    Agent agent;agent.pc.train(g,warm,v);
    Children collect(g);
    vector<Flow>obs;
    int n=0,b=0,e=0;
    for(int i=1;i<=g.n;++i)if(g.recs[i].lat>4){
        auto x=collect.see(i,future);
        if(i<=warm)agent.observe(g,x,v[i]);
        else{obs.push_back(x);++n;b+=x.branch>0;e+=x.wrong>0;}
    }
    const char*labels[]={"random","pc","age","state","fan","risk","mixed","error","errorfirst","credit","post","boost","boostpc"};
    vector<Time>tmp=g.times;
    int total=accumulate(v.begin()+warm+1,v.end(),0);
    for(int q=0;q<(getenv("POST")?13:10);++q){
        array<vector<Rated>,256>bank;
        for(auto&x:obs){
            int i=x.index;
            auto&r=g.recs[i];
            auto z=agent.keys(g,x);double p=agent.pc.at(r);
            double a=agent.blend(z,0,p),f=agent.blend(z,2,a);
            double score=q==0?0:q==1?p:q==2?-x.distance:q==3?a:q==4?f:q==5?agent.blend(z,4,f):
                q==6?agent.blend(z,8,f):q==7?agent.blend(z,6,f):q==8?(x.wrong?1000:0)+f:q==9?v[i]:q==10?x.calibrated*1e6+a:q==11?a+x.calibrated*(discount(r)-a):p+x.calibrated*(discount(r)-p);
            bank[r.lat].push_back({score,scramble(i^173),i});
        }
        vector<pair<int,B>>ids;
        int sum=0,amount=0;
        for(auto&group:bank){
            int want=int(group.size())*budget/100;
            partial_sort(group.begin(),group.begin()+want,group.end(),[](auto&a,auto&b){return a.score==b.score?a.order>b.order:a.score>b.score;});
            for(int j=0;j<want;++j){
                int i=group[j].pos;ids.emplace_back(i,g.recs[i].lat);
                sum+=v[i];int d=discount(g.recs[i]);amount+=d;g.recs[i].lat-=d;
            }
        }
        for(int i=warm+1;i<=g.n;++i)tmp[i]=g.step(i,tmp);
        int joint=g.times[g.n].ret-tmp[g.n].ret;
        assert(joint>=0);
        for(auto [i,z]:ids)g.recs[i].lat=z;
        cout<<name<<','<<g.n-warm<<','<<labels[q]<<','<<budget<<','<<g.times[g.n].ret-g.times[warm].ret<<','<<total<<','<<ids.size()<<','<<amount<<','<<sum<<','<<joint<<','<<n<<','<<b<<','<<e<<'\n';
    }
}
}
