#include "ai.hh"
#include <climits>
#include <set>
// All policies are diagnostics. ETA is inspired by Mockingjay, with unlimited training and fine-grained timestamps.
struct Access{U line,pc;unsigned off;int t,next=INT_MAX;bool store=false;};
struct Count{int loads=0,stores=0,evicts=0,bypasses=0;};
void report(const char* name,int width,int merge,int kb,int n,const char* mode,const Count& c){
    cout<<name<<','<<width<<','<<merge<<','<<kb<<','<<n<<','<<mode<<','<<c.loads<<','<<c.stores<<','<<c.evicts<<','<<c.bypasses<<'\n';
}
Count fullassoc(const vector<Access>&v,int warm,int kb,bool opt){
    Count c;
    struct Line{int cost;bool dirty;};
    unordered_map<U,Line>data;
    set<pair<int,U>>order;
    int i=0;
    for(auto&a:v){
        ++i; bool score=a.t>warm;
        auto old=data.find(a.line);
        bool dirty=a.store;
        if(old!=data.end()){
            dirty|=old->second.dirty;
            order.erase({old->second.cost,a.line});
        }else{
            if(score)(a.store?c.stores:c.loads)++;
            if(int(data.size())==kb*16){
                auto worst=*order.rbegin();
                if(opt&&!a.store&&a.next>=worst.first){if(score)++c.bypasses;continue;}
                if(score)c.evicts+=data.at(worst.second).dirty;
                order.erase(worst);data.erase(worst.second);
            }
        }
        int cost=opt?a.next:-i;
        data[a.line]={cost,dirty};order.emplace(cost,a.line);
    }
    return c;
}
struct Entry {U line=~U(0);int due=0;bool dirty=false;};
struct Bank {int clock=0;Entry e[8];};
struct Seen {int t=0;U id;};
struct D {int next=0;};
enum Policy{LRU,OPT,BEL,PC,PH,OH,PHS,PCG,PHG,OHG,PHGS,PHGN,PHG16,PHG64,PHG256,PHG1024,PHGD,PHGD64,PHGE,PHGEX,END};
const char* label[]={"lru","opt","belady","pc","ph","phoff","phsmooth","pcglobal","phglobal","phoffglobal","phglobalsmooth","phglobal_nobypass","late16","late64","late256","late1024","oracle_dead","oracle_dead64","oracle_late","oracle_late64"};
template<Policy K>
Count replay(const vector<Access>&seq,int warm,int kb){
    Count c;vector<Bank>sets(kb*2);
    unordered_map<U,Seen>history;
    unordered_map<U,D>delta;
    constexpr bool global=K>=PCG;
    constexpr bool smooth=K==PHS||K==PHGS;
    constexpr bool hitkey=K>=PH&&K!=PCG;
    constexpr bool offkey=K==OH||K==OHG;
    constexpr int timeout=K==PHG16?16:K==PHG64||K==PHGD64?64:K==PHG256?256:K==PHG1024?1024:INT_MAX;
    for(auto&a:seq){
        auto&s=sets[a.line%sets.size()];int t=global?a.t:++s.clock;
        Entry*pick=nullptr;bool hit=false;
        int rank=INT_MIN;
        for(auto&x:s.e){
            if(x.line==a.line){pick=&x;hit=true;break;}
            int eta=K==LRU?-x.due:K==BEL||K==OPT?x.due:abs(x.due-t);
            if constexpr(timeout!=INT_MAX){
                if(t-x.due>timeout)eta+=100000000;
            }
            if(!pick||x.line==~U(0)||(pick->line!=~U(0)&&(eta>rank||(eta==rank&&x.due<pick->due)))){
                pick=&x;rank=eta;
            }
        }
        int due=K==LRU?t:a.next;
        if constexpr (K>=PC) {
            U id=(a.pc<<7)|U(hitkey&&hit)|(offkey?(a.off<<1):0);
            auto&prev=history[a.line];
            if(prev.t){
                int dt=max(1,t-prev.t);int&d=delta[prev.id].next;
                if(smooth&&d&&dt!=d)d+=(dt>d?1:-1)*max(1,abs(dt-d)/16);
                else d=dt;
            }
            prev={t,id};
            due=t+max(1,delta[id].next);
            if constexpr(K==PHGD||K==PHGD64){
                if(a.next==INT_MAX)due=INT_MAX;
            }
            if constexpr(K==PHGE||K==PHGEX){
                if(a.next==INT_MAX||seq[a.next].t>due+(K==PHGE?0:64))due=INT_MAX;
            }
        }
        bool score=a.t>warm;
        if(!hit){
            if(score)(a.store?c.stores:c.loads)++;
            if(!a.store&&pick->line!=~U(0)&&(K==OPT?due>=rank:K>=PC&&K!=PHGN&&(due-t)>rank)){
                if(score)++c.bypasses;
                continue;
            }
            if(score)c.evicts+=pick->dirty;
            *pick={a.line,due,a.store};
        }else{
            pick->dirty|=a.store;pick->due=due;
        }
    }
    return c;
}
template<Policy K=LRU, Policy E=PHG16>
void run(const vector<Access>&seq,int warm,int kb,const char* name,int width,int merge,int n){
    report(name,width,merge,kb,n-warm,label[K],replay<K>(seq,warm,kb));
    if constexpr(K+1<E)run<Policy(K+1),E>(seq,warm,kb,name,width,merge,n);
}
int main(int argc,char**argv){
    assert(argc==7);
    int n=atoi(argv[3]),warm=atoi(argv[4]),width=atoi(argv[5]),merge=atoi(argv[6]);
    Stream f(argv[1]);Rec r;
    vector<Access>v;v.reserve(n);
    unordered_map<U,int>last;
    for(int i=1;i<=n;++i){
        if(!f.read(r))throw runtime_error("short");
        auto emit=[&](U a,bool wr){
            if(!a)return;
            for(U line=a>>6;line<=((a+width-1)>>6);++line){
                if(merge&&!wr&&last[line]>0&&i-last[line]<=merge)continue;
                last[line]=wr?0:i;
                v.push_back({line,r.pc,unsigned(a&63),i,INT_MAX,wr});
            }
        };
        for(U a:r.rd)emit(a,false);
        for(U a:r.wr)emit(a,true);
    }
    last.clear();
    for(int i=int(v.size());i-->0;){
        auto&r=v[i];auto&slot=last[r.line];
        if(slot)r.next=slot;
        slot=i;
    }
    for(int kb:{32,64}){
        if(getenv("LATE"))run<PHG,END>(v,warm,kb,argv[2],width,merge,n);
        else run(v,warm,kb,argv[2],width,merge,n);
        report(argv[2],width,merge,kb,n-warm,"full_lru",fullassoc(v,warm,kb,false));
        report(argv[2],width,merge,kb,n-warm,"full_opt",fullassoc(v,warm,kb,true));
    }
}
