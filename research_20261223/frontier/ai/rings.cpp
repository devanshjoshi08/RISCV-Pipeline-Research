#include "ai.hh"
#include <climits>
#include <cstring>
#include <cmath>
using I=int64_t;
constexpr int slots=4;
struct Ref{U pc;I line;int t;bool wr;};
struct History {
    int tag=-1, run=0;
    I last=0,stride=0;
};
struct Ring{
    I base=0,head=0,span=0;
    int t=0,generation=0;
    bool live(int n)const{return span&&n-t<=256;}
    void start(I line,I length,int now){
        base=head=line;span=length;t=now;generation=(generation+1)&7;
    }
    bool match(I line,I length,int now)const{
        return live(now)&&length==span&&abs(base-line)<=4;
    }
    I difference(I line)const{
        I d=line-head;
        if(d<-span/2)d+=span;
        return d;
    }
    I next(I line)const{
        I d=line-head;
        return d<=0?d+span:d;
    }
};
struct Detector{
    History watch[64];
    Ring ring[slots];
    int score=0,owners=0,eligible=0,changed=0;
    int inspect(const Ref&a){
        I x=a.line;int t=a.t;
        if(a.wr)return -1;
        int tag=int(a.pc&4095);auto&w=watch[(a.pc^(a.pc>>6)^(a.pc>>12))&63];
        I difference=x-w.last;
        if(w.tag==tag&&w.run>=6&&difference<0&&difference>=-16384&&w.stride>0&&w.stride<=4){
            I length=w.stride-difference;
            if(length>=16){
                int id=0;
                for(int k=0;k<slots;k++){
                    auto&r=ring[k];
                    if(r.match(x,length,t)){id=k;break;}
                    if(r.t<ring[id].t)id=k;
                }
                auto&r=ring[id];
                if(!r.match(x,length,t)){r.start(x,length,t);changed++;}
                else {r.head=x;r.t=t;}
            }
        }
        w.run=w.tag==tag&&difference==w.stride?min(7,w.run+1):1;
        w.last=x;w.stride=difference;w.tag=tag;
        int id=-1;I best=6;
        for(int k=0;k<slots;k++){
            auto&r=ring[k];
            if(!r.live(t)||x<r.base-4||x>r.base+r.span+8)continue;
            I d=abs(r.difference(x));
            if(d<best){best=d;id=k;}
        }
        if(id>=0){
            auto&r=ring[id];
            if(x>=r.base+r.span+4){r.start(r.base+r.span,r.span,t);changed++;}
            if(x>=r.head||r.difference(x)>0)r.head=x;
            r.t=t;
        }
        return id;
    }
    int live(int t)const{
        int live=0;for(auto&r:ring)live+=r.live(t);return live;
    }
};
struct Line{
    I line=-1;
    int t=0,id=-1,gen=0;
    bool dirty=false;
};
enum Policy {LRU,MRUG,SHIFT,GUARD,DIST,ORDER,OLD,SHIFT17,SINGLE,END};
const char*names[]={"lru","mru16","stream","stream16","coordinate","coordinate16","streamlru","stream1","single16"};
struct CacheModel {
    vector<array<Line,8>>s;
    int miss=0,wr=0,wb=0,usage=0;
    Policy mode;
    explicit CacheModel(int kb,Policy p):s(kb*2),mode(p){}
    I rank(const Ref&a,const Detector&d,const Line&b)const{
        if(b.line<0)return 1LL<<55;
        I age=a.t-b.t;
        if(mode==LRU)return age;
        int guard=mode==SHIFT||mode==DIST?0:mode==SHIFT17?1:16;
        if(guard&&age<=guard)return age-(1LL<<34);
        if(mode==MRUG)return -age;
        if(b.id<0)return (1LL<<36)+age;
        auto&r=d.ring[b.id];
        if(!r.live(a.t)||r.generation!=b.gen)return (1LL<<36)+age;
        if(mode==DIST||mode==ORDER)return r.next(b.line);
        return r.span*(1LL<<20)+(mode==OLD?age:-age);
    }
    void at(const Ref&a,const Detector&d,int owner,bool active,bool score){
        auto&v=s[a.line%s.size()]; Line*dest=nullptr; I best=LLONG_MIN;
        bool special=mode==MRUG||mode==SINGLE?(mode==MRUG||d.live(a.t)):active;
        for(auto&b:v){
            if(b.line==a.line){
                b.t=a.t;b.dirty|=a.wr;
                if(owner>=0){b.id=owner;b.gen=d.ring[owner].generation;}
                return;
            }
            I k=special?rank(a,d,b):-b.t;
            if(k>best){dest=&b;best=k;}
        }
        if(score){
            miss+=!a.wr;wr+=a.wr;wb+=dest->dirty;usage+=special;
        }
        *dest={a.line,a.t,owner,owner<0?0:d.ring[owner].generation,a.wr};
    }
};
#ifndef RING_LIB
int main(int argc,char**argv){
    assert(argc==6);
    int n=atoi(argv[3]),warm=atoi(argv[4]),width=atoi(argv[5]);
    Stream f(argv[1]);Rec r;
    Detector d;int refs=0,owned=0,dual=0;
    vector<CacheModel>cs;
    for(int kb:{32,64})for(int p=0;p<END;++p)cs.emplace_back(kb,Policy(p));
    for(int i=1;i<=n;++i){
        if(!f.read(r))throw runtime_error("short");
        auto emit=[&](U a,bool wr){
            if(!a)return;
            for(U x=a>>6;x<=((a+width-1)>>6);++x){
                Ref e{r.pc,I(x),i,wr};int owner=d.inspect(e);bool active=d.live(i)>=2;
                if(i>warm){++refs;owned+=owner>=0;dual+=active;}
                for(auto&c:cs)c.at(e,d,owner,active,i>warm);
            }
        };
        for(U a:r.rd)emit(a,false);
        for(U a:r.wr)emit(a,true);
    }
    for(auto&c:cs)cout<<argv[2]<<','<<width<<','<<c.s.size()/2<<','<<n-warm<<','<<refs<<','<<owned<<','<<dual<<','<<d.changed<<','<<names[c.mode]<<','<<c.miss<<','<<c.wr<<','<<c.wb<<','<<c.usage<<'\n';
}
#endif
