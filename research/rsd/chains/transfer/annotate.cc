// Rebuild only merge and longest, retaining prior null labels and all matching instances.
#include "../leverage/cone.hpp"
#include <unordered_map>
struct Token { I id,adv; };
struct Prev { I ex=0, merged=0, longest=0; };
static std::vector<Token> labels(1);
static I duration(I i){ return v[i].e.ex()-v[i].e.issue(); }
static Token step(I i){
    auto &e=v[i].e;
    auto t=labels[latest(i)];
    I limit=e.fetch()+10;
    for(I s:v[i].src){
        I shifted=v[s].e.ex()-(labels[s].id==t.id?labels[s].adv:0);
        limit=std::max(limit,shifted);
    }
    I inherited=e.avail()-limit;
    if(e.load()&&duration(i)>4&&duration(i)-4>=inherited)return {i,duration(i)-4};
    return {inherited?t.id:0,inherited};
}
int main(){
    std::unordered_map<U,std::vector<Prev>> lastMiss;
    I reg[65]{},arch=0;
    v.reserve(3800000);labels.reserve(3800000);
    Event e;
    while(fread(&e,sizeof e,1,stdin)){
        I n=v.size();
        Item q{e,{},false};
        for(I j=0;j<3;j++)if(e.reg(j)<65)q.src[j]=reg[e.reg(j)];
        v.push_back(q);
        labels.push_back(step(n));
        if(e.reg(3)<65)reg[e.reg(3)]=n;
        arch+=e.end();
        if(e.kind()!=3||!e.cost||e.ex()-e.fetch()<32)continue;
        auto &history=lastMiss[e.pc];
        auto it=std::lower_bound(history.begin(),history.end(),e.fetch(),[](Prev a,I b){return a.ex<b;});
        Prev old=it==history.begin()?Prev{}:*(it-1);
        assert(history.empty()||history.back().ex<=e.ex());
        assert(!old.ex||old.ex<e.fetch());
        std::vector<I> path;
        I longest=0;
        for(I k=latest(n);k&&v[k].e.ex()>e.fetch()+4;k=latest(k)){
            if(!v[k].e.load())continue;
            path.push_back(k);
            if(!longest||duration(k)>duration(longest))longest=k;
        }
        if(arch>400000){
            Cone c(n);
            assert(!c.saving(Cone::NATIVE));
            I reason=!old.ex?0:old.merged?4:!old.longest?1:duration(old.longest)<=4?2:3;
            printf("%u,%u,%u",n-1,reason,I(path.size()));
            for(auto choice:{std::pair<I,I>{old.merged,labels[n].id},{old.longest,longest}}){
                I prior=choice.first,now=choice.second,nearest=0,count=0,upper=0;
                for(I k:path)if(prior&&v[k].e.pc==v[prior].e.pc){
                    if(!nearest)nearest=k;
                    count++;
                    upper=std::max(upper,c.saving(Cone::SINGLE,k));
                }
                printf(",%u,%u,%u,%u,%u,%u,%u",now?c.saving(Cone::SINGLE,now):0,
                       I(prior!=0),I(nearest!=0),nearest?c.saving(Cone::SINGLE,nearest):0,
                       I(nearest&&nearest==now),count,upper);
            }
            putchar('\n');
        }
        history.push_back({e.ex(),labels[n].id,longest});
    }
    assert(feof(stdin)&&arch==2400000);
}
