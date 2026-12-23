#pragma once
#include "common.hh"
#include "cbp2016_tage_sc_l.h"
using namespace regcheck;
using Mask=unsigned __int128;
struct Op{
    int delay=1,merger=-1,store=-1;
    bool load=false,miss=false,cond=false,fold=false;
    Mask base=0,canon=0;
};
struct Profile{
    const Data &d;std::vector<Op> ops;
    Profile(const Data&data,bool fold):d(data),ops(d.q.size()){
        auto &bp=cbp2016_tage_sc_l;bp.setup();
        Cache<64,8> l1;Cache<1024,8> l2;Cache<4096,16> l3;
        std::unordered_map<U,int> leaders,stores;
        for(int n=0;n<d.q.size();n++){
            auto&r=d.q[n];auto&o=ops[n];
            if(r.br){
                int kind=r.brtype();
                U next=n+1<d.q.size()?d.q[n+1].ip:r.ip+1;
                o.cond=d.v2?d.kind[n]==2:kind==1;
                if(o.cond){
                    bool p=bp.predict(n,0,r.ip);o.miss=p!=r.tk;
                    bp.history_update(n,0,r.ip,1,p,r.tk,next);bp.update(n,0,r.ip,r.tk,p,next);
                }else bp.TrackOtherInst(r.ip,kind,r.tk,r.tk,next);
            }
            o.fold=fold&&r.has(6,true)&&(r.br||r.rd[0]||r.wr[0]);
            for(int j=0;j<6;j++){
                bool wr=j>=4;U ea=wr?r.wr[j-4]:r.rd[j];if(!ea)continue;
                U line=ea>>6;
                bool hit=l1.access(line);
                if(!hit)leaders[line]=wr?-1:n;
                int delay=hit?4:l2.access(line)?12:l3.access(line)?36:120;
                if(wr)stores[ea]=n;
                else{
                    o.load=true;o.delay=std::max(o.delay,delay);
                    if(hit&&leaders[line]<n)o.merger=std::max(o.merger,leaders[line]);
                    auto it=stores.find(ea);if(it!=stores.end()&&it->second+320>=n)o.store=std::max(o.store,it->second);
                }
            }
        }
    }
};
