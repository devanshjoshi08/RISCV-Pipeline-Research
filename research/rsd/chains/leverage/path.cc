#include "cone.hpp"
int main(){
    I last[256]{},arch=0;
    Event e;
    v.reserve(3600000);
    while(fread(&e,sizeof e,1,stdin)){
        I n=v.size();
        bool unknown=false;
        std::array<I,3> src{};
        for(I j=0;j<3;j++)if(e.reg(j)<65){
            src[j]=last[e.reg(j)];unknown|=!src[j];
        }
        v.push_back({e,src,unknown});
        if(e.reg(3)<65)last[e.reg(3)]=n;
        arch+=e.end();
        if(e.kind()!=3||!e.cost||arch<=400000||e.ex()-e.fetch()<32)continue;
        Cone c(n);
        assert(c.saving(Cone::NATIVE)==0);
        I terminal=0,oldest=0;
        for(I p=latest(n);p&&v[p].e.ex()>c.start;p=latest(p))if(v[p].e.load()){
            if(!terminal)terminal=p;
            oldest=p;
        }
        I one=0,winner=0,inner=0,by=0,count=0;
        for(I p:c.candidate){
            I now=c.saving(Cone::SINGLE,p);
            if(now>=one){winner=p;one=now;}
            if(!c.term.count(p))inner=std::max(inner,now);
            if(v[p].e.issue()+1<=c.start){by=std::max(by,now);count++;}
        }
        I greedy=one;
        for(I p:c.candidate)greedy=std::max(greedy,c.saving(Cone::SINGLE,winner,p));
        I first=c.saving(Cone::SINGLE,terminal),back=c.saving(Cone::SINGLE,oldest);
        I front=c.saving(Cone::TERMINALS),up=c.saving(Cone::UPSTREAM),full=c.saving(Cone::ALLLOADS);
        I priority=c.saving(Cone::PRIORITY);
        assert(one>=first&&one>=back&&full>=greedy&&front>=first&&full>=front&&full>=up);
        printf("%u,%u,%zu,%zu,%zu,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",
          n-1,e.ex()-e.fetch(),c.nodes.size(),c.term.size(),c.candidate.size(),count,
          first,back,front,up,one,inner,by,greedy,full,priority);
    }
    assert(feof(stdin)&&arch==2400000);
}
