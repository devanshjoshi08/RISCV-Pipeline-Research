#include <array>
#include <vector>
#include <queue>
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <cstdlib>
#include <tuple>
using U=uint64_t;
struct Event {U seq,pc,tick,ex,pred,truth;};
struct Request {
    U tick,kind,seq,key,pred,truth;
    bool operator>(const Request& b)const{
        return std::tie(tick,kind,seq)>std::tie(b.tick,b.kind,b.seq);
    }
};
static int toward(int state,bool taken){
    return taken?std::min(state+1,3):std::max(state-1,0);
}
struct Lane {
    std::array<int,2048> counters;
    int mode,dis=0,err=0,fix=0,harm=0;
    void apply(const Request &r){
        int &z=counters[r.key];
        if(!r.kind){
            if(mode!=1)z=toward(z,r.pred);
        }else if(mode==1)z=toward(z,r.truth);
        else if(r.pred!=r.truth){
            if(mode==2)z=toward(z,r.truth);
            if(mode==3)z=toward(toward(z,r.truth),r.truth);
            if(mode==4&&z==int(1+r.pred))z=toward(z,r.truth);
            if(mode==5&&z==int(3*r.pred))z=toward(z,r.truth);
        }
    }
};
int main(int argc,char**argv){
    assert(argc==2);
    U warm=std::stoul(argv[1]);
    Event e;
    std::vector<Event> stream;
    while(fread(&e,sizeof e,1,stdin)){
        if(!stream.empty())assert(e.seq>stream.back().seq&&e.tick>=stream.back().tick);
        assert(e.pred<2&&e.truth<2&&(!e.ex||e.ex>=e.tick));
        stream.push_back(e);
    }
    assert(feof(stdin)&&stream.size()>warm);
    for(U lag:{1,2,4})for(U idx:{0,1}){
        std::priority_queue<Request,std::vector<Request>,std::greater<Request>> pending;
        Lane bank[6]{};
        for(int m=0;m<6;m++){bank[m].counters.fill(1);bank[m].mode=m;}
        U count=0,h=0;
        int wrong=0,early=0,tail=0;
        for(auto r:stream){
            while(!pending.empty()&&pending.top().tick<r.tick){
                auto u=pending.top();
                pending.pop();
                // kind 2 is truth-only training before the slow write.
                for(auto &l:bank)if(u.kind!=2||l.mode==1)l.apply(u);
            }
            U k=((r.pc>>2)^(idx?h:0))&2047;
            if(++count>warm){
                wrong+=r.pred!=r.truth;
                early+=r.ex&&r.ex<r.tick+lag&&r.pred!=r.truth;
                tail+=!r.ex;
                for(auto &l:bank){
                    U f=l.counters[k]>=2;
                    l.dis+=f!=r.pred;
                    l.err+=f!=r.truth;
                    l.fix+=f!=r.truth&&r.pred==r.truth;
                    l.harm+=f==r.truth&&r.pred!=r.truth;
                }
            }
            pending.push({r.tick+lag,0,r.seq,k,r.pred,r.truth});
            if(r.ex)pending.push({r.ex,r.ex>=r.tick+lag?1u:2u,r.seq,k,r.pred,r.truth});
            h=((h<<1)|r.pred)&255;
        }
        for(auto &l:bank){
            assert(l.dis==l.fix+l.harm&&l.err==wrong+l.fix-l.harm);
            printf("%u,%u,%d,%u,%d,%d,%d,%d,%d,%d,%d\n",(unsigned)lag,(unsigned)idx,l.mode,(unsigned)(count-warm),wrong,early,tail,l.dis,l.err,l.fix,l.harm);
        }
    }
}
