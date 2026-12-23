#pragma once
// Earliest/Latest AGU issue for flags-producing loads and same-EA RMW.
#include "writemodel.hh"
#include "propagate.hh"
namespace fuse {
struct Inputs {
    U address=0;
    array<int,3> name{},producer{};
    int gprs=0,output=0,truth=0;
    unsigned masks=0;
    bool rmw=false;
};
struct Model {
    Graph&g;Replay&raw;roles::Proof&proof;
    int n,warm;
    vector<Inputs> inputs;
    int eligible=0,unsupported=0,conflict=0,rmw=0,allRmw=0,nonread=0,must=0;
    Model(Graph&g,Replay&r,roles::Proof&p,const char*file):g(g),raw(r),proof(p),n(g.n),warm(r.warm),inputs(n+1){
        unordered_map<U,vector<int>> groups;
        unordered_map<U,U> forms;
        set<U> unstable;
        int names[256],writer[256]{};iota(names,names+256,1);
        v2::Stream f(file);
        for(int i=1;i<=n;i++){
            auto&r=f.next();auto*b=r.bytes;auto& x=inputs[i];
            if(r.address(0)){
                U pc=r.pc();x.address=r.address(0);
                bool same=x.address==r.address(4)&&r.size(0)==r.size(4);
                bool flags=b[10]==25||b[11]==25;
                bool target=(flags||same)&&!b[8]&&(!r.address(4)||same);
                int parent=0,d=0;
                for(int j=12;j<16;j++)if(int a=b[j];a&&a!=26){
                    target&=(a==25||(a>=3&&a<=18));
                    if(writer[a])assert(g.recs[i].producer[parent++]==writer[a]);
                    if(a>=3&&a<=18){
                       if(d<3){x.name[d]=names[a];x.producer[d]=writer[a];}
                       if(a==b[10]||a==b[11])x.output|=1<<d;
                       d++;
                    }
                }
                assert(g.recs[i].parents==parent);
                target&=d>0&&d<=3&&!roles::duplicate(r.read(8));
                if(i>warm){allRmw+=same;nonread+=(flags||same)&&!target;}
                if(!target){unstable.insert(pc);}
                else{
                    U form=r.read(8);
                    if(forms.count(pc)&&forms[pc]!=form)unstable.insert(pc);
                    forms[pc]=form;x.gprs=d;x.rmw=same;groups[pc].push_back(i);
                }
            }
            bool other=false;
            for(int j=12;j<16;j++)if(b[j]&&b[j]!=6&&b[j]!=25&&b[j]!=26)other=true;
            for(int k=10;k<12;k++)if(int a=b[k]){
                names[a]=256+2*i+k-10;
                if(a==6&&(b[8]||r.address(0)||r.address(4)||!other))continue;
                if(a!=26)writer[a]=i;
            }
        }
        for(auto&[pc,v]:groups){
            if(unstable.count(pc))continue;
            int d=inputs[v.front()].gprs;
            roles::Trial t;t.build(d,false);
            t.free.erase(remove_if(t.free.begin(),t.free.end(),[](const auto&q){return q.from!=3;}),t.free.end());
            for(int k=1;k<int(v.size());k++)for(int off=1;off<=min(k,4);off++){
               auto& x=inputs[v[k]];auto& y=inputs[v[k-off]];array<roles::Diff,3> diffs;
               for(int j=0;j<d;j++)diffs[j]=p.compare(x.name[j],y.name[j],true);
               t.apply(diffs,roles::H(x.address-y.address),0,true);
            }
            roles::Result z(t,d,false,0);
            if(!z.valid){conflict+=v.size();continue;}
            for(int i:v){
               auto&x=inputs[i];x.masks=z.possible;
               if(i>warm){eligible++;rmw+=x.rmw;must+=z.unique;}
            }
        }
    }
    // scope 0 original line + consumed fill linkage, 1 service-only linkage, 2 service + byte forwarding.
    // choice 0 all inputs, 1/2 per-instance minimum/maximum masks, 3 independent oracle labels.
    // limit 0 both classes, 1 flags-only, 2 RMW-only.
    struct Score {int span=0,faster=0,affected=0;long long total=0;};
    Score run(int scope,int choice,int alu,int limit=0){
        vector<Time> stamp(n+1);vector<int> line(n+1);
        Score s;
        for(int i=1;i<=n;i++){
            auto&r=g.recs[i];auto&x=inputs[i];auto&m=raw.m[i];
            int ren=stamp[i-1].ren;
            if(i>6)ren=max(ren,stamp[i-6].ren+1);
            if(i>384)ren=max(ren,stamp[i-384].ret+1);
            if(g.recs[i-1].miss)ren=max(ren,stamp[i-1].done+10);
            int ready=ren+2;
            for(int j=0;j<r.parents;j++)ready=max(ready,stamp[r.producer[j]].done);
            int done=ready+r.lat;
            if(m.read){
                bool target=i>warm&&x.masks&&(limit==0||x.rmw==(limit==2));
                int agu=ready;
                if(target&&choice){
                    agu=choice==1?INT_MAX:0;
                    auto allowed=choice==3?1U<<x.truth:x.masks;
                    for(unsigned w=allowed;w;w&=w-1){
                        int mask=countr_zero(w),a=ren+2;
                        for(int k=0;k<x.gprs;k++)if(mask&(1<<k))a=max(a,stamp[x.producer[k]].done);
                        agu=choice==1?min(agu,a):max(agu,a);
                    }
                    assert(agu<=ready&&agu>=ren+2);
                    s.faster+=agu<ready;s.total+=ready-agu;
                }
                int pending=0,prior=0;
                g.each_fill(r,[&](int q,int delay){pending=max(pending,(delay||!scope)?stamp[q].done+delay:line[q]);});
                if(scope<2){if(r.store)prior=stamp[r.store].done+1;}
                else for(int k=m.begin;k<m.limit;k++)prior=max(prior,stamp[raw.producers[k]].done+1);
                bool skip=scope>=2&&r.fill&&r.fillDelay&&m.oldest>=r.fill&&(m.address&63)+m.read<=64;
                line[i]=max(pending,agu+r.lat);
                int mem=max(skip?agu+r.lat:line[i],prior);
                done=max(mem,ready)+int(target)*alu;
                s.affected+=target&&mem<ready+r.lat;
            }
            int ret=max(done,stamp[i-1].ret);
            if(i>6)ret=max(ret,stamp[i-6].ret+1);
            stamp[i]={ren,done,ret};
            if(!scope&&!choice&&!alu)assert(ren==g.times[i].ren&&done==g.times[i].done&&ret==g.times[i].ret);
        }
        s.span=stamp[n].ret-stamp[warm].ret;
        return s;
    }
};
}
