// Event accounting at actual full-line LRU replacements. Counterfactual
// opportunities do not alter the original hit/miss or eviction sequence.
#include "../../frontier/cross/v2.hh"
#include "../../memory/cbp.h"
#include <algorithm>
#include <array>
#include <bit>
#include <climits>
#include <cstdint>
#include <iostream>
#include <map>
#include <unordered_map>
using namespace std;
using U=uint64_t;using I=uint32_t;
constexpr I inf=UINT32_MAX;
struct Request{U line,pc;I id;I mask;bool write;};
struct Epoch{
    U line;I born,age,next=inf,out=inf,first_hit=inf,first_store=inf;
    I setcount,first,last,ever;
    I macro,generation;
    bool load,in9,pre;
};
struct Set{
    array<I,9> ages{};
    array<U,9> lines{};
    I serial=0;
};
struct Stats{
    long long load=0,store=0,prefetch=0,miss=0,m9=0,pre=0,reuse=0,reload=0,still=0;
    long long clean=0,one=0,disjoint=0,all=0,active=0,both=0,beyond9=0;
    long long passive=0,fromlive=0,nextset=0,within8=0,age64=0,age256=0,match=0,last=0,recentactive=0,nrequested=0,preused=0;
    void emit(){
        cout<<','<<load<<','<<store<<','<<prefetch<<','<<miss<<','<<m9<<','<<pre<<','<<reuse<<','<<reload<<','<<still<<','<<clean<<','<<one<<','<<disjoint<<','<<all<<','<<active<<','<<both<<','<<beyond9<<','<<passive<<','<<fromlive<<','<<nextset<<','<<within8<<','<<age64<<','<<age256<<','<<match<<','<<last<<','<<recentactive<<','<<nrequested<<','<<preused<<'\n';
    }
};
struct Sim{
    vector<Epoch> all;
    unordered_map<U,I>last;
    array<Set,64> sets{};
    Stats s;
    I warm=0,t=0;
    explicit Sim(I w):warm(w){all.reserve(100000);last.reserve(100000);}
    bool visit(Request x,bool pf){
        auto&set=sets[x.line&63];
        int k=0;
        for(;k<9;k++)if(set.ages[k]&&set.lines[k]==x.line)break;
        I current=++t;
        if(k<8){
            if(pf)return false;
            auto&e=all[set.ages[k]-1];
            if(x.write)e.first_store=min(e.first_store,current);
            e.first_hit=min(e.first_hit,current);
            e.ever|=x.mask;e.last=x.mask;
            I num=set.ages[k];
            for(int p=k;p>0;p--){set.lines[p]=set.lines[p-1];set.ages[p]=set.ages[p-1];}
            set.ages[0]=num;set.lines[0]=x.line;
            return false;
        }
        I id=I(all.size());
        if(auto it=last.find(x.line);it!=last.end()){
            auto&prev=all[it->second];assert(prev.out!=inf&&prev.next==inf);prev.next=id;
            it->second=id;
        }else last.emplace(x.line,id);
        bool roi=x.id>=warm;
        if(roi){
            s.pre+=pf;s.miss+=!pf&&!x.write;s.m9+=!pf&&!x.write&&k==9;
        }
        all.push_back({.line=x.line,.born=current,.age=id,.first_store=x.write?current:inf,.setcount=++set.serial,.first=pf?0:x.mask,.last=pf?0:x.mask,.ever=pf?0:x.mask,.macro=x.id,.generation=0,.load=!pf&&!x.write,.in9=k==8,.pre=pf});
        if(set.ages[7]){
            auto&v=all[set.ages[7]-1];
            assert(v.out==inf);v.out=id;
        }
        for(int p=8;p>0;--p){set.lines[p]=set.lines[p-1];set.ages[p]=set.ages[p-1];}
        set.lines[0]=x.line;set.ages[0]=id+1;
        return true;
    }
    static I group(I x,int bytes){
        if(bytes==8)return x;
        x=(x|(x>>1))&0x55;
        if(bytes==16)return x;
        return (x|(x>>2))&0x11;
    }
    void play(const vector<Request>&events,bool prefetch){
        for(auto&r:events){
            if(r.id>=warm){s.load+=!r.write;s.store+=r.write;}
            if(visit(r,false)&&prefetch&&!r.write&&(r.line&63)!=63){
                visit({r.line+1,r.pc,r.id,0,false},true);
                s.prefetch+=r.id>=warm;
            }
        }
    }
    Stats eval(int gran){
        Stats a=s;
        for(auto&v:all){
            if(v.macro>=warm&&v.pre)a.preused+=v.ever!=0;
            if(v.out==inf||v.next==inf)continue;
            auto&n=all[v.out];auto&r=all[v.next];
            if(r.macro<warm||!r.load)continue;
            a.reuse++;
            if(v.first_store!=inf)continue;
            a.reload++;
            if(r.age>=n.out)continue;
            a.still++;
            bool occupied=n.first_hit<r.born;
            if(n.first_store!=inf||r.first_store!=inf)continue;
            a.clean++;
            I start=group(r.first,gran),future=group(r.ever,gran),prior=group(v.ever,gran),incoming=group(n.ever,gran);
            a.one+=popcount(incoming)<=1;
            if(start&incoming)continue;
            a.disjoint++;a.active+=occupied;
            if(future&incoming)continue;
            a.all++;
            a.nextset+=r.setcount==n.setcount+1;
            a.within8+=r.age<=n.age+8;
            a.age64+=r.macro<=n.macro+64;
            a.age256+=r.macro<=n.macro+256;
            a.match+=!(future&~prior);
            a.last+=!(future&~group(v.last,gran));
            if(occupied){
                a.both++;a.beyond9+=!r.in9;
                a.recentactive+=r.setcount==n.setcount+1;
                a.fromlive+=!(future&~prior);
                a.nrequested+=!n.pre;
            }else a.passive++;
        }
        assert(a.reuse<=a.miss&&a.m9<=a.miss&&a.both+a.passive==a.all);
        return a;
    }
};
static vector<Request> decode(int argc,char**argv){
    assert(argc==6);
    int total=atoi(argv[4]);
    vector<Request> q;q.reserve(total/2);
    auto gather=[&](U addr,int n,U pc,int bytes,bool write){
        assert(bytes>0);
        U end=addr+bytes;
        assert(end>addr);
        for(U i=addr;i<end;){
            U stop=min(end,((i>>6)+1)<<6);
            I lo=(i&63)>>3,hi=((stop-1)&63)>>3;
            I mask=((1u<<(hi-lo+1))-1)<<lo;
            q.push_back({i>>6,pc,I(n),mask,write});i=stop;
        }
    };
    string type=argv[3];
    if(type=="v2"){
        v2::Stream f(argv[1]);
        for(int i=0;i<total;i++){
            auto&r=f.next();
            for(int a=0;a<6;a++)if(r.address(a))gather(r.address(a),i,r.pc(),r.size(a),a>=4);
        }
    }else{
        Reader f(argv[1],160u<<20);
        Inst r;
        for(int i=0;i<total;i++){assert(f.next(r));if(r.load()||r.store())gather(r.ea,i,r.pc,r.size,r.store());}
    }
    return q;
}
#ifndef PAIRING
int main(int argc,char**argv){
    auto q=decode(argc,argv);
    int total=atoi(argv[4]),warm=atoi(argv[5]);
    string type=argv[3];
    cout<<"name,type,roi,pf,gran,load,store,prefetch,miss,m9,pre,reuse,reload,still,clean,one,disjoint,all,active,both,beyond9,passive,fromlive,nextset,within8,age64,age256,match,last,recentactive,nrequested,preused\n";
    for(bool pf:{false,true}){
        Sim a(warm);a.play(q,pf);
        for(int g:{8,16,32}){
            cout<<argv[2]<<','<<type<<','<<total-warm<<','<<pf<<','<<g;
            a.eval(g).emit();
        }
    }
}

#endif
