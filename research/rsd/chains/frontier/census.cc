#include "timing.hpp"
int main(){
    I last[256]{},arch=0,cond=0,wrong=0,charged=0;
    Event e;
    v.reserve(3600000);
    while(fread(&e,sizeof e,1,stdin)){
        I n=v.size();
        bool unknown=false;
        std::array<I,3> src{};
        for(I j=0;j<3;j++){
            I z=e.reg(j);
            if(z<65){
                src[j]=last[z];
                unknown|=!last[z];
            }
        }
        v.push_back({e,src,unknown});
        if(e.reg(3)<65)last[e.reg(3)]=n;
        arch+=e.end();
        if(e.kind()!=3||arch<=400000)continue;
        assert(e.end());
        cond++;
        if(!e.cost)continue;
        assert(e.ex()>e.fetch() && e.ex()-e.fetch()<=e.cost);
        charged+=e.cost;
        wrong++;
        I parent=latest(n),p=parent,depth=0;
        while(p&&!v[p].e.load()&&v[p].e.ex()>e.fetch()+4) {
            if(++depth>=1024)break;
            p=latest(p);
        }
        bool critical=p&&v[p].e.load()&&v[p].e.ex()>e.fetch()+4;
        auto &m=v[critical?p:0].e;
        Slice early(e.fetch()),s(e.fetch()+4);
        for(auto a:{&early,&s}){
            a->bad=unknown;
            for(auto id:src)a->visit(id);
        }
        bool one=s.type()==2;
        I oneid=one?*s.memory.begin():0;
        bool relevant=one&&v[oneid].e.ex()<=e.ex();
        I lead=relevant?e.ex()-v[oneid].e.ex():0;
        // Hypothetical two-tick compare and delivery, after all suffix transforms.
        I ready=relevant?std::max(v[oneid].e.ex(),e.fetch()+4+I(s.ops.size())):e.ex();
        I room=e.ex()>ready+2?e.ex()-ready-2:0;
        I caused=std::max(e.fetch()+10,v[parent].e.ex());
        printf("%u,%u,%u,%u,%u,%u,%u,%u,%d,%d,%zu,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",
            n-1,arch,e.fetch(),e.ex(),I(e.cost),v[parent].e.ex(),e.issue(),caused,early.type(),s.type(),s.ops.size(),
            I(critical),depth,m.fetch(),m.issue(),m.ex(),oneid?n-oneid:0,lead,room,
            e.reg(0),e.reg(1),e.reg(2));
    }
    assert(feof(stdin)&&arch==2400000);
    fprintf(stderr,"%u %u %u\n",cond,wrong,charged);
}
