#pragma once
#include <bit>
namespace audit {
struct Arrival {
    U line=0,pc=0,mask=0,start=0,last=0;
    int birth=0,init=-1,first=0,count=0,stores=0,now=0,wait=0;
    int next=0,uses=0,writes=0,out=0;
    bool diverse=false;
    bool eligible()const{return count>0&&!stores;}
};
struct Event{int id,n,retired;bool fill,write;};
struct Events{
    std::unordered_map<U,Arrival> pendinglist;
    std::array<std::array<int,8>,64> live;
    std::vector<Arrival> arrivals;
    std::vector<Event> events;
    Events(){for(auto &row:live)row.fill(-1);}
    void pending(U line,U pc,U bytes,bool write,int n,int tick){
        auto &r=pendinglist[line];
        if(r.init<0){r.line=line;r.init=n;r.pc=pc;r.start=bytes;r.birth=tick;}
        if(write)r.stores++;
        else{r.count++;r.mask|=bytes;r.last=pc;r.diverse|=pc!=r.pc;}
    }
    void install(U line,int tick,int n){
        auto i=pendinglist.find(line);assert(i!=pendinglist.end());
        Arrival r=i->second;pendinglist.erase(i);assert(r.init==n);
        r.now=tick;r.wait=tick-r.birth;
        auto &set=live[line&63];
        int id=arrivals.size(),old=set.back();
        if(old>=0)arrivals[old].out=tick;
        for(int k=7;k>0;--k)set[k]=set[k-1];
        set[0]=id;arrivals.push_back(r);events.push_back({id,n,old,true,r.stores>0});
    }
    void use(U line,int n,bool write,int tick){
        auto &set=live[line&63];
        int k=0;while(k<8&&set[k]>=0&&arrivals[set[k]].line!=line)++k;
        assert(k<8&&set[k]>=0);int id=set[k];auto&e=arrivals[id];
        if(!e.next)e.next=tick;
        e.uses++;e.writes+=write;
        for(;k>0;--k)set[k]=set[k-1];set[0]=id;events.push_back({id,n,-1,false,write});
    }
};
}
