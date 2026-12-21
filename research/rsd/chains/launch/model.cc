#include "../credit/token.hpp"
enum Addr {Reuse,Stride,Stable,Either,Right,NumAddr};
enum Filter {Every,Direct,Slow,Merged,Coarse,Best,NumFilter};
const I rule[]={Count,Terminal,Longest,Merge,Quant,Perfect};
struct Stat {U requests=0,matches=0,events=0,ticks=0,helped=0,gain=0;};
Stat stats[NumFilter][NumAddr];
std::unordered_map<U,std::vector<I>> history;
std::unordered_map<U,I> trained;
std::vector<I> selected(1);
static_assert(NumAddr*NumFilter<=32);
static I bit(I f,I j){return 1u<<(f*NumAddr+j);}

static I forecast(I n,bool scored){
    auto &e=v[n].e;
    auto &h=history[e.pc];
    I i=h.size();
    auto available=[&](I k){return v[h[k]].e.issue()+1<e.fetch();};
    while(i&&!available(i-1))i--;
    auto at=[&](I k){return v[h[k]].e.addr;};
    bool last=i>0,stride=i>=2&&available(i-2);
    U a=last?at(i-1):0;
    U step=stride?a-at(i-2):0;
    bool steady=stride&&i>=3&&available(i-3)&&step==at(i-2)-at(i-3);
    U b=a+step*(h.size()+1-i);
    I asks[NumAddr]={I(last),I(stride),I(steady),I(last)+I(stride&&a/64!=b/64),1};
    bool ok=last&&a/64==e.addr/64,ok2=stride&&b/64==e.addr/64;
    bool correct[NumAddr]={ok,ok2,ok2&&steady,ok||ok2,true};
    I used=0,filters=trained[e.pc]|1u;
    for(I f=0;f<NumFilter;f++)if(filters&(1u<<f)){
        for(I j=0;j<NumAddr;j++){
            if(correct[j])used|=bit(f,j);
            if(scored){
                stats[f][j].requests+=asks[j];
                stats[f][j].matches+=correct[j];
            }
        }
    }
    h.push_back(n);
    return used;
}
static I advance(Cone &c,I mask){
    I i=0;
    for(auto &q:c.nodes){
        auto &e=v[q.n].e;
        I t=q.earliest;
        for(I dep:q.dep)t=std::max(t,c.times[dep]);
        I issue=t+q.wait;
        I end=issue+q.latency;
        if(selected[q.n]&mask){
            assert(e.load());
            end=std::min(end,std::max(issue+4,e.fetch()+2+q.latency));
        }
        assert(end<=e.ex());
        c.times[++i]=end;
    }
    return v[c.nodes.back().n].e.ex()-c.times.back();
}
int main(){
    I last[256]{},arch=0;
    Event e;
    v.reserve(3600000);tokens.reserve(3600000);selected.reserve(3600000);
    while(fread(&e,sizeof e,1,stdin)){
        I n=v.size();
        std::array<I,3> src{};
        for(I j=0;j<3;j++)if(e.reg(j)<65)src[j]=last[e.reg(j)];
        v.push_back({e,src,false});
        if(e.reg(3)<65)last[e.reg(3)]=n;
        tokens.push_back(label(n));
        while(!studying.empty()&&studying.front().ready<e.fetch()){
            auto &a=studying.front();
            for(I f=1;f<NumFilter;f++){
                I id=a.labels[rule[f]];
                if(id)trained[v[id].e.pc]|=1u<<f;
            }
            studying.pop_front();
        }
        bool scored=arch>=400000;
        selected.push_back(e.load()?forecast(n,scored):0);
        arch+=e.end();
        if(e.kind()!=3||!e.cost||e.ex()-e.fetch()<32)continue;
        assert(e.end());
        Cone c(n);
        Choices direct{};
        for(I p=latest(n);p&&v[p].e.ex()>c.start;p=latest(p)){
            if(!v[p].e.load())continue;
            if(!direct[Terminal])direct[Terminal]=p;
            if(!direct[Longest]||service(p)>service(direct[Longest]))direct[Longest]=p;
        }
        direct[Merge]=tokens[n][1].load;direct[Quant]=tokens[n][2].load;
        I best=0;
        for(I p:c.candidate){
            I now=c.saving(Cone::SINGLE,p);
            if(now&&now>=best){direct[Perfect]=p;best=now;}
        }
        assert(studying.empty()||studying.back().ready<=e.ex());
        studying.push_back({e.ex(),e.pc,direct});
        if(!scored)continue;
        assert(advance(c,0)==0);
        I g[NumFilter][NumAddr]{};
        for(I f=0;f<NumFilter;f++){
            for(I j=0;j<NumAddr;j++){
                I saved=g[f][j]=advance(c,bit(f,j));
                assert(saved<=g[Every][j]&&saved<=e.ex()-e.fetch());
                auto &s=stats[f][j];
                s.events++;s.ticks+=e.ex()-e.fetch();
                s.helped+=saved>0;s.gain+=saved;
            }
            assert(g[f][Stable]<=g[f][Stride]&&g[f][Stride]<=g[f][Either]);
            assert(g[f][Reuse]<=g[f][Either]&&g[f][Either]<=g[f][Right]);
        }
    }
    assert(feof(stdin)&&arch==2400000);
    for(auto &filters:stats)for(auto &s:filters)
        printf("%llu %llu %llu %llu %llu %llu\n",(unsigned long long)s.requests,(unsigned long long)s.matches,
               (unsigned long long)s.events,(unsigned long long)s.ticks,(unsigned long long)s.helped,(unsigned long long)s.gain);
}
