#pragma once
#include "refbp.h"
#include "../trace.hh"
#include "../cross/v2.hh"
#include <numeric>
// Every cross-macro timing edge points forward. No data-dependent port order.
namespace cut{
struct Record{
    U pc=0;
    int producer[8]{},store=0,fill=0,rfoSource=0;
    unsigned char parents=0,lat=1,fillDelay=0,rfoDelay=0;
    bool miss=false;
};
struct Time{int ren=0,done=0,ret=0;};
struct Event{
    U pc=0,history=0,direct=0,ancestry=0,second=0;
    int i=0,t=0,res=0,active=0,elapsed=0,lead=0,prev=0;
    int extra=0,cost=0,delayed=0;
    unsigned char age=0,ready=0,chain=0,depth=0,mem=0;
    bool pred=false,miss=false;
    int confidence=0,score=0;
};
struct Tag{U key=~U(0);int last=0,source=0,delay=0;};
struct Level {
    vector<array<Tag,8>>sets;
    explicit Level(int kb):sets(kb*2){}
    Tag* get(U line){
        for(auto&z:sets[line%sets.size()])if(z.key==line)return &z;
        return nullptr;
    }
    void put(U line,int i,int source,int delay){
        auto&a=sets[line%sets.size()];auto*old=&a[0];
        for(auto&z:a)if(z.last<old->last)old=&z;
        *old={line,i,source,delay};
    }
};
struct ModelMemory {
    Level l1{32},l2{512},l3{8192};
    unordered_map<U,int>stores;
    // A write allocation changes subsequent demand residency but never holds up the store.
    // Only the highest level hit is touched. The nominal 4/13/42/170 service is fixed.
    int touch(U line,int i,int kind,Record&r,bool sameMacroLoad){
        int lat=4;
        Tag*hit=l1.get(line);
        if(!hit){lat=13;hit=l2.get(line);}
        if(!hit){lat=42;hit=l3.get(line);}
        if(!hit)lat=170;
        if(hit){
            if(!kind){r.fill=hit->source;r.fillDelay=hit->delay;}
            else if(kind==2&&lat>4){r.rfoSource=hit->source;r.rfoDelay=hit->delay;}
            hit->last=i;
        }
        int source=kind==1?0:i;
        int delay=kind==2?lat-int(!sameMacroLoad):0;
        if(lat>42)l3.put(line,i,source,delay);
        if(lat>13)l2.put(line,i,source,delay);
        if(lat>4)l1.put(line,i,source,delay);
        return lat;
    }
    void access(Record&r,int i,U addr,bool flat){
        U line=addr>>6;
        auto s=stores.find(line);
        if(s!=stores.end())r.store=s->second;
        r.lat=flat?4:touch(line,i,0,r,false);
    }
};
struct Tree{
    int size=1;vector<int>value;
    explicit Tree(int n){
        while(size<=n)size*=2;
        value.resize(2*size);
    }
    // Applies a path length to every elementary cut separating a and b.
    void edge(int a,int b,int length){
        for(a+=size,b+=size;a<b;a>>=1,b>>=1){
            if(a&1){value[a]=max(value[a],length);++a;}
            if(b&1){--b;value[b]=max(value[b],length);}
        }
    }
    void settle(){for(int i=2;i<size*2;++i)value[i]=max(value[i],value[i>>1]);}
    int operator[](int x)const{return value[size+x];}
};
struct Node{
    U pc=0,signature=0,second=0;
    int pos=0,nominal=0;
    unsigned char depth=0,mem=0,load=0;
};
static int bucket(int x){return x<=0?0:32-__builtin_clz(unsigned(x));}
struct Graph{
    int n,rob,width,redirect,latency;
    vector<Record>recs;
    vector<Time>times;
    vector<Event>events;
    explicit Graph(int count,int r,int w,int p,int l):n(count),rob(r),width(w),redirect(p),latency(l),recs(n+1),times(n+1){}
    // A demand waiting for a posted store allocation must wait for its outstanding
    // lower-level origin as well. Offsets are individual edge weights, not additive.
    template<class F>void each_fill(const Record&r,F fn)const{
        int p=r.fill,d=r.fillDelay;
        while(p){
            fn(p,d);
            if(!d)break;
            auto&q=recs[p];
            assert(q.rfoSource<p);
            p=q.rfoSource;d=q.rfoDelay;
        }
    }
    Time step(int i,const vector<Time>&time,int mode=-1)const{
        auto&r=recs[i];
        int ren=time[i-1].ren;
        if(i>width)ren=max(ren,time[i-width].ren+1);
        if(i>rob)ren=max(ren,time[i-rob].ret+1);
        bool miss=mode<0?recs[i-1].miss:mode==1;
        if(miss)ren=max(ren,time[i-1].done+redirect);
        else if(mode==2)ren=max(ren,time[i-1].ren+latency+redirect);
        int done=ren+2+r.lat;
        for(int k=0;k<r.parents;++k)done=max(done,time[r.producer[k]].done+r.lat);
        if(r.store)done=max(done,time[r.store].done+1);
        each_fill(r,[&](int p,int delay){done=max(done,time[p].done+delay);});
        int ret=max(time[i-1].ret,done);
        if(i>width)ret=max(ret,time[i-width].ret+1);
        return {ren,done,ret};
    }
    int alternate(int end,int cut,int mode)const{
        vector<Time>t(end+1);
        for(int i=1;i<=end;++i)t[i]=step(i,t,i==cut+1?mode:-1);
        return t[end].ret;
    }
    int run(int end,const vector<unsigned char>&actions)const{
        vector<Time>t(end+1);
        for(int i=1;i<=end;++i)t[i]=step(i,t,actions[i-1]?int(actions[i-1])-1:-1);
        return t[end].ret;
    }
    void read(const char*path,bool x86,bool flat){
        // SP_ENGINE=1 follows ChampSim2 bf574428 do_stack_pointer_folding.
        // 2 limits folding to memory/branch SP read + write (steer/edges.cc).
        // 3 limits further to common call/return, push and pop signatures.
        // Unset preserves the original exploratory graph. x86 only.
        const int sp_engine=getenv("SP_ENGINE")?atoi(getenv("SP_ENGINE")):0;
        const int wa_cache=getenv("WA_CACHE")?atoi(getenv("WA_CACHE")):0;
        assert(wa_cache>=0&&wa_cache<=2);
        Reference bp(64);
        unique_ptr<Source>arm;
        unique_ptr<v2::Stream>intel;
        if(x86)intel=make_unique<v2::Stream>(path);else arm=make_unique<Source>(path);
        ModelMemory memory;
        array<Node,256>map{};
        unordered_map<U,int>prev;
        U history=0;
        int at=1,lastmiss=0;
        v2::Raw raw;
        if(x86)raw=intel->next();
        for(int i=1;i<=n;++i){
            Macro m;
            vector<int>inputs,outputs;
            U load=0,store=0;
            auto&v=recs[i];
            if(x86){
                m.pc=raw.pc();
                auto*b=raw.bytes;
                if(b[121]&1){assert(b[120]<=7);m.type=Type(b[120]);}
                m.taken=m.type!=NONE&&(m.type==COND||m.type==OTHER?bool(b[9]):true);
                for(int k=12;k<16;++k)if(b[k]&&b[k]!=26)inputs.push_back(b[k]);
                for(int k=10;k<12;++k)if(b[k]&&b[k]!=26)outputs.push_back(b[k]);
                load=raw.address(0);store=raw.address(4);
                if(sp_engine&&find(outputs.begin(),outputs.end(),6)!=outputs.end()){
                    bool reads_sp=find(inputs.begin(),inputs.end(),6)!=inputs.end();
                    bool reads_other=any_of(inputs.begin(),inputs.end(),[](int x){return x!=6&&x!=25;});
                    bool memory=load||store||raw.address(1)||raw.address(2)||raw.address(3)||raw.address(5);
                    bool implicit=reads_sp&&(b[8]||memory);
                    bool callret=m.type==CALL||m.type==ICALL||m.type==RET;
                    bool push=!load&&store&&raw.size(4)==8&&outputs.size()==1;
                    bool pop=load&&!store&&raw.size(0)==8&&!reads_other&&outputs.size()==2;
                    bool fold=sp_engine==1?(b[8]||memory||!reads_other):
                              sp_engine==2?implicit:implicit&&(callret||push||pop);
                    if(fold)outputs.erase(remove(outputs.begin(),outputs.end(),6),outputs.end());
                }
                auto&next=intel->next();
                m.target=next.pc();raw=next;
            }else{
                Rec a;if(!arm->read(a))throw runtime_error("short CBP");
                static constexpr Type types[]={NONE,NONE,NONE,COND,JMP,IJMP,NONE,NONE,NONE,CALL,ICALL,RET};
                m.type=types[a.kind];m.pc=a.pc;m.target=a.target;m.taken=a.taken;
                for(int k=0;k<a.nin;++k)inputs.push_back(a.in[k]);
                for(int k=0;k<a.nout;++k)outputs.push_back(a.out[k]);
                if(a.kind==1)load=a.ea;else if(a.kind==2)store=a.ea;
                if(a.kind==6||a.kind==7)v.lat=3;
            }
            v.pc=m.pc;
            for(int reg:inputs)if(map[reg].pos){
                assert(v.parents<8);
                v.producer[v.parents++]=map[reg].pos;
            }
            if(load)memory.access(v,i,load,flat);
            if(store){
                if(!flat&&wa_cache&&(!load||(load>>6)!=(store>>6)))
                    memory.touch(store>>6,i,wa_cache,v,bool(load));
                memory.stores[store>>6]=i;
            }
            times[i]=step(i,times);
            auto&t=times[i];
            while(at<i&&times[at].ret<t.ren)++at;
            int age=0,res=0,nominal=t.ren+2,depth=0,mem=0;
            U direct=0,signature=0,second=0;
            for(int reg:inputs){
                auto&q=map[reg];if(!q.pos)continue;
                int gap=i-q.pos;
                direct=(direct<<11)^scramble(q.pc);
                signature=(signature<<9)^q.signature;
                second=(second<<11)^q.second;
                age=max(age,bucket(gap));
                if(times[q.pos].done>t.ren){
                    res++;nominal=max(nominal,q.nominal);
                    depth=max(depth,int(q.depth)+1);
                    mem=max(mem,int(q.mem));
                }
            }
            if(m.type!=NONE){
                auto g=bp.at(m,i-1);
                if(m.type==COND){
                    v.miss=g.pred!=m.taken;
                    Event e;
                    e.pc=m.pc;e.history=history;e.direct=direct;e.ancestry=signature;e.second=second;
                    e.i=i;e.t=t.ren;e.res=t.done-t.ren;e.active=i-at;e.elapsed=i-lastmiss;e.lead=nominal-t.ren;e.prev=i-prev[m.pc];
                    e.age=age;e.ready=res;e.chain=v.parents;e.depth=min(31,depth);e.mem=min(31,mem);
                    e.pred=g.pred;e.miss=v.miss;e.confidence=g.confidence;e.score=g.sum;
                    prev[m.pc]=i;
                    events.push_back(e);
                    if(v.miss)lastmiss=i;
                }
                history=(history<<4)^(scramble(m.pc)&14)^U(m.taken);
            }
            for(int reg:outputs)map[reg]={m.pc,scramble(m.pc)^rotl(signature,16),scramble(m.pc)^rotl(direct,16),i,nominal+(load?4:int(v.lat)),(B)min(31,depth),(B)min(31,mem+bool(load)),(B)bool(load)};
        }
    }
    void costs(int start,int end,bool verify=false){
        assert(start>0&&end<=n);
        Tree cuts(end+1);vector<Time>tails(end+1);
        int total=times[end].ret;
        for(int i=end;i>=1;--i){
            auto&a=tails[i];auto&v=recs[i];
            auto link=[&](int from,int prefix,int&reverse,int delay){
                reverse=max(reverse,delay);
                cuts.edge(from,i,prefix+delay);
            };
            link(i-1,times[i-1].ret,tails[i-1].ret,a.ret);
            if(i>width)link(i-width,times[i-width].ret,tails[i-width].ret,a.ret+1);
            a.done=max(a.done,a.ret);
            for(int k=0;k<v.parents;++k){
                int p=v.producer[k];
                link(p,times[p].done,tails[p].done,a.done+v.lat);
            }
            if(v.store)link(v.store,times[v.store].done,tails[v.store].done,a.done+1);
            each_fill(v,[&](int p,int delay){link(p,times[p].done,tails[p].done,a.done+delay);});
            a.ren=max(a.ren,a.done+2+v.lat);
            if(recs[i-1].miss)tails[i-1].done=max(tails[i-1].done,a.ren+redirect);
            link(i-1,times[i-1].ren,tails[i-1].ren,a.ren);
            if(i>width)link(i-width,times[i-width].ren,tails[i-width].ren,a.ren+1);
            if(i>rob)link(i-rob,times[i-rob].ret,tails[i-rob].ret,a.ren+1);
        }
        cuts.settle();
        int checked=0;
        for(auto&e:events){
            int i=e.i;
            if(i<start||i>=end)continue;
            int next=tails[i+1].ren;
            int lose=times[i].done+redirect+next;
            int partial=times[i].ren+latency+redirect+next;
            int base=cuts[i];
            assert((e.miss?max(lose,base):base)==total);
            e.extra=max(0,times[i].done+redirect-step(i+1,times,0).ren);
            e.cost=max(0,lose-base);
            assert(e.cost<=e.extra);
            e.delayed=max(0,lose-max(base,partial));
            if(verify&&checked<60&&(scramble(e.i)%151==0||e.miss)){
                int other=alternate(end,i,e.miss?0:1);
                assert(other-total==(e.miss?-e.cost:e.cost));
                if(e.miss)assert(total-alternate(end,i,2)==e.delayed);
                checked++;
            }
        }
        if(verify)cerr<<"checked "<<checked<<" independent flips out of "<<events.size()<<" branches\n";
    }
};
}
