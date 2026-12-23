#pragma once
#include "../../branches/timing.h"
#ifdef GRAPH_INPUT
#include "../aliases/profile.hh"
inline u64 mix(u64 x){
    x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);
}
#else
#include "../../memory/cbp.h"
#endif
#include <numeric>
#include <bit>
using namespace std;
struct Feeder{
    u64 pc=0,ea=0;
    u32 id=0,issue=0,done=0,depth=0;
#ifdef PRIOR
    u32 prior=0;
    u64 actual=0; // only for reporting
#endif
};
constexpr u32 A[]={2,5,17,67};
constexpr int H=size(A);
constexpr const char* labels[]={"pc","load","offset","pageoff","history","line","addr","page"};
constexpr int K=size(labels);
struct Event{
    u64 pc,history;Feeder l;
    u32 f,x,id;
    bool wrong,pred,roi;u32 ret;
    u32 trigger(int j)const{return max(f+4,l.issue+A[j]);}
    bool gate(int j)const{return trigger(j)<l.done&&trigger(j)<x;}
    int span(int j)const{return max(0,int(x)-int(trigger(j))-2);}
    u64 key(int k)const{
        #ifdef GRAPH_INPUT
        u64 base=mix(pc^(u64(pred)<<63));
#else
        u64 base=mix(pc|u64(pred));
#endif
        if(!k)return base;
        u64 p=base^rotl(mix(l.pc),21);
        switch(k){
            case 1:return p;
            case 2:return p^mix(l.ea&63);
            case 3:return p^mix(l.ea&4095);
            case 4:return p^mix(history&15);
            case 5:return p^mix(l.ea>>6);
            case 6:return p^mix(l.ea);
            case 7:return p^mix(l.ea>>12);
            default:abort();
        }
    }
};
struct OverrideBias{
    u32 n=0,m=0;
    void update(bool wrong){n++;m+=wrong;}
    bool flip()const{return n>=8&&3*m>=2*n;}
};
struct History{
    OverrideBias all;
    OverrideBias longonly;
    int64_t hindsight=0;
    u32 support=0;
};
struct Score{
    u64 asked=0,miss=0,covered=0,act=0,fix=0,breaks=0,earned=0,lost=0,late=0;
    void score(const Event&e,int h,bool flip){
        asked++;miss+=e.wrong;int span=e.span(h);
        if(e.wrong)covered+=span;
        if(!flip)return;
        act++;if(!span){late++;return;}
        if(e.wrong){fix++;earned+=span;}
        else{breaks++;lost+=span;}
    }
};
struct Batch{vector<Event> events;u64 miss,cost;};
#ifdef GRAPH_INPUT
#include "x86.inc"
#else
Batch collect(int argc,char**argv){
    assert(argc==6);Reader rdr(argv[1],160u<<20);constexpr int N=2400000;
    Feeder reg[66];
#ifdef PRIOR
    unordered_map<u64,u32> word,line,writes,wlines;
    auto before=[](auto&t,u64 addr,u32 stage)->u32{auto p=t.find(addr);return p!=t.end()&&p->second<stage;};
#endif
    u64 expected=0,hist=0,cond=0,miss=0,cost=0,invalid=0;
    Inst a;Timed e;
    vector<Event> events;u32 ret=0;
    for(u32 i=1;i<=N;i++){
        assert(rdr.next(a));
        if(a.pc!=expected){fill_n(reg,66,Feeder{});hist=0;}
        expected=a.branch()?a.target:a.pc+4;
        Feeder last{},self{};
        for(u32 j=0;j<a.nin;j++){
            auto w=reg[a.src[j]];
            if(w.id>last.id&&i-w.id<=128&&w.depth<8)last=w;
        }
        if(last.id)last.depth++;
        do{
            assert(fread(&e,sizeof(e),1,stdin)==1&&e.pc==a.pc);
            ret=max(ret,e.x());
            if(a.scalar()&&e.load()&&e.token(3)==a.dst[a.first()]){
                assert(!self.id&&a.ea==e.addr);
                self={a.pc,a.ea,i,e.issue(),e.x(),0};
#ifdef PRIOR
                auto stamp=self.issue+2;
                self.prior=before(word,a.ea,stamp)+2*before(line,a.ea>>6,stamp)+4*before(writes,a.ea,stamp)+8*before(wlines,a.ea>>6,stamp);
                self.actual=a.value[a.first()];
#endif
            }
        }while(!e.end());
#ifdef PRIOR
        if(a.load()||a.store()){
            word.try_emplace(a.ea,ret);line.try_emplace(a.ea>>6,ret);
            if(a.store()){writes.try_emplace(a.ea,ret);wlines.try_emplace(a.ea>>6,ret);}
        }
#endif
        if(a.type==3){
            bool roi=i>400000;if(roi){cond++;miss+=e.miss();cost+=e.cost;}
            if(last.id){
                events.push_back({a.pc,hist,last,e.f(),e.x(),i,e.miss(),e.pred(),roi,ret});
                // A conflicting actual issue schedule would undermine the causal labeling.
                invalid+=last.done>e.x();
            }
            hist=(hist<<1)|a.taken;
        }
        if(a.type!=0&&a.type!=7)last={};
        for(u32 j=0;j<a.nout;j++)if(a.dst[j]!=65){
            reg[a.dst[j]]=(a.scalar()&&int(j)==a.first())?self:last;
        }
    }
    assert(!rdr.next(a)&&fgetc(stdin)==EOF&&feof(stdin)&&!ferror(stdin));
    assert(cond==strtoull(argv[3],nullptr,10)&&miss==strtoull(argv[4],nullptr,10)&&cost==strtoull(argv[5],nullptr,10));
    assert(!invalid);
    return {std::move(events),miss,cost};
}
#endif
