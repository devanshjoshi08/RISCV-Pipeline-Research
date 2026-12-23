#include "champ.hh"
#include "cbp2016_tage_sc_l.h"
// Discovery probe only. Architectural trace order with instant allocation on miss and no wrong path.
// Causal relative candidates are frozen at branch time and train only after 64 post-branch instructions.
constexpr int W=64;
constexpr int MISS_CAP=4;
struct Demand {
    int n; U pc,line;
    int depth;
    bool stride,adjacent;
};
struct Anchor {
    int n=-100000; U pc=0,line=0;
    int depth=0;
};
struct Foot {
    I delta[MISS_CAP]{};
    int count=0;
    bool has(I d) const {return std::find(delta,delta+count,d)!=delta+count;}
    void add(I d) {if(count<MISS_CAP && !has(d)) delta[count++]=d;}
};
struct Branch {
    int n; U pc;
    bool dir,wrong;
    Anchor load;
    Foot same,opposite,generic,future;
};
struct Stat {
    U total=0, n16=0,n32=0,n64=0, load=0, cold=0, near=0, same=0, opposite=0,both=0,generic=0, stride=0,adjacent=0,distinct=0, novel=0, late=0;
    void update(const Demand& d, const Branch* b) {
        total++;
        if(!b || d.n-b->n>W) return;
        n16+=d.n-b->n<=16;
        n32+=d.n-b->n<=32; n64++;
        stride+=d.stride; adjacent+=d.adjacent;
        if(b->n-b->load.n>32) return;
        load++; cold+=b->load.depth>1;
        I offset=I(d.line)-I(b->load.line);
        near+=std::abs(offset)<=63;
        bool s=b->same.has(offset), o=b->opposite.has(offset), g=b->generic.has(offset);
        same+=s; opposite+=o; both+=s&&o; generic+=g;
        distinct+=s&&!g; novel+=s&&!g&&!d.stride&&!d.adjacent;
        late+=s&&b->load.depth>1;
    }
    void print() const {
        for(auto v:{total,n16,n32,n64,load,cold,near,same,opposite,both,generic,stride,adjacent,distinct,novel,late}) std::cout<<","<<v;
    }
};
struct Stride {
    U addr=0; I delta=0; int n=0;
    bool match(U a) {
        I d=I(a)-I(addr); bool same=n>=2 && (I(addr)+delta)>>6==I(a>>6);
        addr=a; delta=d; n++;
        return same;
    }
};
struct Updates {
    int n; U pc,next; bool taken,pred;
    void train(){cbp2016_tage_sc_l.update(n,0,pc,taken,pred,next);}
};
int main(int argc,char** argv){
    if(argc<3){std::cerr<<"usage: census file label [n=3000000] [warmup=500000] [delay=0]\n";return 1;}
    int total=argc>3?atoi(argv[3]):3000000, warm=argc>4?atoi(argv[4]):500000, delay=argc>5?atoi(argv[5]):0;
    auto trace=read_records(argv[1],total); assert(warm>=W && warm<total);
    std::deque<Branch> recent;
    std::deque<Updates> updates;
    std::map<std::pair<U,U>,std::array<Foot,2>> train;
    std::unordered_map<U,Foot> generic;
    std::unordered_map<U,Stride> strides;
    std::array<Anchor,256> regs{};
    Cache<64,8> l1; Cache<1024,8> l2; Cache<4096,16> last;
    auto &bp=cbp2016_tage_sc_l;bp.setup();
    Stat stats[2][3]{};
    U cond=0,err=0,loads=0,linked=0,chain_miss=0,chain_l2=0,chain_l3=0,multiple=0;
    for(int n=0;n<total;n++){
        const auto &r=trace[n]; bool roi=n>=warm;
        while(!updates.empty() && updates.front().n+delay<n){updates.front().train(); updates.pop_front();}
        while(!recent.empty() && n-recent.front().n>W){
            const auto &b=recent.front();
            if(b.n-b.load.n<=32) {
                train[{b.pc,b.load.pc}][int(b.dir)]=b.future;
                generic[b.load.pc]=b.future;
            }
            recent.pop_front();
        }
        Anchor dep;
        for(auto s:r.src) if(s && s!=26 && regs[s].n>dep.n) dep=regs[s];
        if(r.rd[1] && roi) multiple++;
        for(auto addr:r.rd) if(addr){
            U line=addr>>6; int depth=0;
            bool adj=(line && l1.hit(line-1))||l1.hit(line+1);
            if(!l1.access(line)){depth=1; if(!l2.access(line)){depth=2; if(!last.access(line)) depth=3;}}
            if(roi) loads++;
            bool stride=strides[r.ip].match(addr);
            Demand d{n,r.ip,line,depth,stride,adj};
            if(depth){
                Branch *wrong=nullptr,*any=nullptr;
                for(auto &b:recent){
                    any=&b;
                    if(b.wrong) wrong=&b;
                    if(b.n-b.load.n<=32) b.future.add(I(line)-I(b.load.line));
                }
                if(roi) for(int j=0;j<depth;j++){
                    stats[0][j].update(d,wrong);stats[1][j].update(d,any);
                }
            }
            dep={n,r.ip,line,depth};
        }
        for(auto addr:r.wr) if(addr) {
            U line=addr>>6; if(!l1.access(line) && !l2.access(line)) last.access(line);
        }
        for(auto s:r.dst) if(s && s!=26) regs[s]=dep;
        if(!r.br) continue;
        int type=r.brtype();
        U pc=r.ip,next=n+1<total?trace[n+1].ip:r.ip+1;
        if(type!=1){bp.TrackOtherInst(pc,type,r.tk,r.tk,next); continue;}
        bool pred=bp.predict(n,0,pc);
        bp.history_update(n,0,pc,1,pred,r.tk,next);
        updates.push_back({n,pc,next,bool(r.tk),pred});
        bool wrong=pred!=bool(r.tk);
        if(roi){
            cond++; err+=wrong;
            if(wrong && n-dep.n<=32){
                linked++; chain_miss+=dep.depth>0; chain_l2+=dep.depth>1; chain_l3+=dep.depth>2;
            }
        }
        Branch b{n,pc,bool(r.tk),wrong,dep,{},{},{},{}};
        if(n-dep.n<=32){
            auto &history=train[{pc,dep.pc}];
            b.same=history[r.tk]; b.opposite=history[1-r.tk]; b.generic=generic[dep.pc];
        }
        recent.push_back(b);
    }
    bp.terminate();
    std::cout<<"program,delay,instructions,conditional,errors,linked_errors,feed_l1miss,feed_l2miss,feed_lastmiss,loads,multi,window,level,demand_misses,within16,within32,within64,has_feed,feed_missed_l2,within_63_lines,prev_direction,prev_other_direction,agreement,generic,correct_stride,resident_neighbor,unique_direction,unique_irregular,matched_after_l2miss\n";
    for(int t=0;t<2;t++) for(int j=0;j<3;j++){
        std::cout<<argv[2]<<","<<delay<<","<<(total-warm)<<","<<cond<<","<<err<<","<<linked<<","<<chain_miss<<","<<chain_l2<<","<<chain_l3<<","<<loads<<","<<multiple<<","<<(t?"any":"error")<<","<<(j+1);
        stats[t][j].print(); std::cout<<"\n";
    }
}
