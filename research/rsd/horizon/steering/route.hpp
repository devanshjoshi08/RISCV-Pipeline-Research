#pragma once
#include <algorithm>
#include <array>
#include <unordered_map>
#include <vector>
#include <cstdint>
#include <cstdlib>
#include <cassert>
#include <iostream>
#ifdef NDEBUG
#error Assertions required
#endif
struct LiveRouter {
    using U=uint64_t;
    struct Slot {U tag=0;int score=0;};
    struct Ticket {U pc,t;bool base,final,out,meas;};
    unsigned mode=std::atoi(std::getenv("MODE")),warm=std::atoi(std::getenv("SKIP"));
    std::array<Slot,256> slots{};
    std::unordered_map<U,Ticket> pending;
    std::vector<U> selected;
    unsigned n=0,tokens=0,uses=0,flips=0,fix=0,harm=0,wrong=0,basewrong=0,
             first=0,updates=0,evicts=0,sat=0;
    void refresh(){
        std::vector<Slot> order;
        for(auto &s:slots){
            if(s.score>0)order.push_back(s);
            s.score/=2;
        }
        std::sort(order.begin(),order.end(),[](auto a,auto b){
            if(a.score!=b.score)return a.score>b.score;
            return a.tag<b.tag;
        });
        selected.clear();
        for(auto &s:order)if(selected.size()<16)selected.push_back(s.tag);
        tokens=512;
    }
    bool ask(U seq,U pc,U tick,bool base,bool final){
        if(!(n%4096))refresh();
        bool use=mode==0;
        if(mode>=2&&tokens&&std::find(selected.begin(),selected.end(),pc)!=selected.end()){
            tokens--;use=true;
        }
        bool answer=use?final:base,score=++n>warm;
        if(score){
            uses+=use;
            flips+=answer!=base;
            first+=base!=final;
        }
        auto x=pending.emplace(seq,Ticket{pc,tick,base,final,answer,score});
        assert(x.second);
        return answer;
    }
    void observe(U seq,U pc,bool pred,bool truth){
        auto r=pending.at(seq);
        assert(r.pc==pc&&r.out==pred);
        if(r.meas){
            wrong+=r.out!=truth;
            basewrong+=r.base!=truth;
            fix+=r.base!=truth&&r.out==truth;
            harm+=r.base==truth&&r.out!=truth;
        }
    }
    void train(U seq,U pc,U tick,bool pred,bool truth){
        auto r=pending.at(seq);
        pending.erase(seq);
        assert(r.pc==pc&&r.t<=tick&&r.out==pred);
        if(mode<=1)return;
        int impact=mode<4?int(r.base!=truth):int(r.base!=truth)-int(r.final!=truth);
        if(!impact)return;
        if(mode&1)impact*=int(std::min<U>(32767,tick-r.t));
        if(!impact)return;
        U h=pc>>2;
        h^=h>>32;h^=h>>16;h^=h>>8;
        Slot &s=slots[h&255];
        if(s.tag!=pc){
            evicts+=r.meas&&s.score!=0;
            s.tag=pc;s.score=0;
        }
        int next=s.score+impact;
        s.score=std::clamp(next,-32768,32767);
        sat+=r.meas&&s.score!=next;
        updates+=r.meas;
    }
    void finish(){
        assert(flips==fix+harm&&basewrong==wrong+fix-harm);
        std::cerr<<"ROUTE "<<mode<<" "<<n-warm<<" "<<uses<<" "<<first<<" "<<flips<<" "<<fix<<" "<<harm
                 <<" "<<wrong<<" "<<basewrong<<" "<<updates<<" "<<evicts<<" "<<sat<<" "<<pending.size()<<"\n";
    }
};
static LiveRouter router;
