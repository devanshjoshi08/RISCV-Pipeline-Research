// Correct-path event simulation. Competing arms share the full NG decision tape.
// Hottest site only. Tests performance sensitivity, not an ISA or cache oracle.
#include "rows.hh"
#include <algorithm>
#include <array>
#include <deque>
#include <functional>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <queue>
#include <vector>
using namespace std;
using U=uint64_t;
constexpr int WARM=400000,N=2400000,INF=100000000;
struct Line {U id=0;int used=-1,ready=0;bool spec=false;};
struct LRU{
    vector<array<Line,8>> t;
    explicit LRU(int kb):t(2*kb){}
    Line* get(U id){
        for(auto&v:t[id%t.size()])if(v.id==id)return &v;
        return nullptr;
    }
    void put(U id,int tick,int valid,bool speculative){
        auto&s=t[id%t.size()];auto*z=&s[0];
        for(auto&v:s)if(v.used<z->used)z=&v;
        *z={id,tick,valid,speculative};
    }
};
struct Count{
    int loads=0,stores=0,merged=0,consumed=0,late=0,rd=0,ldmiss=0;
    int sent=0,drop=0,trigger=0,blocked=0,slot=0,fail=0;
    int l1=0,l2=0,l3=0,dram=0,timing=0,early=0,fires=0,shortcut=0,wrong=0,site=0;
};
struct Sim {
    const vector<Event>& a;
    int pf,dist,fast,slots,rob,l1kb,memcost;
    Count counts[2]{};LRU l1,l2{512},l3{8192};
    // Pending returns remain mergeable even if the reserved cache tag is evicted.
    struct Miss{U line;int end;};
    vector<Miss> pending;
    deque<U> look;
    int nextbus=0,t=0;
    vector<int> ren,done,side;
    Sim(const vector<Event>&in,int pre,int gap,int act,int cap,int window,int size,int cost):
      a(in),pf(pre),dist(gap),fast(act),slots(cap),rob(window),l1kb(size),memcost(cost),l1(size),
      ren(N+2),done(N+2,INF),side(N+2,INF){done[0]=0;}
    int merged(U u)const{
        for(auto&m:pending)if(m.line==u)return m.end;
        return 0;
    }
    void expire(){
        size_t j=0;
        for(auto m:pending)if(m.end>t)pending[j++]=m;
        pending.resize(j);
    }
    void enqueue(U addr,Count&c){
        ++c.trigger;
        if(look.size()<24)look.push_back(addr);else ++c.drop;
    }
    int access(U line,bool pre,bool store,bool focal,Count&c){
        auto*p=l1.get(line);
        if(p){
            if(!pre){
                p->used=t;
                if(p->spec){c.consumed++;c.late+=p->ready>t+4;p->spec=false;}
                if(p->ready>t+4)c.merged++;
                if(focal)c.l1++;
            }
            return max(t+4,p->ready);
        }
        if(auto when=merged(line)){
            if(!pre)c.merged++;
            return max(t+4,when);
        }
        assert(int(pending.size())<slots);
        // A lower-level lookup is charged for every L1 request not merged.
        auto*q=l2.get(line);auto*r=q?nullptr:l3.get(line);
        int ready;
        if(q){ready=max(t+13,q->ready);q->used=t;if(focal)c.l2++;}
        else{
            if(r){ready=max(t+42,r->ready);r->used=t;if(focal)c.l3++;}
            else{
                ready=max(t+memcost,nextbus);nextbus=ready+4;
                l3.put(line,t,ready,false);c.rd++;if(focal)c.dram++;
            }
            l2.put(line,t,ready,false);
        }
        if(pre)c.sent++;
        else if(!store)c.ldmiss++;
        l1.put(line,t,ready,pre);pending.push_back({line,ready});
        return ready;
    }
    bool capacity(const Event&x){
        if(int(pending.size())+1+x.line2<=slots)return true;
        int extra=0;
        for(unsigned j=0;j<=x.line2;j++)if(!l1.get(x.addr+j)&&!merged(x.addr+j))extra++;
        return int(pending.size())+extra<=slots;
    }
    void run(){
        int retire=1,allocate=1,after=0,stop=0,start=0;
        vector<int> q; q.reserve(rob);
        long long used=0;
        while(retire<=N){
            ++t;assert(t<INF/10);
            expire();
            int count=6;
            while(retire<allocate&&count&&done[retire]<=t){
                if(retire==WARM)start=t;
                retire++;count--;
            }
            if(stop&&done[stop]<INF){after=done[stop]+10;stop=0;}
            if(!stop&&t>=after){
                for(int j=0;j<6&&allocate<=N&&allocate-retire<rob;j++){
                    int i=allocate++;ren[i]=t;
                    q.push_back(i);
                    if(a[i].miss){stop=i;break;}
                }
            }
            int avail=6,br=2,ld=2,st=1;
            size_t out=0;
            for(int i:q){
                auto&x=a[i];Count&c=counts[i>WARM];
                bool load=x.kind==1,store=x.kind==2;
                bool ctrl=x.kind==3||x.kind==4||x.kind==5||x.kind>=9;
                if(!avail||ren[i]+2>t||(load&&!ld)||(store&&!st)||(ctrl&&!br)){q[out++]=i;continue;}
                bool normal=true;
                for(int k=0;k<x.count;k++)if(done[x.parents[k]]>t){normal=false;break;}
                bool flags=bool(a[i+1].fast);
                if(!normal&&flags&&(fast&1)&&(a[i+1].fast&2)&&done[i-1]<=t){
                    // Old flags fail the guard. The literal is the complete flag result.
                    normal=true;c.shortcut++;
                }
                if(!normal&&flags&&(fast&2)&&(a[i+1].fast&8)&&side[i+1]==INF&&ren[i+1]&&ren[i+1]+2<=t){
                    bool dataReady=true;int nsrc=0;
                    for(int k=0;k<x.count;k++)if(x.parents[k]!=uint32_t(i-1)){
                        dataReady&=done[x.parents[k]]<=t;nsrc++;
                    }
                    assert(nsrc==2);
                    if(dataReady){side[i+1]=t+1;--avail;c.fires++;}
                }
                if(!normal&&x.fast&&(fast&2)&&(x.fast&4)&&side[i]<=t){
                    // A second comparison would force the taken test whether
                    // the old guard passes or fails. Architectural flags still wait.
                    normal=true;c.early++;
                }
                if(!normal){q[out++]=i;continue;}
                if((load||store)&&!capacity(x)){c.blocked++;q[out++]=i;continue;}
                assert(avail>0);--avail;
                done[i]=t+x.latency;
                if(ctrl){--br;c.wrong+=x.miss;c.site+=x.fast&&x.miss;}
                if(load||store){
                    if(load){--ld;c.loads++;}else{--st;c.stores++;}
                    bool focal=load&&(x.data||a[i+1].data);
                    for(int z=0;z<=x.line2;z++){
                        int ready=access(x.addr+z,false,store,focal,c);
                        if(load)done[i]=max(done[i],ready);
                    }
                    if(focal)c.timing+=done[i]-t;
                    if(pf==1&&load)enqueue(x.addr+1,c);
                    if(pf>=2&&x.center==2){
                        enqueue(x.addr+dist,c);
                        if(pf>=3){enqueue(x.addr+dist+1000,c);enqueue(x.addr+dist-1000,c);}
                    }
                }
            }
            q.resize(out);
            if(!look.empty()&&ld){
                auto&c=counts[allocate>WARM];
                if(int(pending.size())>=slots-2)c.slot++;
                else{access(look.front(),true,false,false,c);look.pop_front();}
            }
            used+=pending.size();
            assert(int(pending.size())<=slots&&allocate-retire<=rob);
        }
        assert(q.empty()&&start>0);
        auto&c=counts[1];
        cout<<pf<<','<<dist<<','<<fast<<','<<slots<<','<<rob<<','<<l1kb<<','<<memcost
            <<','<<t-start<<','<<c.loads<<','<<c.stores<<','<<c.wrong<<','<<c.site
            <<','<<c.fires<<','<<c.early<<','<<c.shortcut<<','<<c.l1<<','<<c.l2<<','<<c.l3<<','<<c.dram
            <<','<<c.timing<<','<<c.ldmiss<<','<<c.merged<<','<<c.rd<<','<<c.trigger<<','<<c.sent<<','<<c.drop
            <<','<<c.consumed<<','<<c.late<<','<<c.blocked<<','<<c.slot<<','<<double(used)/t<<'\n';
    }
};
int main(int argc,char**argv){
    assert(argc==9);vector<Event>a(N+2);ifstream f(argv[1],ios::binary);assert(f.read((char*)a.data(),(N+1)*sizeof(Event)));assert(f.peek()==EOF);
    for(char m:string(argv[4])){
        Sim sim(a,atoi(argv[2]),atoi(argv[3]),m-'0',atoi(argv[5]),atoi(argv[6]),atoi(argv[7]),atoi(argv[8]));sim.run();
    }
}
