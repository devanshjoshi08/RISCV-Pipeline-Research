// Offline. Lookups see pre-edge rows. Only allocation events change ownership.
#include <array>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <algorithm>
#include <unordered_map>
using U=unsigned long long;
struct Read {
    unsigned tick,pc,provider,flags;
    U keys;
    bool loop;
    unsigned key(int bank)const{return (keys>>(17*(bank-1)))&131071u;}
};
struct Allocation {
    unsigned tick,bank,row,tag,old,sign,pc;
};
struct Entry {
    unsigned tick=0,tag=0,pc=0,wins=0,save=0,sign=0;
};
struct Counts {
    unsigned alloc=0,evictions=0,unused=0,no_save=0,resident=0,live_unused=0;
    unsigned wins=0,implicit=0,active=0,unique=0,help=0,harm=0,same=0,first_used=0;
};
struct Option {
    unsigned candidates=0,same=0,same_wrong=0,wrong=0,save=0,harm=0,blocked=0,flips=0;
    unsigned free_wrong=0,free_save=0,free_harm=0;
    // At most one allocation per service tick across all three banks.
    std::unordered_map<unsigned,int> costs;
    unsigned first_wrong=0,first_save=0,first_harm=0;
    void count(const Entry* e,const Read& r) {
        if(!e)return;
        const bool y=r.flags&1,delivered=r.flags&2,base=r.flags&8;
        bool miss=y!=delivered,ok=e->sign==y;
        candidates++;wrong+=miss;blocked+=r.loop;
        same+=e->pc==r.pc;same_wrong+=e->pc==r.pc&&miss;
        save+=miss&&ok;harm+=!miss&&!ok;flips+=base!=delivered;
        if(!r.loop){
            auto result=costs.emplace(e->tick,0);
            if(result.second){
                first_wrong+=miss;
                first_save+=miss&&ok;
                first_harm+=!miss&&!ok;
            }
            result.first->second+=int(!miss&&!ok)-int(miss&&ok);
            free_wrong+=miss;free_save+=miss&&ok;free_harm+=!miss&&!ok;
        }
    }
    void report(const char *m) const{
        unsigned oracle=0,worst=0,good=0,bad=0;
        int sum=0;
        for(const auto& item:costs){
            int v=item.second;
            sum+=v;
            if(v<0){good++;oracle-=v;}
            if(v>0){bad++;worst=std::max(worst,unsigned(v));}
        }
        assert(sum==int(free_harm)-int(free_save));
        printf("episodes,%s,%u,%zu,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",m,candidates-blocked,costs.size(),
            first_wrong,first_save,first_harm,free_save-first_save,free_harm-first_harm,good,bad,oracle,worst);
        assert(save<=wrong && harm<=candidates-wrong && flips<=blocked);
        printf("directory,%s,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",m,candidates,same,same_wrong,wrong,save,harm,blocked,flips,free_wrong,free_save,free_harm);
    }
};
unsigned recompute(unsigned pc,U h,unsigned w,unsigned mode){
    unsigned a=(pc^(pc>>8)^(pc>>16))&255,t=pc&511;
    for(unsigned i=0;i<w;i++){
        a^=((h>>i)&1)<<(i%8);
        t^=(((h>>i)^(h>>((i+1)%w)))&1)<<(i%9);
    }
    bool flag=mode==2?(h>>w)&1:(((h^(h>>w))&((1u<<w)-1))==0);
    if(flag&&mode){
        if(mode!=3)a^=128;
        if(mode!=4)t^=256;
    }
    return a*512+t;
}
int main(int argc,char**argv){
    assert(argc==4);
    unsigned mode=atoi(argv[1]);assert(mode<=4);
    auto clean=fopen(argv[2],"wb"),served=fopen(argv[3],"wb");assert(clean&&served);
    std::vector<Read> requests;
    std::vector<Allocation> events;
    std::unordered_map<unsigned,unsigned> selected;
    char line[1024];unsigned prev=0,regular=0,errs=0,disagree=0,n=0;
    while(fgets(line,sizeof line,stdin)){
        if(!strncmp(line,"A ",2)){
            Allocation e{};
            assert(sscanf(line,"A %x %x %x %x %x %x %x",&e.tick,&e.bank,&e.row,&e.tag,&e.old,&e.sign,&e.pc)==7);
            assert(e.bank>0&&e.bank<=3&&e.row<256&&e.tag<512&&e.sign<=1);
            assert(events.empty()||events.back().tick<e.tick);
            events.push_back(e);
        }else if(!strncmp(line,"Y ",2)){
            unsigned t;assert(sscanf(line,"Y %x",&t)==1);
            assert(selected.emplace(t,1).second);
        }else if(!strncmp(line,"L ",2)){
            unsigned service;U hist;
            Read r{};
            assert(sscanf(line,"L %x %x %x %llx %x %x %llx",&service,&r.tick,&r.pc,&hist,&r.provider,&r.flags,&r.keys)==7);
            assert(r.tick<service&&service>prev&&r.provider<=5&&r.flags<256&&r.keys<(1ULL<<51));
            prev=service;n++;
            for(int k=1;k<=3;k++)assert(r.key(k)==recompute(r.pc,hist,2u<<k,mode));
            if(r.flags&16){
                regular++;errs+=bool(r.flags&2)!=bool(r.flags&1);
                requests.push_back(r);
            }
            if(r.flags&16)requests.back().loop=selected.count(service);
            if(r.flags&16){
                const bool flip=bool(r.flags&2)!=bool(r.flags&8);
                if(flip){assert(requests.back().loop);disagree++;}
            }
            if(mode<=1)fprintf(served,"Q %s",line+20);
        }else{
            fputs(line,clean);
            if(mode<=1)fputs(line,served);
        }
    }
    assert(fclose(clean)==0&&fclose(served)==0);
    std::stable_sort(requests.begin(),requests.end(),[](auto& a,auto& b){return a.tick<b.tick;});
    Entry live[4][256]{},victim[4][256]{},slot{};
    unsigned slotRow=0,slotID=0;
    std::array<std::unordered_map<unsigned,Entry>,4> directory;
    Counts counts[4];Option last,any,one;
    auto allocate=[&](Allocation e){
        auto& s=counts[e.bank];s.alloc++;
        auto& prev=live[e.bank][e.row];
        assert(prev.tag==e.old);
        if(prev.tick){
            s.evictions++;s.unused+=!prev.wins;s.no_save+=!prev.save;
            prev.sign=e.sign;
            victim[e.bank][e.row]=prev;
            directory[e.bank][e.row*512+prev.tag]=prev;
            if(e.old){slot=prev;slotRow=e.row;slotID=e.bank;}
        }
        prev=Entry{e.tick,e.tag,e.pc,0,0,0};
    };
    size_t next=0;
    unsigned enabled=0;
    for(const Read& r:requests){
        while(next<events.size()&&events[next].tick<r.tick)allocate(events[next++]);
        enabled+=r.loop;
        const Entry *l=nullptr,*a=nullptr,*o=nullptr;
        for(unsigned k=1;k<=3;k++){
            unsigned id=r.key(k),row=id>>9,tag=id&511;
            auto& owner=live[k][row];
            if(k==r.provider){
                assert(owner.tag==tag);
                auto& s=counts[k];
                const bool y=r.flags&1,b=r.flags&8,d=r.flags&4;
                s.wins++;s.help+=b==y&&d!=y;s.harm+=b!=y&&d==y;
                if(!owner.tick)s.implicit++;
                else{
                    s.active++;s.same+=owner.pc==r.pc;
                    s.unique+=owner.wins==0;
                    s.first_used+=owner.wins==0&&owner.pc==r.pc;
                    owner.wins++;owner.save+=b==y&&d!=y;
                }
            }
            if(k<=r.provider)continue;
            assert(owner.tag!=tag);
            auto& v=victim[k][row];
            if(v.tick&&v.tag==tag)l=&v;
            auto it=directory[k].find(id);
            if(it!=directory[k].end())a=&it->second;
            if(slotID==k&&slotRow==row&&slot.tag==tag)o=&slot;
        }
        assert((!l&&!o)||a);
        last.count(l,r);any.count(a,r);one.count(o,r);
    }
    while(next<events.size())allocate(events[next++]);
    assert(enabled==selected.size());
    printf("requests,all,%u,%u,%u,%u,%u\n",n,regular,errs,enabled,disagree);
    for(unsigned k=1;k<=3;k++){
        auto& s=counts[k];
        for(auto& v:live[k])if(v.tick){s.resident++;s.live_unused+=!v.wins;}
        assert(s.alloc==s.resident+s.evictions&&s.alloc==s.unique+s.unused+s.live_unused);
        assert(s.wins==s.implicit+s.active);
        printf("bank,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",2u<<k,s.alloc,s.evictions,s.unused,s.no_save,s.resident,s.live_unused,s.wins,s.implicit,s.active,s.unique,s.help,s.harm,s.same,s.first_used);
    }
    last.report("row");any.report("all");one.report("slot");
}
