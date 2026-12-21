#include "../frontier/timing.hpp"
#include <unordered_map>
struct Key {U address; I size; bool operator==(const Key&b)const{return address==b.address&&size==b.size;}};
struct Hash {size_t operator()(const Key&k)const{return std::hash<U>{}(k.address*17+k.size);}};
struct Prior {I last,store;};
std::vector<Prior> prior(1);
std::unordered_map<Key,I,Hash> seen;
std::unordered_map<U,I> writes;
bool scalar(Event e){return e.load()&&e.end()&&e.reg(5)==0&&e.reg(3)<32&&e.reg(7)<=8&&e.reg(7)>0;}
static I state(I id,I deadline,bool same){
    auto &e=v[id].e;
    if(!id||!scalar(e))return 0;
    if(e.issue()+1>deadline)return 1;
    bool found=false;
    for(I p=prior[id].last;p;p=prior[p].last){
        auto &old=v[p].e;
        if(same&&old.pc!=e.pc)continue;
        if(p<prior[id].store)return 3;
        found=true;
        if(old.ex()>deadline)continue;
        return old.val==e.val?5:4;
    }
    return found?2:6;
}
int main(){
    I last[256]{},arch=0;
    Event e;
    v.reserve(3600000);prior.reserve(3600000);
    while(fread(&e,sizeof e,1,stdin)){
        I n=v.size();
        bool unknown=false;
        std::array<I,3> src{};
        for(I j=0;j<3;j++)if(e.reg(j)<65){
            src[j]=last[e.reg(j)];unknown|=!src[j];
        }
        v.push_back({e,src,unknown});
        if(e.reg(3)<65)last[e.reg(3)]=n;
        Prior t{};
        if(scalar(e)){
            I &k=seen[{e.addr,e.reg(7)}];
            t.last=k;k=n;
            for(I j=0;j<e.reg(7);j++){
                auto w=writes.find(e.addr+j);
                if(w!=writes.end())t.store=std::max(t.store,w->second);
            }
        }
        if((e.fields>>50)&1)for(I j=0;j<e.reg(7);j++)writes[e.addr+j]=n;
        prior.push_back(t);
        arch+=e.end();
        if(e.kind()!=3||!e.cost||arch<=400000||e.ex()-e.fetch()<32)continue;
        I p=latest(n);
        while(p&&!v[p].e.load()&&v[p].e.ex()>e.fetch()+4)p=latest(p);
        if(!(p&&v[p].e.load()&&v[p].e.ex()>e.fetch()+4))p=0;
        auto &m=v[p].e;
        I deadline=e.ex()-8;
        Slice s(e.fetch()+4);
        s.bad=unknown;
        for(auto a:src)s.visit(a);
        bool pair=s.type()==3&&s.memory.size()==2;
        I x=0,y=0;
        if(pair){x=*s.memory.begin();y=*s.memory.rbegin();}
        auto &a=v[x].e;
        auto &b=v[y].e;
        I z=p,chain=0,slow=0,began=0,upstream=0;
        // Walk to an older load along the latest register dependency.
        // A load's register inputs do not include SQ forwarding dependence.
        while(z&&v[z].e.ex()>e.fetch()+4){
            auto &r=v[z].e;
            if(r.load()){
                chain++;
                began+=r.issue()+1<=e.fetch()+4;
                if(r.ex()-r.issue()>=16){
                    slow++;
                    if(z!=p)upstream=1;
                }
            }
            z=latest(z);
        }
        printf("%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",
            n-1,e.fetch(),e.ex(),I(e.cost),unsigned(p!=0),m.fetch(),m.issue(),m.ex(),I(scalar(m)),
            state(p,deadline,false),state(p,deadline,true),chain,slow,began,upstream,
            I(pair),I(pair&&(a.addr>>6)==(b.addr>>6)),I(pair&&a.ex()==b.ex()),a.ex(),b.ex(),
            state(x,deadline,false),state(y,deadline,false),state(x,deadline,true),state(y,deadline,true));
    }
    assert(feof(stdin)&&arch==2400000);
}
