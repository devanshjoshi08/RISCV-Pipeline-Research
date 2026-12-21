// Chronological offline replay of the bimodal bank only. No change to the RTL.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <vector>

using U = unsigned;
enum Rule {All,Provider,Hysteresis,Errors,N};
struct Request {
    U train, read, pc, provider, flags;
    bool regular() const {return flags & 16;}
    bool original() const {return flags & 8;}
    bool delivered() const {return flags & 2;}
    bool truth() const {return flags & 1;}
    U row() const {return pc & 2047;}
};
struct Counts {
    U baseErrors=0, correct=0, spoil=0, full=0, low=0;
};
struct Pending {
    U visible=0, row=0;
    int value=-1;
    bool low=false;
};
struct Predictor {
    std::array<U,2048> state{};
    // One update may launch per cycle. Each is first visible two ticks later.
    Pending pipeline[2]{};
    Counts sum{};
    void advance(U t) {
        if (pipeline[0].visible>pipeline[1].visible) std::swap(pipeline[0],pipeline[1]);
        for(auto& p : pipeline) if(p.visible && p.visible<=t) {
            U& x=state[p.row];
            if(p.low) x=(x&2u)|p.value;  // sign at physical write time
            else if(p.value>=0) x=p.value;
            p={};
        }
    }
    void launch(const Request& r, Rule mode) {
        bool covered=r.provider!=0;
        if(covered && (mode==Provider || (mode==Errors && r.original()==r.truth()))) return;
        Pending& p=pipeline[pipeline[0].visible?1:0];
        assert(!p.visible);
        p.visible=r.train+2;
        p.row=r.row();
        p.low=covered && mode==Hysteresis;
        if(p.low) {
            ++sum.low;
            p.value=r.truth();
        } else {
            ++sum.full;
            int x=state[p.row];
            int next=x+(r.truth()?1:-1);
            // Saturated updates issue no physical assignment, even if another write intervenes.
            p.value=next>=0 && next<=3 ? next : -1;
        }
    }
    bool vote(U row) const {return state[row]>=2;}
};
// Noncausal bound after the screen. Cost by counter one and two ticks after
// the most recently launched training request on this row.
struct Ceiling {
    static constexpr int inf=100000000;
    U last=0;
    std::array<int,16> cost{};
    Ceiling() {cost.fill(inf); cost[0]=0;}
    void charge(const Request& q) {
        assert(last<q.read);
        for(int i=0;i<16;++i) {
            int x=q.read==last+1 ? i/4 : i%4;
            cost[i]+=((x>=2)!=q.truth());
        }
    }
    void transition(const Request& r) {
        assert(last<r.train);
        std::array<int,16> next;
        next.fill(inf);
        for(int i=0;i<16;++i) if(cost[i]<inf) {
            int z=i%4;
            int x=r.train==last+1 ? i/4 : z;
            auto relax=[&](int after){
                int j=4*z+after;
                next[j]=std::min(next[j],cost[i]);
            };
            if(r.provider) {
                relax(z&2);
                relax((z&2)|1);
            } else {
                int update=x+(r.truth()?1:-1);
                relax(0<=update && update<=3 ? update : z);
            }
        }
        last=r.train;
        cost=next;
    }
    int best() const {return *std::min_element(cost.begin(),cost.end());}
};
static U field(const char*& p) {
    assert(*p==' ');
    const char* start=++p;
    U n=0;
    while(*p!=' ' && *p!='\n') {
        int d=*p>='a'?*p-'a'+10:*p-'0';
        assert(d>=0 && d<16 && (d<10 || *p>='a'));
        n=(n<<4)|d;
        ++p;
    }
    assert(p>start && p-start<=8);
    return n;
}
static void selftest() {
    for(U sign=0;sign<4;++sign) for(U y=0;y<=1;++y)
        for(U tagged=0;tagged<=1;++tagged) for(U old=0;old<=1;++old)
            for(U rule=0;rule<N;++rule) {
                Request r{10,1,0,tagged,(old<<3)|y};
                Predictor b;
                b.state[0]=sign;
                b.launch(r,Rule(rule));
                b.advance(11);
                assert(b.state[0]==sign);
                b.advance(12);
                int expected=std::clamp(int(sign)+(y?1:-1),0,3);
                if(tagged && rule==Hysteresis) expected=sign<2?int(y):int(2+y);
                if(tagged && (rule==Provider || (rule==Errors && y==old))) expected=sign;
                assert(b.state[0]==U(expected));
            }
    Predictor b;
    b.state[0]=1;
    b.launch({10,1,0,0,1},Hysteresis);
    b.advance(11);
    b.launch({11,3,0,2,1},Hysteresis);
    b.advance(12);
    assert(b.state[0]==2);
    b.advance(13);
    assert(b.state[0]==3);  // newer low bit preserved the newly written sign
}
// Compare min-plus recurrence against explicit policy enumeration with
// the chronological counter model. Synthetic read costs exercise both
// one-cycle hazards and fully settled states.
static void testBound() {
    U paths=0, cases=0;
    for(U gaps : {0u,63u,21u,42u})
    for(U covered=0;covered<64;++covered) for(U outcomes=0;outcomes<64;++outcomes) {
        std::array<Request,6> req{};
        Ceiling oracle;
        U t=8;
        for(U i=0;i<6;++i) {
            t+=1+((gaps>>i)&1);
            req[i]={t,t,0,(covered>>i)&1,(outcomes>>i)&1};
            oracle.charge(req[i]);
            oracle.transition(req[i]);
        }
        oracle.charge({0,t+1,0,0,0});
        oracle.charge({0,t+2,0,0,1});
        int best=100;
        for(U choice=0;choice<64;++choice) if(!(choice&~covered)) {
            Predictor b;
            int cost=0;
            for(U i=0;i<6;++i) {
                auto q=req[i];
                b.advance(q.read);
                cost+=b.vote(0)!=q.truth();
                if(q.provider) q.flags=(choice>>i)&1;
                b.launch(q,Hysteresis);
            }
            b.advance(t+1);
            cost+=b.vote(0);
            b.advance(t+2);
            cost+=!b.vote(0);
            best=std::min(best,cost);
            ++paths;
        }
        assert(best==oracle.best());
        ++cases;
    }
    assert(cases==16384 && paths==186624);
    printf("Verified %u min-plus cases against %u explicit paths\n",cases,paths);
}
int main(int argc,char** argv) {
    if(argc==2 && !strcmp(argv[1],"--test")) {
        selftest();
        testBound();
        return 0;
    }
    assert(argc==1);
    char line[1024];
    std::vector<Request> stream;
    std::vector<U> selected;
    bool done=false;
    while(fgets(line,sizeof(line),stdin)) {
        assert(!done && strchr(line,'\n'));
        const char* p=line+1;
        if(!strncmp(line,"Y ",2)) {
            U t=field(p);
            assert(selected.empty() || t>selected.back());
            selected.push_back(t);
        } else if(!strncmp(line,"L ",2)) {
            Request r{};
            r.train=field(p);
            r.read=field(p);
            r.pc=field(p);
            assert(*p==' ' && strlen(p)>=17);
            p+=17; // Skip 64-bit history. No history inputs to policy.
            r.provider=field(p);
            r.flags=field(p);
            assert(r.read>2048 && r.read<r.train && r.provider<6 && r.flags<256);
            assert(stream.empty() || stream.back().train<r.train);
            stream.push_back(r);
        } else if(!strncmp(line,"OBS cycles=",11)) done=true;
    }
    assert(done && !stream.empty());
    std::vector<const Request*> reads;
    for(auto& r:stream) if(r.regular()) reads.push_back(&r);
    auto earlier=[](auto a,auto b){return a->read<b->read;};
    if(!std::is_sorted(reads.begin(),reads.end(),earlier)) std::sort(reads.begin(),reads.end(),earlier);
    std::array<Predictor,N> arms;
    std::array<Ceiling,2048> bound;
    std::map<U,std::array<Counts,N>> packets;
    U n=0,loops=0,base=0,freeBase=0,wrong=0;
    for(auto& r:stream) {
        while(n<reads.size() && reads[n]->read<=r.train) {
            auto& q=*reads[n++];
            bool loop=std::binary_search(selected.begin(),selected.end(),q.train);
            loops+=loop;
            wrong+=q.delivered()!=q.truth();
            assert(loop || q.delivered()==q.original());
            if(q.provider) continue;
            ++base;
            for(auto& b:arms) b.advance(q.read);
            assert(arms[All].vote(q.row())==q.original());
            if(loop) continue;
            ++freeBase;
            bound[q.row()].charge(q);
            bool incorrect=q.original()!=q.truth();
            auto& counts=packets[q.pc];
            for(U a=0;a<N;++a) {
                bool miss=arms[a].vote(q.row())!=q.truth();
                auto& s=arms[a].sum;
                s.baseErrors+=miss;
                s.correct+=incorrect&&!miss;
                s.spoil+=!incorrect&&miss;
                counts[a].correct+=incorrect&&!miss;
                counts[a].spoil+=!incorrect&&miss;
            }
        }
        bound[r.row()].transition(r);
        for(U a=0;a<N;++a) {
            arms[a].advance(r.train);
            arms[a].launch(r,Rule(a));
        }
    }
    U optimum=0;
    for(auto& entry:bound) optimum+=entry.best();
    assert(optimum<=arms[Hysteresis].sum.baseErrors && optimum<=arms[Provider].sum.baseErrors);
    printf("bound 0 %u %u %u %d\n",arms[All].sum.baseErrors,optimum,wrong,
           int(arms[All].sum.baseErrors)-int(optimum));
    assert(n==reads.size() && loops==selected.size() && arms[All].sum.full==stream.size());
    for(U a=0;a<N;++a) {
        auto& s=arms[a].sum;
        assert(s.baseErrors+s.correct==arms[All].sum.baseErrors+s.spoil);
        printf("run %u %zu %u %u %u %u %u %u %u %u %u %u\n",a,stream.size(),n,loops,base,freeBase,
               s.full,s.low,s.baseErrors,wrong+s.spoil-s.correct,s.correct,s.spoil);
        for(auto& [pc,c]:packets) if(c[a].correct || c[a].spoil)
            printf("pc %u %u %u %u\n",a,pc,c[a].correct,c[a].spoil);
    }
}
