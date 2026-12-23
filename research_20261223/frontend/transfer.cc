// Optimistic screen, NOT measured speedup. Train on all prior taken edges immediately.
// Ignores boundaries of non-taken branches unless a discontinuity invalidates history.
// Oracle classes include repeat of the joint K-edge suffix AND outcome at another PC.
#include "edges.h"
using namespace std;
struct BTB{
    using Set=array<u64,8>; vector<Set> sets;
    explicit BTB(size_t n):sets(n/8){for(auto& s:sets)s.fill(~0ull);}
    bool probe(u64 pc){auto& s=sets[mix(pc)&(sets.size()-1)];int j=0;
        for(;j<8&&s[j]!=pc;++j){}
        const bool hit=j!=8;
        if(!hit)j=7;
        for(;j>0;--j)s[j]=s[j-1];
        s[0]=pc;return hit;}
};
struct Pattern{u64 pc=0,start=0,delta=0;u8 type=0;};
struct Prior{
    u64 origin=0; bool multiple=false;
    void add(u64 pc){if(!origin)origin=pc;else if(origin!=pc)multiple=true;}
    bool has(u64 pc)const{return multiple||(origin&&origin!=pc);}
};
constexpr int L=5;
struct Outcomes{
    uint64_t any=0,direct=0,cold=0,ret=0,ind=0;
    uint64_t exist[L]{},remote[L]{},issued[L]{},exact[L]{},unique[L]{},raw[L]{},samepage[L]{},cold_exact[L]{},same_target[L]{};
};
struct Table{
    unordered_map<u64,Pattern> last;
    unordered_map<u64,Prior> distinct;
    unordered_map<u64,Prior> pages;
};
u64 tok(u64 len,u64 delta,u8 kind){return mix(mix(len)^rotl(mix(delta),21)^mix(kind+753));}
bool dir(u8 k){return k==COND||k==JMP||k==CALL;}
int main(int argc,char**argv){
    if(argc!=5)return 1;
    auto a=read_edges(argv[1]);u64 n=stoull(argv[3]),warm=stoull(argv[4]);
    if(n<=warm||a.back().id>=n)return 1;
    array<u64,4> cap={128,4096,8192,16384};
    vector<BTB> btb;for(auto c:cap)btb.emplace_back(c);
    array<Outcomes,4> o{};
    array<Table,L> table{};
    array<u64,L> hist{};int valid=0;
    unordered_set<u64> seen;
    for(const Edge&e:a){
        if(e.broken)valid=0;
        if(!e.taken)continue;
        bool hit[4];for(int b=0;b<4;b++)hit[b]=btb[b].probe(e.pc);
        bool cold=seen.insert(e.pc).second;
        bool eval=e.id>=warm;
        if(eval)for(int b=0;b<4;b++)if(!hit[b]){
            auto& m=o[b];m.any++;m.ind+=(e.kind==IJMP||e.kind==ICALL);m.ret+=e.kind==RET;
            m.direct+=dir(e.kind);m.cold+=dir(e.kind)&&cold;
        }
        if(e.broken||e.pc<e.start||e.pc-e.start>4096){valid=0;continue;}
        const u64 span=e.pc-e.start,delta=e.next-e.pc;
        const u64 shape=tok(span,delta,e.kind);
        const u64 symbol=dir(e.kind)?shape:tok(span,0,e.kind);
        u64 context=0;
        for(int l=0;l<=min(L-1,valid);++l){
            if(l>0)context=mix(context^rotl(hist[l-1],l*7));
            auto& t=table[l];
            Pattern& p=t.last[context];
            if(dir(e.kind)){
                const u64 full=mix(context+0x517cc1b727220a95ULL)^shape;
                Prior& prior=t.distinct[full];Prior& pg=t.pages[full];
                const bool remote=pg.has((e.pc>>12)+1);
                const bool exist=prior.has(e.pc+1);
                bool pred=p.pc!=0&&p.pc!=e.pc&&dir(p.type);
                bool eq=pred&&(p.pc-p.start)==span&&p.type==e.kind&&p.delta==delta;
                bool remote_pred=eq&&(p.pc>>12)!=(e.pc>>12);
                bool same_abs=pred&&p.pc-p.start==span&&p.type==e.kind&&p.pc+p.delta==e.next;
                if(eval)for(int b=0;b<4;b++)if(!hit[b]){
                    auto& m=o[b];m.exist[l]+=exist;m.remote[l]+=remote;m.issued[l]+=pred;
                    m.exact[l]+=eq;m.unique[l]+=remote_pred;m.samepage[l]+=eq&&!remote_pred;
                    m.cold_exact[l]+=remote_pred&&cold;m.same_target[l]+=same_abs;
                    m.raw[l]+=p.pc!=0&&p.pc==e.pc&&p.delta==delta&&p.type==e.kind&&p.start==e.start;
                }
                prior.add(e.pc+1);pg.add((e.pc>>12)+1);
            }
            p={e.pc,e.start,delta,e.kind};
        }
        for(int l=L-1;l>0;--l)hist[l]=hist[l-1];
        hist[0]=symbol;valid=min(valid+1,L-1);
    }
    for(int b=0;b<4;++b)for(int l=0;l<L;++l){
        auto& m=o[b];
        cout<<argv[2]<<","<<n-warm<<","<<cap[b]<<","<<l<<","<<m.any<<","<<m.ind<<","<<m.ret<<","<<m.direct<<","<<m.cold<<","<<m.exist[l]<<","<<m.remote[l]<<","<<m.issued[l]<<","<<m.exact[l]<<","<<m.unique[l]<<","<<m.cold_exact[l]<<","<<m.same_target[l]<<","<<m.raw[l]<<"\n";
    }
}
