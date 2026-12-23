#pragma once
#include "issue26.hh"
#include <queue>
#include <bit>
namespace fill {
using issue::Capture;
using links::Ref;
using Queue=std::priority_queue<int,std::vector<int>,std::greater<int>>;
struct Config {
    int total=800000,warm=150000,width=6,rob=320,mshrs=24,l2=12,llc=36,dram=120;
    int loads=3,alu=6,stores=1,penalty=12,forward=1,rfo=1,fold=1;
};
enum Rule {ALL,FIFO,AGE,USE,ORACLE,CHAIN};
struct Policy {
    std::string label;
    Rule rule;
    int lanes;
    bool shared=false,bank=false;
    int multicast=0,window=0,half=0;
};
#define FSTAT(F) F(loads) F(stores) F(forward) F(split) F(conditional) F(brmiss) F(hit) F(merge) F(late) F(alloc) F(twelve) F(llc) F(dram) F(allocwr) F(linegroups) F(demand) F(multi) F(fan) F(over2) F(over3) F(dupb) F(athead) F(laterolder) F(oldgroups) F(joinaddr) F(joinbranch) F(joinhead) F(natural) F(direct) F(joinchain) F(addr) F(branch) F(chaingroup) F(useful) F(deferred) F(delays) F(headlate) F(addr_late) F(branch_late) F(consumed) F(blocked) F(stall) F(worst) F(released)
struct Counters {
#define FLD(x) U x=0;
 FSTAT(FLD)
#undef FLD
 static void header(){
    std::cout<<"program,roi,width,rob,mshrs,l2,llclat,dramlat,loads_per_cycle,penalty,forward_mode,rfo,fold,mode,lanes,shared,bank,multicast,cycles";
#define NAME(x) std::cout<<"," #x;
 FSTAT(NAME)
#undef NAME
    std::cout<<"\n";
 }
 void print(const char*name,const Config&c,const Policy&p,int cycles)const{
    std::cout<<name;
    for(int x:{c.total-c.warm,c.width,c.rob,c.mshrs,c.l2,c.llc,c.dram,c.loads,c.penalty,c.forward,c.rfo,c.fold})std::cout<<","<<x;
    std::cout<<","<<p.label<<","<<p.lanes<<","<<p.shared<<","<<p.bank<<","<<p.multicast<<","<<cycles;
#define NUM(x) std::cout<<","<<x;
 FSTAT(NUM)
#undef NUM
    std::cout<<"\n";
 }
};
#undef FSTAT
struct Dataset {
    Capture h;
    std::vector<int> offset,edges,store,bank,all,depth;
    Dataset(const char*file,const Config&c):h(file,c.total,c.width,c.rob,c.dram,c.penalty,c.fold),offset(c.total+1),store(c.total,-1),bank(c.total),all(c.total),depth(c.total){
        int ld=0;
        auto add=[&](int x,int n){if(x>=0){offset[x+1]++;all[n]++;}};
        for(int n=0;n<c.total;n++){
            auto&o=h.ops[n];
            for(int x:o.src)add(x,n);
            for(int x:o.raw)add(x,n);
            if(!o.load)continue;
            bank[n]=ld++%c.loads;
            const auto&r=h.q[o.first];assert(!r.write&&r.n==n);
            int latest=*std::max_element(o.raw,o.raw+4);
            if(latest>=0){
                auto w=h.ops[latest].first;
                for(int k=w;k<h.q.size()&&h.q[k].n==latest;k++){
                    const auto &a=h.q[k];
                    if(a.write&&a.ea<=r.ea&&a.ea+a.size>=r.ea+r.size)store[n]=latest;
                }
            }
            if(o.first+1<h.q.size()&&h.q[o.first+1].n==n&&!h.q[o.first+1].write)
                throw std::runtime_error("multiple read operands");
        }
        for(int i=1;i<=c.total;i++)offset[i]+=offset[i-1];
        edges.resize(offset.back());auto current=offset;
        for(int n=0;n<c.total;n++){
            for(int x:h.ops[n].src)if(x>=0)edges[current[x]++]=n;
            for(int x:h.ops[n].raw)if(x>=0)edges[current[x]++]=n;
        }
        // Retrospective hint only, a long local dependence chain or known branch mistake.
        for(int n=c.total-1;n>=0;n--){
            int maxd=0;
            for(int k=offset[n];k<offset[n+1];k++){
                int child=edges[k];auto&o=h.ops[child];if(child-n>64)continue;
                int v=o.miss?256:o.load?20+std::min(100,o.lat):1;
                maxd=std::max(maxd,v+depth[child]*3/4);
            }
            depth[n]=maxd;
        }
    }
};
struct Waiting {int n;U bytes;};
struct Miss {
    int init=0,when=0;
    std::vector<Waiting> readers;
};
struct Request {
    U line,bytes;
    int n,arrive,ready;
};
struct Meta {
    int dis=0,issued=0,out=0,retired=0,waiting=0;
};
// Optional observers can shorten a completed prior read's reuse on L1 hits.
// With no observer this is the original response arbitration model.
struct Kernel;
struct Observer {
    virtual void redirect(Kernel& k){}
    virtual void completed(int n,int tick){}
    virtual void write(U line,int n,int tick){}
    virtual void request(int n,int tick){}
    virtual int latency(U line,int n,int tick,int head){return 4;}
    virtual ~Observer(){}
};
struct Kernel {
    Observer *obs=nullptr;
    const Dataset&d;
    const Config&c;
    const Policy&p;
    Counters stats;
    int tick=0,head=0,tail=0,warmtime=0,recovery=-1,allowed=0;
    const Capture&h;
    std::vector<Meta> info;
    std::vector<int> deps;
    Cache<64,8> l1;
    Cache<1024,8> l2;
    Cache<4096,16> llc;
    std::unordered_map<U,Miss> inflight;
    static constexpr int Q=512;
    std::array<std::vector<int>,Q> ready,finished;
    std::array<std::vector<U>,Q> arrivals;
    std::deque<U> fills;
    Queue alu,loads,stores;
    std::vector<Request> returns;
    std::vector<int> coast;
    Kernel(const Dataset&data,const Config&cfg,const Policy&mode):d(data),c(cfg),p(mode),h(data.h),info(c.total),deps(data.all){
        assert(c.dram<Q&&c.llc<Q&&c.l2<Q&&c.loads<=8);
        inflight.reserve(c.mshrs*2);returns.reserve(c.rob*2);coast.reserve(c.rob);
    }
    void schedule(int n){
        const auto&o=h.ops[n];
        if(o.load)loads.push(n);else if(o.store)stores.push(n);else alu.push(n);
    }
    void complete(int n){
        auto&v=info[n];assert(!v.out&&v.issued>0);v.out=tick;
        if(obs&&h.ops[n].load)obs->completed(n,tick);
        if(n==recovery){allowed=tick+c.penalty;recovery=-1;}
        for(int j=d.offset[n];j<d.offset[n+1];++j){
            int child=d.edges[j];assert(deps[child]>0);
            if(--deps[child]==0&&child<tail&&info[child].dis+2<=tick)schedule(child);
        }
    }
    void deliver(int n){
        auto &v=info[n];assert(v.waiting>0&&v.issued+(obs?1:4)<=tick);
        if(!--v.waiting)complete(n);
    }
    struct Features {int direct=0,load=0,br=0,chain=0;};
    Features feature(int n,int depth=0)const{
        Features f;
        for(int j=d.offset[n];j<d.offset[n+1];j++){
            int x=d.edges[j],start=j;
            while(j+1<d.offset[n+1]&&d.edges[j+1]==x)++j;
            if(x>=tail||deps[x]!=j-start+1)continue;
            auto&o=h.ops[x];f.direct++;f.load+=o.load;f.br+=o.cond;
            if(o.load||o.cond)f.chain++;
            else if(depth>0&&!o.store)f.chain+=feature(x,depth-1).chain>0;
        }
        return f;
    }
    void enqueue_line(U line){
        auto it=inflight.find(line);assert(it!=inflight.end());auto&r=it->second;
        l1.access(line);l2.access(line);llc.access(line);
        int num=r.readers.size();
        if(num>0){
            bool roi=r.init>=c.warm;
            int leader=r.readers.front().n;
            if(roi){
                stats.linegroups++;stats.demand+=num;stats.multi+=num>1;stats.fan+=num>1?num:0;
                stats.over2+=num>2;stats.over3+=num>3;
            }
            int oldest=INT_MAX,banks=0;
            for(auto &z:r.readers){
                auto n=z.n;
                if(roi&&num>1){
                    int bit=1<<d.bank[n];stats.dupb+=bool(banks&bit);banks|=bit;
                    auto f=feature(n,3);stats.athead+=n==head;
                    stats.laterolder+=n<leader;
                    stats.direct+=f.direct>0;stats.addr+=f.load>0;stats.branch+=f.br>0;
                    stats.useful+=f.br||f.load;
                    if(n!=leader){
                        stats.joinaddr+=f.load>0;stats.joinbranch+=f.br>0;stats.joinhead+=n==head;
                        auto g=feature(leader,3);stats.natural+=!g.br&&!g.load&&(f.br||f.load);
                        stats.joinchain+=f.chain>0;stats.chaingroup+=!g.chain&&f.chain;
                    }
                    oldest=std::min(oldest,n);
                }
                int available=tick;
                if(p.half){
                    bool high=p.half==2&&std::countr_zero(r.readers.front().bytes)>=32;
                    U first=high?(0xffffffffULL<<32):0xffffffffULL;
                    available+=bool(z.bytes&~first);
                }
                returns.push_back({line,z.bytes,n,tick,available});
            }
            if(roi&&num>1)stats.oldgroups+=oldest<leader;
        }
        inflight.erase(it);
    }
    I rank(const Request&r)const{
        if(p.rule==FIFO)return 0;
        I band=0;
        if(p.rule==USE){
            auto f=feature(r.n);band=(r.n==head)?8:f.br?6:f.load?4:f.direct?2:0;
        }
        if(p.rule==CHAIN){
            auto f=feature(r.n,3);band=(r.n==head)?8:f.chain?6:f.direct?2:0;
        }
        if(p.rule==ORACLE)band=(r.n==head?800:d.depth[r.n]);
        return band*(1LL<<32)-r.n;
    }
    int repay(){
        int used=0,busy=0;
        auto consume=[&](const Request&r){
            int delay=(tick>r.ready)?p.window:0;
            if(r.n>=c.warm){
                int wait=tick-r.arrive+delay;auto f=feature(r.n);
                stats.released++;stats.delays+=wait;stats.deferred+=wait>0;
                stats.headlate+=wait&&r.n==head;stats.addr_late+=wait&&f.load;stats.branch_late+=wait&&f.br;
                stats.worst=std::max(stats.worst,U(wait));
            }
            if(delay)finished[(tick+delay)%Q].push_back(r.n);else deliver(r.n);
        };
        if(p.rule==ALL){
            for(auto&r:returns)consume(r);returns.clear();return 0;
        }
        while(!returns.empty()&&used<p.lanes){
            int best=-1;I score=LLONG_MIN;
            for(int j=0;j<returns.size();j++){
                auto&r=returns[j];if(r.ready>tick)continue;if(p.bank&&(busy&(1<<d.bank[r.n])))continue;
                I value=rank(r);if(value>score){score=value;best=j;}
            }
            if(best<0)break;
            auto z=returns[best];busy|=1<<d.bank[z.n];
            returns.erase(returns.begin()+best);
            consume(z);used++;stats.consumed+=z.n>=c.warm;
            if(p.multicast){
                int part=p.multicast;U low=std::countr_zero(z.bytes)/part;
                U chunk=part==64?~0ULL:((1ULL<<part)-1)<<(low*part);
                if(z.bytes&~chunk)continue;
                for(int j=returns.size()-1;j>=0;j--){
                    auto &y=returns[j];
                    if(z.line==y.line&&y.ready<=tick&&!(y.bytes&~chunk)){
                        consume(y);returns.erase(returns.begin()+j);
                    }
                }
            }
        }
        return p.shared?used:0;
    }
    void miss(U line,int n,bool write,U bytes){
        bool roi=n>=c.warm;
        if(l1.hit(line)){
            l1.access(line);
            if(!write){
                int delay=obs?obs->latency(line,n,tick,head):4; assert(delay>=1&&delay<=4);
                finished[(tick+delay)%Q].push_back(n);if(roi)stats.hit++;
            }
            return;
        }
        auto it=inflight.find(line);
        if(it==inflight.end()){
            assert(inflight.size()<c.mshrs);
            int latency;
            if(l2.hit(line)){latency=c.l2;l2.access(line);if(roi)stats.twelve++;}
            else if(llc.hit(line)){latency=c.llc;llc.access(line);if(roi)stats.llc++;}
            else{latency=c.dram;if(roi)stats.dram++;}
            int when=latency+tick;
            it=inflight.try_emplace(line,Miss{n,when,{}}).first;
            arrivals[when%Q].push_back(line);
            if(roi){stats.alloc++;stats.allocwr+=write;}
        }else if(!write){
            if(it->second.when<tick+4){
                if(roi)stats.late++;
                finished[(tick+4)%Q].push_back(n);return;
            }
            if(roi)stats.merge++;
        }
        if(!write)it->second.readers.push_back({n,bytes});
    }
    bool additional(U line)const{return !l1.hit(line)&&inflight.find(line)==inflight.end();}
    void rfo(int n){
        if(!c.rfo||!h.ops[n].store)return;
        for(int i=h.ops[n].first;i<h.q.size()&&h.q[i].n==n;i++){
            const auto &r=h.q[i];if(!r.write)continue;
            for(U x=r.ea>>6;x<=(r.ea+r.size-1)>>6;x++){
                if(obs)obs->write(x,n,tick);
                if(inflight.size()<c.mshrs||!additional(x))miss(x,n,true,0);
            }
        }
    }
    bool issue_load(int n){
        bool roi=n>=c.warm;auto &v=info[n];
        auto &o=h.ops[n];const auto &r=h.q[o.first];
        int st=d.store[n];
        bool forward=c.forward&&st>=0&&(c.forward>1||!info[st].retired||info[st].retired>=tick-8);
        if(forward){
            v.waiting=1;
            if(roi)stats.forward++;
            finished[(tick+4)%Q].push_back(n);
        }else{
            U lo=r.ea>>6,hi=(r.ea+r.size-1)>>6;
            if(inflight.size()+hi-lo+1>c.mshrs){
                int need=additional(lo)+(hi!=lo&&additional(hi));
                if(inflight.size()+need>c.mshrs){if(roi)stats.blocked++;return false;}
            }
            v.waiting=hi-lo+1;
            if(obs)obs->request(n,tick);
            if(roi)stats.split+=hi!=lo;
            for(U x=lo;x<=hi;x++){
                U begin=x==lo?(r.ea&63):0;
                U end=std::min(U(64),r.ea+r.size-(x<<6));
                U mask=end-begin==64?~0ULL:((1ULL<<(end-begin))-1)<<begin;
                miss(x,n,false,mask);
            }
        }
        v.issued=tick;if(roi)stats.loads++;
        rfo(n);return true;
    }
    int run(){
        while(head<c.total){
            ++tick;
            if(tick>c.total*300)throw std::runtime_error("deadlock");
            auto &mature=ready[tick%Q];
            for(int n:mature)if(!deps[n])schedule(n);
            mature.clear();
            auto &done=finished[tick%Q];
            for(int n:done){
                if(h.ops[n].load)deliver(n);else complete(n);
            }
            done.clear();
            auto &lines=arrivals[tick%Q];
            for(auto x:lines)fills.push_back(x);
            lines.clear();
            if(!fills.empty()){enqueue_line(fills.front());fills.pop_front();}
            int ports=c.loads-repay();
            for(int j=0;j<c.width&&head<tail&&info[head].out&&info[head].out<tick;j++){
                info[head].retired=tick;++head;
                if(head==c.warm)warmtime=tick;
            }
            if(obs&&recovery>=0)obs->redirect(*this);
            if(recovery<0&&tick>=allowed){
                for(int j=0;j<c.width&&tail<c.total&&tail<head+c.rob;j++){
                    auto &o=h.ops[tail];auto &u=info[tail];
                    u.dis=tick;ready[(tick+2)%Q].push_back(tail);
                    if(tail>=c.warm){
                        stats.stores+=o.store;stats.conditional+=o.cond;stats.brmiss+=o.miss;
                    }
                    int n=tail++;
                    if(o.miss&&c.penalty>0){recovery=n;break;}
                }
            }
            for(int j=0;j<c.alu&&!alu.empty();j++){
                int n=alu.top();alu.pop();
                info[n].issued=tick;finished[(tick+1)%Q].push_back(n);
            }
            for(int j=0;j<c.stores&&!stores.empty();j++){
                int n=stores.top();stores.pop();
                info[n].issued=tick;rfo(n);finished[(tick+1)%Q].push_back(n);
            }
            while(ports>0&&!loads.empty()&&coast.size()<8){
                int n=loads.top();loads.pop();
                if(issue_load(n))--ports;else coast.push_back(n);
            }
            if(!coast.empty()&&head>=c.warm)stats.stall++;
            for(auto n:coast)loads.push(n);
            coast.clear();
        }
        assert(warmtime>0);
        assert(stats.loads+stats.split==stats.forward+stats.hit+stats.late+stats.released);
        return tick-warmtime;
    }
};
} // namespace fill
