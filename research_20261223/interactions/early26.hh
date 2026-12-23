#pragma once
#include "fill26.hh"
using namespace fill;
namespace hint {
enum Rule{BASE,PERFECT,ALL,SOLO,WORD,ZERO,BIT};
struct Mode{std::string label;Rule rule;int wait;};
struct Prior{
    U mask=~0ULL,last=0;int count=0,zeros=0,ones=0;
    bool zero_good()const{return count>=32&&zeros>=4&&ones>=4&&(mask&1);}
    bool bit_good()const{return count>=32&&zeros>=4&&ones>=4&&mask;}
};
struct Signal{
    int n=-1;bool z=false,b=false;
};
struct Record{
    std::vector<Signal> candidates;
};
struct Index{
    std::vector<Record> rows;
    U cond=0,err=0,ancestor=0,one=0,word=0,z=0,b=0,wrong_z=0,wrong_b=0;
    const Dataset&d;
    const Config&c;
    static U bits(const Ref&r){
        // bit 0 is zero. The remaining positions test individual payload bits.
        return (r.v<<1)|(r.v==0);
    }
    Index(const char*file,const Dataset&ds,const Config&cfg):rows(cfg.total),d(ds),c(cfg){
        std::vector<U> pc(c.total);
        std::vector<bool> taken(c.total);
        iterate26(file,c.total,[&](const V2&v,int n){pc[n]=v.r.ip;taken[n]=v.r.tk;});
        std::unordered_map<U,Prior> tests;
        auto update=[&](int n,bool train){
            bool roi=n>=c.warm;
            auto&r=rows[n];
            for(auto &g:r.candidates){
                auto &ref=d.h.q[d.h.ops[g.n].first];
                if(!ref.valid()||ref.write)continue;
                U key=links::mix(pc[n])^links::mix(ref.pc*16+ref.size);
                auto &a=tests[key];
                U curr=taken[n]?bits(ref):~bits(ref);
                if(train){
                    if(a.count++)a.mask&=~(curr^a.last);
                    a.last=curr;
                    if(taken[n])a.ones++;else a.zeros++;
                }else{
                    bool zp=a.zero_good(),bp=a.bit_good();
                    bool zo=(curr&1)==(a.last&1);
                    bool bo=a.mask&&((curr^a.last)&(a.mask&-a.mask))==0;
                    if(roi){z+=zp;b+=bp;wrong_z+=zp&&!zo;wrong_b+=bp&&!bo;}
                    g.z=zp&&zo;g.b=bp&&bo;
                }
            }
        };
        std::vector<int> seen(c.total,-1),todo;
        for(int n=0;n<c.total;n++){
            if(n>=64&&d.h.ops[n-64].cond)update(n-64,true);
            if(!d.h.ops[n].cond)continue;
            todo={n};auto &r=rows[n];
            for(int j=0;j<todo.size();j++){
                int t=todo[j];
                if(d.h.ops[t].load){
                    r.candidates.push_back({t});continue;
                }
                for(int x:d.h.ops[t].src)if(x>=0&&x+128>=n&&seen[x]!=n){todo.push_back(x);seen[x]=n;}
            }
            if(n>=c.warm){
                cond++;
                if(d.h.ops[n].miss){
                    err++;ancestor+=!r.candidates.empty();one+=r.candidates.size()==1;
                    for(auto &g:r.candidates)word+=d.h.q[d.h.ops[g.n].first].valid();
                }
            }
            update(n,false);
        }
    }
};
struct Trial:Observer{
    const Index&i;Mode p;
    U redirects=0,near=0,zero=0,older=0,single=0,blocked=0;
    int seen=-1;
    Trial(const Index&idx,Mode policy):i(idx),p(policy){}
    void redirect(Kernel&k)override{
        int n=k.recovery;bool roi=n>=i.c.warm;
        auto &row=i.rows[n];
        auto issue=[&](){
            if(roi)redirects++;
            k.recovery=-1;k.allowed=k.tick+i.c.penalty;
        };
        if(p.rule==PERFECT){issue();return;}
        if(p.rule==SOLO&&row.candidates.size()!=1)return;
        for(auto &g:row.candidates){
            auto &v=k.info[g.n];
            if(!v.issued||v.out||v.issued+p.wait>k.tick)continue;
            auto &ref=i.d.h.q[i.d.h.ops[g.n].first];
            if(roi&&seen!=n){
                seen=n;near++;zero+=ref.valid()&&ref.v==0;older+=v.issued+p.wait<k.tick;
                single+=row.candidates.size()==1;blocked+=g.n==k.head;
            }
            if(p.rule==BASE)return;
            if(p.rule==WORD&&!ref.valid())continue;
            if(p.rule==ZERO&&!g.z)continue;
            if(p.rule==BIT&&!g.b)continue;
            issue();return;
        }
    }
};
}
