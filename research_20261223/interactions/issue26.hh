#pragma once
#include "link26.hh"
#include "cbp2016_tage_sc_l.h"
namespace issue {
using namespace links;
struct Op {
    int src[4]={-1,-1,-1,-1};
    int raw[4]={-1,-1,-1,-1};
    int target=-1,first=-1,leader=-1;
    int lat=1;
    bool load=false,store=false,cond=false,miss=false;
};
struct Capture {
    int width,rob,miss,penalty;
    std::vector<Ref> q;
    std::vector<Op> ops;
    std::vector<int> targets;
    Capture(const char*path,int total,int width_=6,int rob_=320,int miss_=120,int penalty_=12,bool fold=false):width(width_),rob(rob_),miss(miss_),penalty(penalty_),ops(total){
        q.reserve(total/2);targets.reserve(total/4);
        std::unordered_map<U,int> writers,leaders;
        Cache<64,8> l1;Cache<1024,8> l2;
        int reg[256];std::fill_n(reg,256,-1);
        U hist=0;int erase=0;
        auto &bp=cbp2016_tage_sc_l;bp.setup();
        Inst prev{};int kind=-1;
        iterate26(path,total,[&](const V2&v,int n){
            const auto&r=v.r;auto&o=ops[n];
            if(prev.br){
                if(kind==2){
                    bool pred=bp.predict(n-1,0,prev.ip);
                    bp.history_update(n-1,0,prev.ip,1,pred,prev.tk,r.ip);
                    bp.update(n-1,0,prev.ip,prev.tk,pred,r.ip);
                    ops[n-1].miss=pred!=bool(prev.tk);ops[n-1].cond=true;
                }else bp.TrackOtherInst(prev.ip,prev.brtype(),prev.tk,prev.tk,r.ip);
            }
            kind=v.kind;prev=r;
            bool stack=fold&&r.has(6,true)&&(r.br||r.wr[0]||r.rd[0]);
            for(int k=0;k<4;k++)if(r.src[k]&&r.src[k]!=26)o.src[k]=reg[r.src[k]];
            for(auto x:r.dst)if(x&&x!=26&&!(stack&&x==6))reg[x]=n;
            while(erase<q.size()&&q[erase].n+rob<n){
                auto &a=q[erase++];
                if(a.write)for(U x=a.ea;x<a.ea+a.size;x++){
                    auto it=writers.find(x);if(it!=writers.end()&&it->second==a.n)writers.erase(it);
                }
            }
            for(int k=0;k<6;k++){
                bool wr=k>=4;
                U ea=wr?r.wr[k-4]:r.rd[k];if(!ea)continue;
                int bytes=wr?v.ws[k-4]:v.rs[k];U val=0;
                if(bytes<=8)memcpy(&val,wr?v.wv[k-4]:v.rv[k],bytes);
                bool cold=!l1.access(ea>>6);bool far=cold&&!l2.access(ea>>6);
                if(cold)leaders[ea>>6]=wr?-1:n;
                else if(!wr){auto it=leaders.find(ea>>6);if(it!=leaders.end()&&it->second<n&&it->second>n-rob)o.leader=it->second;}
                if(!wr){
                    o.load=true;
                    o.lat=std::max(o.lat,cold?(far?miss:12):4);
                    for(U x=ea;x<ea+bytes;x++){
                        auto it=writers.find(x);if(it==writers.end())continue;
                        for(auto &p:o.raw)if(p<0||p==it->second){p=it->second;break;}
                    }
                }else{for(U x=ea;x<ea+bytes;x++)writers[x]=n;o.store=true;}
                if(o.first<0)o.first=q.size();
                if(!wr&&v.scalar()){o.target=targets.size();targets.push_back(q.size());}
                q.push_back({r.ip,ea,val,hist,n,bytes,-1,hash(r.ip*2+wr),hash(r.ip),wr,!wr&&v.scalar(),cold,r.has(6)});
            }
            if(r.br) hist=hist*16^(mix(r.ip)&14)^r.tk;
        });
    }
};
struct State {
    int d=0,addr=0,issue=0,raw=0,r=0,c=0;
};
struct Graph {
    const Capture &h;
    std::vector<State> t;
    int warm;
    Graph(const Capture&s,int w):h(s),t(s.ops.size()),warm(w){}
    template<typename F>
    int run(F pre,bool strict=true){
        auto w=h.width,rob=h.rob;int front=0;
        for(int n=0;n<t.size();n++){
            auto &o=h.ops[n];auto &u=t[n];u={};
            u.d=std::max({front,n?t[n-1].d:0,n>=w?t[n-w].d+1:0,n>=rob?t[n-rob].c+1:0});
            int addr=u.d+2;
            for(auto x:o.src)if(x>=0)addr=std::max(addr,t[x].r);
            u.addr=addr;u.raw=u.d+2;
            for(auto x:o.raw)if(x>=0)u.raw=std::max(u.raw,t[x].r);
            int natural=std::max(addr,u.raw);
            u.issue=natural;
            if(o.target>=0){
                int eta=pre(o.target,u,t);
                u.issue=std::max(u.raw,std::min(natural,eta));
            }
            int out=u.issue+o.lat;
            if(o.leader>=0)out=std::max(out,t[o.leader].r);
            u.r=strict&&u.issue<addr?std::max(out,addr+1):out;
            u.c=std::max({u.r+1,addr+1,n?t[n-1].c:0,n>=w?t[n-w].c+1:0});
            if(o.miss&&h.penalty>0)front=std::max(front,u.r+h.penalty);
        }
        return t.back().c-t[warm-1].c;
    }
};
}
