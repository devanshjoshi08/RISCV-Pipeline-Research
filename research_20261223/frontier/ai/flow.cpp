#define RING_LIB
#include "rings.cpp"
#include <deque>
// Fixed issue pressure and constant fill latency. This tests traffic resilience, never IPC.
namespace flow {
struct Event{
    U pc;I line;int t,issue;bool wr,head;
};
struct Stride{
    U pc=0; I prev=0,step=0; int run=0;
    void see(const Event&e){
        I d=e.line-prev;
        run=pc==e.pc&&d==step?min(run+1,7):0;
        pc=e.pc;prev=e.line;step=d;
    }
    I guess(const Event&e,int lead)const{
        if(pc==e.pc&&run>=2&&step>0&&step<=4)return e.line+step*lead;
        return -1;
    }
};
struct Tag{
    int id=-1,generation=-1,interval=0,stamp=0;
};
Tag classify(const Detector&d,I x,int epoch){
    for(int k=0;k<slots;++k){
        auto&r=d.ring[k];
        if(r.live(epoch)&&x>=r.base-1&&x<=r.base+r.span)return {k,r.generation};
    }
    return {};
}
struct Request{
    I line;int at;Tag owner;bool pf,wr,wait=false;
};
struct LineSlot {
    I line=-1;
    Tag owner;
    int recent=0;
    bool dirty=false,prefetched=false,wait=false;
    unsigned rrpv=3;
};
enum Mode{BASE,SRRIP,BRRIP,RING,RING_LRU,OWNERLESS,GENERIC,GURING,GULRU,PCC,PCCX,ETA,ETAX,GUPCCX,GUETAX,END};
const char*names[]={"lru","srrip","brrip","ring","ringlru","noexpire","mru","ringguard","lruguard","pcc","pccx","eta","etax","pccguard","etaguard"};
struct Model{
    vector<array<LineSlot,8>>bank;
    unordered_map<I,Request> pending;
    deque<I>returns;
    Mode mode;
    int latency,event=0,counter=0,nowmacro=0;
    int demand=0,cold=0,wait=0,merge=0,prefetch=0,late=0,timely=0,discarded=0,wb=0,overflows=0,peak=0;
    Model(int kb,Mode p,int latency):bank(kb*2),mode(p),latency(latency){}
    I rank(const LineSlot&b,const Detector&d,int epoch,bool active)const{
        if(b.line<0)return 1LL<<60;
        I age=event-b.recent;
        if((mode==GURING||mode==GULRU||mode==GUPCCX||mode==GUETAX)&&b.prefetched&&age<256)return age-(1LL<<52);
        if(mode==BASE||mode==GULRU)return age;
        if(mode>=PCC){
            int time=nowmacro-b.owner.stamp,period=b.owner.interval;
            bool expire=mode!=PCC&&mode!=ETA;
            if(time<16)return age-(1LL<<51);
            if(!period||(expire&&time>period+32))return (1LL<<48)+age;
            if(mode==ETA||mode==ETAX||mode==GUETAX)return abs(period-time);
            return (I(period)<<23)-age;
        }
        if(mode==SRRIP||mode==BRRIP)return b.rrpv;
        if(mode==GENERIC)return -age;
        if(!active)return age;
        auto z=b.owner;
        if(z.id<0)return (1LL<<49)+age;
        auto&r=d.ring[z.id];
        if(mode!=OWNERLESS&&(z.generation!=r.generation||!r.live(epoch)))return (1LL<<49)+age;
        return (r.span<<24)+(mode==RING_LRU?age:-age);
    }
    void retire(int t,int epoch,const Detector&d,bool active,bool score){
        while(!returns.empty()){
            auto ptr=pending.find(returns.front());
            auto&a=ptr->second;
            if(a.at>t)break;
            ++event;
            auto&s=bank[a.line%bank.size()];
            LineSlot*pick=nullptr;I best=LLONG_MIN;
            for(auto&b:s){
                I k=rank(b,d,epoch,active);
                if(k>best){best=k;pick=&b;}
            }
            if(score){wb+=pick->dirty;discarded+=pick->prefetched;}
            if(mode==SRRIP||mode==BRRIP){
                unsigned add=3-pick->rrpv;
                for(auto&b:s)b.rrpv+=add;
            }
            unsigned rrpv=mode==BRRIP&&++counter%32?3:2;
            *pick={a.line,a.owner,event,a.wr,a.pf&&!a.wait,false,rrpv};
            pending.erase(ptr);returns.pop_front();
        }
    }
    void access(I x,int t,Tag tag,bool wr,bool pf,bool score){
        ++event;
        if(score&&!pf)++demand;
        for(auto&b:bank[x%bank.size()]){
            if(b.line==x){
                if(pf)return;
                if(score&&b.prefetched)++timely;
                b.prefetched=false;b.recent=event;b.dirty|=wr;b.rrpv=0;
                if(tag.id>=0||mode>=PCC)b.owner=tag;
                return;
            }
        }
        auto ptr=pending.find(x);
        if(ptr!=pending.end()){
            if(!pf){
                auto&r=ptr->second;
                if(score){
                    ++wait;
                    if(r.pf&&!r.wait)++late;
                    else ++merge;
                }
                r.wr|=wr;r.wait=true;
                if(tag.id>=0||mode>=PCC)r.owner=tag;
            }
            return;
        }
        if(pf&&pending.size()>=24)return;
        if(score){
            if(pf)++prefetch;
            else{++cold;++wait;}
            overflows+=pending.size()>=32;
            peak=max(peak,int(pending.size()+1));
        }
        pending.emplace(x,Request{x,t+latency,tag,pf,wr});
        returns.push_back(x);
    }
};
U mix(U x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
struct Setup{
    int width,jitter,depth,retire,fill,ipc,kb;
    bool issuelearn;
};
void replay(const vector<Event>&v,int n,int warm,const char*name,Setup s){
    vector<int>order(v.size());
    vector<Event>seq=v;
    int j=0;
    for(auto&e:seq){
        e.issue=(e.t-1)/s.ipc+1+mix(e.pc^(e.line*17+e.t))%(s.jitter+1);
        order[j]=j;++j;
    }
    if(s.jitter)stable_sort(order.begin(),order.end(),[&](int a,int b){return seq[a].issue<seq[b].issue;});
    Detector d;Stride st[64];int epoch=0;
    bool compare=bool(getenv("COMPARE"));
    struct Ghost{int first=0,last=0,interval=0;};
    unordered_map<I,Ghost>ghost;
    unordered_map<U,int>period;
    auto train=[&](const Event&e){
        if(!e.head)return;
        if(compare){
            auto&g=ghost[e.line];
            if(!g.first||e.t-g.last>32){
                if(g.first)g.interval=e.t-g.first;
                g.first=e.t;
            }
            g.last=e.t;
            if(g.interval)period[e.pc]=g.interval;
        }
        epoch=e.t;
        d.inspect({e.pc,e.line,e.t,e.wr});
        if(!e.wr)st[(e.pc^(e.pc>>6)^(e.pc>>12))&63].see(e);
    };
    vector<Model>c;
    for(int p=0;p<(compare?END:GURING);++p)c.emplace_back(s.kb,Mode(p),s.fill);
    int old=0,active=0,refs=0,owned=0,issued=0;
    size_t frontier=0;
    for(int k:order){
        auto&e=seq[k];int now=e.issue;
        if(!s.issuelearn){
            while(frontier<seq.size()&&(seq[frontier].t-1)/s.ipc+1+s.retire<=now){
                assert(seq[frontier].issue<=now);
                train(seq[frontier++]);
            }
        }else{
            Event q=e;q.t=now*s.ipc;train(q);
        }
        bool enabled=d.live(epoch)>=2;
        if(now!=old){
            for(auto&m:c){m.nowmacro=now*s.ipc;m.retire(now,epoch,d,enabled,now*s.ipc>warm);}
            old=now;
        }
        Tag tag=classify(d,e.line,epoch);tag.stamp=now*s.ipc;if(compare)tag.interval=period[e.pc];
        bool score=e.t>warm;
        if(score){active+=enabled;refs++;owned+=tag.id>=0;}
        for(auto&m:c)m.access(e.line,now,tag,e.wr,false,score);
        if(!e.wr&&e.head&&s.depth){
            I predicted=st[(e.pc^(e.pc>>6)^(e.pc>>12))&63].guess(e,s.depth);
            if(predicted>=0&&(predicted>>6)==(e.line>>6)){
                if(score)issued++;
                Tag pf=classify(d,predicted,epoch);pf.stamp=tag.stamp;pf.interval=tag.interval;
                for(auto&m:c)m.access(predicted,now,pf,false,true,score);
            }
        }
    }
    for(auto&m:c)cout<<name<<','<<n-warm<<','<<s.kb<<','<<s.width<<','<<s.ipc<<','<<s.jitter<<','<<s.depth<<','<<s.retire<<','<<s.fill<<','<<s.issuelearn<<','<<names[m.mode]<<','<<refs<<','<<owned<<','<<active<<','<<issued<<','<<m.cold<<','<<m.wait<<','<<m.merge<<','<<m.prefetch<<','<<m.late<<','<<m.timely<<','<<m.discarded<<','<<m.wb<<','<<m.overflows<<','<<m.peak<<'\n';
}
void run(int argc,char**argv){
    assert(argc==6);
    int n=atoi(argv[3]),warm=atoi(argv[4]),width=atoi(argv[5]);Stream f(argv[1]);Rec r;
    vector<Event>v;
    for(int i=1;i<=n;++i){
        if(!f.read(r))throw runtime_error("short");
        auto emit=[&](U a,bool wr){
            if(!a)return;
            for(U x=a>>6;x<=((a+width-1)>>6);++x)v.push_back({r.pc,I(x),i,0,wr,x==(a>>6)});
        };
        for(U a:r.rd)emit(a,false);
        for(U a:r.wr)emit(a,true);
    }
    for(int kb:{32,64}){
        if(getenv("COMPARE")){
            replay(v,n,warm,argv[2],{width,12,0,32,12,4,kb,false});
            replay(v,n,warm,argv[2],{width,12,8,32,12,4,kb,false});
            replay(v,n,warm,argv[2],{width,8,8,32,12,2,kb,false});
            continue;
        }
        replay(v,n,warm,argv[2],{width,0,0,32,12,4,kb,false});
        replay(v,n,warm,argv[2],{width,12,0,32,12,4,kb,false});
        replay(v,n,warm,argv[2],{width,12,8,32,12,4,kb,false});
        replay(v,n,warm,argv[2],{width,12,8,32,12,4,kb,true});
    }
}
}
int main(int argc,char**argv){flow::run(argc,argv);}
