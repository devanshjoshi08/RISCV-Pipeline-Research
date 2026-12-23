// Screening model of demand coverage, not a CPU. Tag geometry and visible latency only.
// Each correct-path taken PC hits or misses the single-cycle L1 BTB. Lookup interval
// is derived from unaligned 32-byte runs. Extra latency is additive at the prediction
// source. Compare direct addressing, temporal rows, and recent-successor alternatives.
#include "edges.h"
#include <numeric>
using namespace std;
constexpr u64 EMPTY=~0ull;
struct Cache {
    struct Line { u64 pc=EMPTY;int id=0,stamp=-1; };
    vector<array<Line,8>> data;
    int entries;
    Cache(int n):data(n/8),entries(n){
        int i=0;for(auto &s:data)for(auto &l:s)l.id=i++;
        if(i!=n)abort();
    }
    Line &lookup(u64 pc,bool &hit){
        auto& s=data[u32((__uint128_t(mix(pc))*data.size())>>64)];
        int i=0;while(i<8&&s[i].pc!=pc)++i;
        hit=i<8;if(!hit)i=7;
        auto l=s[i];while(i>0){s[i]=s[i-1];i--;}
        s[0]={pc,l.id,hit?l.stamp:-1};
        return s[0];
    }
};
struct Buffer{
    struct Item {u64 pc=EMPTY;int ready=0;};
    vector<Item> line;
    int head=0;
    Buffer(int n):line(n){}
    int use(u64 pc,int now,int limit){
        int ready=limit;
        for(auto& e:line)if(e.pc==pc){ready=min(ready,e.ready);e.pc=EMPTY;}
        return max(now,ready);
    }
    // The screening model favours prior algorithms by merging duplicates on enqueue.
    bool put(u64 pc,int ready){
        if(pc==EMPTY)return false;
        for(auto& e:line)if(e.pc==pc){e.ready=min(e.ready,ready);return false;}
        line[head]={pc,ready};head=(head+1)%line.size();return true;
    }
};
enum Mode {ORD,FIFO,ROT,SERIAL,NEXT,HLOG,IDX,PHANTOM,IDEAL}; // NEXT reads one extra successor address at each L1 miss
struct Setup{
    const char* label;
    Mode mode;
    int n,lat,cols,buf,aux;
};
struct Trial{
    const Setup p;
    Cache l2,assoc;
    Buffer pb;
    vector<u64> payload,way;
    vector<int> ptr,rev,seq,succ;
    int head=0,order=0,prev=-1,cycle=0,serve=0,active=0;
    long long count=0,miss=0,pbh=0,late=0,extra=0,read=0,words=0,issued=0,writes=0,links=0,stale=0,kmiss=0,delay=0,fold=0;
    Trial(Setup s):p(s),l2(s.n),assoc(max(8,s.aux)),pb(s.buf),payload(p.n,EMPTY),way(p.n,EMPTY),ptr(p.n),rev(p.n),seq(max(1,s.aux),-1),succ(p.n,-1){
        iota(ptr.begin(),ptr.end(),0);iota(rev.begin(),rev.end(),0);
    }
    int ring(int i){return i%p.n;}
    void fetch(u64 pc,int when,bool roi){
        if(pb.put(pc,when))issued+=roi;
    }
    void demand(u64 pc,int delta,bool roi,bool kernel){
        cycle+=delta;
        const int now=cycle;
        bool hit;auto& key=l2.lookup(pc,hit);const int id=key.id;
        int old=ptr[id];
        bool row=(p.mode==FIFO||p.mode==ROT||p.mode==SERIAL);
        if(p.mode==FIFO&&hit&&payload[old]!=pc){hit=false;stale+=roi;}
        const int nominal=hit?p.lat:9;
        int finish=pb.use(pc,now,now+nominal);
        if(p.mode==IDEAL&&hit)finish=now;
        bool via=finish<now+nominal;
        if(roi){
            count++;miss+=!hit;kmiss+=kernel;
            pbh+=via&&finish==now;late+=via&&finish!=now;
            extra+=finish-now;
            if(!via){read++;words+=row&&hit?p.cols:1;}
            delay+=delta;
        }
        if(row&&hit&&!via){
            // Aligned rows of independently identifiable branch records.
            const int base=old-old%p.cols;
            for(int j=0;j<p.cols;j++)if(base+j!=old)fetch(payload[base+j],finish,roi);
        }
        if(p.mode==ROT||p.mode==SERIAL){
            int dest=head;
            if(p.mode==SERIAL&&hit)dest=old;
            else head=(head+1)%p.n;
            if(old!=dest){
                swap(payload[old],payload[dest]);
                swap(ptr[id],ptr[rev[dest]]);swap(rev[old],rev[dest]);writes+=2*roi;
            }else writes+=!hit&&roi;
            payload[dest]=pc;
        }else if(p.mode==FIFO&&!hit){
            // One copy, pointer in directory, verify on access; overwritten pointers are stale.
            ptr[id]=head;payload[head]=pc;
            head=(head+1)%p.n;writes+=roi;
        }else if(!hit){writes+=roi;}
        if(p.mode==NEXT){
            // Optimistic Markov per L2 entry, independently readable at lookup.
            if(hit&&succ[id]>=0){
                fetch(way[succ[id]],now+3,roi);read+=roi;words+=roi;
            }
            if(!hit)succ[id]=-1;
            if(prev>=0){succ[prev]=id;links+=roi;}
        }
        if(p.mode==IDX||p.mode==HLOG||p.mode==PHANTOM){
            bool present;
            auto& index=assoc.lookup(pc,present);
            const int at=index.stamp;
            if(p.mode==IDX){
                if(present&&at>=0){
                    fetch(way[at],now+3,roi);read+=roi;words+=roi;
                }
                // Store successor using index of previous access if still present.
                if(prev>=0){
                    auto q=way[prev];
                    if(q!=EMPTY){
                        auto& s=assoc.data[u32((__uint128_t(mix(q))*assoc.data.size())>>64)];
                        for(auto& x:s)if(x.pc==q){x.stamp=id;links+=roi;break;}
                    }
                }
            }else{
                // A duplicate-allowing sequence of historical L2 IDs (or PC records).
                // One history row read and speculative lookahead, no past-the-tail use.
                if(present&&at>=0&&order-at<=p.aux&&at+1<order&&(!via||p.mode==HLOG)){
                    int n=min(p.cols,order-at-1);
                    if(p.mode==PHANTOM){read+=roi;words+=n*roi;}
                    for(int k=1;k<=n;++k){
                        int ref=seq[(at+k)%p.aux];
                        if(p.mode==HLOG){
                            // Optimistic one auxiliary port, one read per cycle (contention counted).
                            int issue=max(active,now+1);active=issue+1;
                            fetch(way[ref],issue+2,roi);read+=roi;words+=roi;
                        }else fetch(way[ref],now+3,roi);
                    }
                }
                seq[order%p.aux]=id;index.stamp=order++;links+=roi;
            }
        }
        way[id]=pc;prev=id;cycle=finish;
    }
};
int main(int argc,char**argv){
    if(argc!=5)return 1;
    auto a=read_edges(argv[1]);int n=stoi(argv[3]),c1=stoi(argv[4]),warm=500000;
    Cache l1(c1);
    // Nominal 8192 x 54 bits. 16-bit tags and a 38-bit type/target payload are a modeling
    // abstraction. Row-based and moving schemes pay additional tag/locator storage.
    const vector<Setup> configs={
        {"base",ORD,8192,3,1,16,0},{"capacity",ORD,12288,3,1,16,0},{"headroom",IDEAL,8192,3,1,16,0},
        {"fifo4",FIFO,5248,4,4,16,0},{"fifo8",FIFO,5248,4,8,16,0},{"fifo8fast",FIFO,5248,3,8,16,0},
        {"rot4",ROT,4480,4,4,16,0},{"rot8",ROT,4480,4,8,16,0},
        {"insert8",SERIAL,4480,4,8,16,0},
        {"next",NEXT,6592,3,1,16,0},{"next4k",IDX,6144,3,1,16,4096},
        {"hist2",HLOG,5120,3,2,16,4096},{"hist4",HLOG,5120,3,4,16,4096},
        {"hist4ideal",PHANTOM,5120,3,4,16,4096},
        {"rot8free",ROT,8192,3,8,16,0},{"fifo8free",FIFO,8192,3,8,16,0}
    };
    vector<Trial> trials;trials.reserve(configs.size());
    for(auto s:configs)trials.emplace_back(s);
    int acc=0;u64 runs=0,blocks=0;
    for(auto& e:a)if(e.taken){
        int df=e.broken||e.pc<e.start||e.pc-e.start>4096?1:1+(e.pc-e.start)/32;
        bool roi=e.id>=u32(warm);
        runs+=roi;blocks+=df*roi;acc+=df;
        bool hit;l1.lookup(e.pc,hit);if(hit)continue;
        for(auto& t:trials)t.demand(e.pc,acc,roi,e.pc>>63);
        acc=0;
    }
    for(auto& t:trials)cout<<argv[2]<<","<<n-warm<<","<<c1<<","<<t.p.label<<","<<t.p.n<<","<<t.p.lat<<","<<runs<<","<<blocks<<","<<t.count<<","<<t.kmiss<<","<<t.miss<<","<<t.pbh<<","<<t.late<<","<<t.extra<<","<<t.read<<","<<t.words<<","<<t.issued<<","<<t.writes<<","<<t.links<<","<<t.stale<<"\n";
}
