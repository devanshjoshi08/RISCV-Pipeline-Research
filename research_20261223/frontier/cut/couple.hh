#pragma once
#include "model.hh"
namespace cut {
using Mask=vector<unsigned char>;
// Pull back only direct register and optional merge/store provenance in the live ROB vicinity.
static void mark(const Graph&g,int i,int lower,int depth,bool support,Mask&mask,vector<int>&seen){
    if(i<=lower||depth<0||seen[i]>=depth)return;
    seen[i]=depth;
    auto&r=g.recs[i];
    if(r.lat>4)mask[i]=1;
    if(support)g.each_fill(r,[&](int p,int){mark(g,p,lower,depth-1,support,mask,seen);});
    if(support&&r.store)mark(g,r.store,lower,depth-1,support,mask,seen);
    for(int k=0;k<r.parents;++k)mark(g,r.producer[k],lower,depth-1,support,mask,seen);
}
static Mask feeders(const Graph&g,int warm,int depth,bool support,bool all){
    Mask mask(g.n+1);
    vector<int>seen(g.n+1,-1);
    for(auto&e:g.events)if(e.i>warm&&e.i<g.n&&(all||e.miss)){
        mark(g,e.i,max(warm,e.i-g.rob),depth,support,mask,seen);
    }
    return mask;
}
static Mask rotate_mask(const Graph&g,const Mask&m,int warm,bool per_pc,U seed){
    unordered_map<U,vector<int>>bank;
    for(int i=warm+1;i<=g.n;++i)if(g.recs[i].lat>4){
        U signature=per_pc?g.recs[i].pc:U(i>>12);
        bank[(signature<<8)|g.recs[i].lat].push_back(i);
    }
    Mask dst(g.n+1);
    for(auto&[key,a]:bank){
        int j=scramble(seed^key)%a.size();
        for(int i:a){dst[i]=m[a[j]];j=(j+1)%a.size();}
    }
    return dst;
}
struct Pair{
    int unaltered=0,corrected=0;
    int difference()const{return unaltered-corrected;}
};
static Pair trial(const Graph&g,int warm,vector<Time>&a,vector<Time>&b){
    for(int i=warm+1;i<=g.n;++i){
        a[i]=g.step(i,a,-1);
        b[i]=g.step(i,b,i>warm+1&&g.recs[i-1].miss?0:-1);
    }
    return {a[g.n].ret-a[warm].ret,b[g.n].ret-b[warm].ret};
}
void couple(Graph&g,const char*name,int warm){
    vector<Time>a=g.times,b=g.times;
    Pair ref=trial(g,warm,a,b);
    auto direct=feeders(g,warm,4,false,false);
    auto linked=feeders(g,warm,16,true,false);
    auto broad=feeders(g,warm,64,true,false);
    auto allcond=feeders(g,warm,16,true,true);
    Mask all(g.n+1),other(g.n+1);
    int misses=0,paid=0;
    for(int i=warm+1;i<=g.n;++i){
        all[i]=g.recs[i].lat>4;
        other[i]=all[i]&&!linked[i];
        misses+=all[i];paid+=max(0,int(g.recs[i].lat)-4);
    }
    auto test=[&](const char*mode,const Mask&mask,int denom=1,bool unmerge=false){
        int selected=0,scaled=0,co=0;
        vector<pair<int,Record>>saved;
        for(int i=warm+1;i<=g.n;++i){
            auto&r=g.recs[i];
            if(mask[i]||(unmerge&&r.fill)){
                saved.emplace_back(i,r);
                if(mask[i]){
                    assert(r.lat>4);
                    ++selected;int reduction=(r.lat-4)/denom;
                    scaled+=reduction;
                    r.lat-=reduction;co+=linked[i];
                }
                if(unmerge)r.fill=0;
            }
        }
        Pair alt=trial(g,warm,a,b);
        assert(alt.unaltered<=ref.unaltered&&alt.corrected<=ref.corrected);
        cout<<name<<','<<g.n-warm<<','<<mode<<','<<denom<<','<<misses<<','<<paid<<','<<selected<<','<<scaled<<','<<co<<','<<ref.unaltered<<','<<ref.corrected<<','<<alt.unaltered<<','<<alt.corrected<<','<<ref.difference()-alt.difference()<<'\n';
        for(auto&[i,r]:saved)g.recs[i]=r;
    };
    test("uncoupled",all,1,true);
    test("direct",direct);
    test("broad",broad);
    test("any_cond",allcond);
    auto pc=rotate_mask(g,linked,warm,true,923),phase=rotate_mask(g,linked,warm,false,923);
    for(int scale:{1,4}){
        test("all",all,scale);test("linked",linked,scale);test("other",other,scale);
        test("pc",pc,scale);test("phase",phase,scale);
    }
}
}
