#include "timing.hh"
static constexpr int idxBits[4]={0,4,12,24};
struct Delta{
    int16_t delta=0;
    Byte count=0;
    void observe(Word d){
        if(!within(d)){count=0;return;}
        if(count&&Word(int64_t(delta))==d)count=min<int>(255,count+1);
        else{count=1;delta=int16_t(d);}
    }
};
struct Ranks{
    static constexpr int memory=256,instructions=512;
    array<array<Delta,memory>,2> dispatch{};
    array<Delta,instructions> macro{};
};
struct Context{
    unique_ptr<Ranks> additional;
    Local local;
    array<array<Delta,span>,2> position{};
};
struct Supp{
    array<Context*,4> ctx{};
    array<array<Word,span>,2> values{};
    array<Word,2> enabled{};
    array<Run*,span> cross{};
    array<array<uint16_t,span>,2> rank{};
    array<uint16_t,span> distance{};
    int index=0;
    void update(const Event&actual){
        for(auto*c:ctx){
            c->local.observe(actual.val,actual.ea);
            for(int k=0;k<2;k++){
                for(Word mask=enabled[k];mask;mask&=mask-1){
                    int j=__builtin_ctzll(mask);
                    Word d=actual.val-values[k][j];
                    c->position[k][j].observe(d);
                    if(c->additional){
                        auto&p=*c->additional;
                        if(rank[k][j]<Ranks::memory)p.dispatch[k][rank[k][j]].observe(d);
                        if(k==0&&distance[j]<Ranks::instructions)p.macro[distance[j]].observe(d);
                    }
                }
            }
        }
        for(Word mask=enabled[0];mask;mask&=mask-1){
            int j=__builtin_ctzll(mask);
            if(cross[j])cross[j]->update(actual.val-values[0][j]);
        }
    }
};
#define TALLY(X) X(base) X(cross) X(extra) X(fresh) X(global_plain) X(global_ctx) X(global_mem) X(global_ld) X(extra_gctx) X(over_global) X(fresh_global) X(over_plain) X(exact_source) X(affine) X(separate) X(store) X(different_ea) X(other_diff) X(out_width) X(critical) X(early2) X(early8) X(miss) X(critical_miss) X(stackless) X(fresh_critical) X(pathonly) X(lead4) X(lead16) X(gctx_critical) X(wait_zero) X(use_placeholder) X(held) X(eligible_miss) X(eligible_critical) X(early_eligible)
struct Sink{
#define D(a) Count a;
    TALLY(D)
#undef D
    long long eligible=0,delay=0,all=0,ready=0,stall=0,work=0,nomiss=0;
    static void header(){
        cout<<"program,n,mode,gshare,cut,eligible,mean_lag,all_sources,ready_sources,late_sources,updates,contexts,pairs,branch_misses";
#define L(a) cout<<"," #a "," #a "_bad";
        TALLY(L)
#undef L
        cout<<'\n';
    }
    void dump(const string&prog,int n,string mode,int gs,int cut,size_t contexts,size_t pairs,int misses){
        cout<<prog<<','<<n<<','<<mode<<','<<gs<<','<<cut<<','<<eligible<<','<<double(delay)/eligible<<','<<all<<','<<ready<<','<<stall<<','<<work<<','<<contexts<<','<<pairs<<','<<misses;
#define F(a) cout<<','<<a.hit<<','<<a.bad;
        TALLY(F)
#undef F
        cout<<'\n';
    }
};
enum ReadyMode{Fixed,Committed,Masked,Fallback,Place};
void run(const TimeLine&tline,int warm,const string&name,int cut,ReadyMode mode,int gp,int fixedDelay=32){
    const vector<TimeLine::Op>&op=tline.op;
    const auto&mem=tline.memory;
    const auto&ld=tline.loadIndex;
    const int n=op.size();
    vector<int> seen(tline.ids,-1);
    array<unordered_map<Word,Context>,4> contexts;
    unordered_map<Word,unordered_map<int,Run>> tcp;
    deque<Supp> training;
    vector<Word> placeholder(n,0);
    vector<bool> known(n,false);
    Sink s; const bool extended=getenv("EXPANDED_POSITIONS")!=nullptr;
    int committed=0;
    for(int i=0;i<n;i++){
        const auto&o=op[i];
        if(!o.target)continue;
        const int decision=o.fetch+3;
        if(mode==Fixed)committed=max(0,i-fixedDelay);
        else while(committed<i&&op[committed].ret+1<=decision)++committed;
        bool roi=i>=warm;
        if(roi){s.eligible++;s.delay+=i-committed;}
        while(!training.empty()&&training.front().index<committed){
            auto&old=training.front();
            old.update(mem[op[old.index].mem]);
            training.pop_front();
        }
        auto&change=training.emplace_back();change.index=i;
        Run base;
        const auto&target=mem[o.mem];
        Word raw[12];int used=0;
        for(int k=0;k<4;k++){
            auto&ctx=contexts[k][mix(o.pc)^(o.history&((1ULL<<idxBits[k])-1))];change.ctx[k]=&ctx;
            if(extended&&!ctx.additional)ctx.additional=make_unique<Ranks>();
            auto&entry=ctx.local;
            Word step=entry.last.val+entry.step.val*Word(1+entry.inflight);
            choose(base,entry.last.val,entry.last.count);choose(base,step,entry.step.count);
            if(entry.last.count)raw[used++]=entry.last.val;
            if(entry.step.count)raw[used++]=step;
            // Diagnostic oracle only, excluded from every causal selection.
            if(entry.avd.count)raw[used++]=entry.avd.val+target.ea;
            ++entry.inflight;
        }
        if(base.count>=cut){known[i]=true;placeholder[i]=base.val;}
        auto&pairs=tcp[o.pc];
        Run global[2],plain,combined,pair;
        const Event*source=nullptr;
        bool guessed=false;
        Word offset=0;
        for(int kind=0;kind<2;kind++){
            const auto&cursor=(mode==Fixed||mode==Committed)?op[committed]:o;
            int end=kind?cursor.loads:cursor.mem;
            int prior_macro=-1;
            for(int j=0;j<min(span,end);j++){
                const auto&e=mem[kind?ld[end-1-j]:end-1-j];
                assert(e.when<i);
                bool latest=!kind&&seen[e.id]!=i;
                if(!kind&&mode!=Fallback)seen[e.id]=i;
                if(e.size<1||e.size>8)continue;
                if(roi&&!kind)s.all++;
                const auto&produced=op[e.when];
                bool visible=mode==Fixed||mode==Committed||produced.done+1<=decision;
                const bool guess=!visible&&mode==Place&&known[e.when]&&!(e.key&1)&&produced.fetch+5<=decision;
                if(!visible&&!guess){if(roi&&!kind)s.stall++;continue;}
                if(!kind)seen[e.id]=i;
                if(roi&&!kind)s.ready++;
                Word val=guess?placeholder[e.when]:e.val;
                change.values[kind][j]=val;change.enabled[kind]|=1ULL<<j;
                int rank=(kind?o.loads:o.mem)-end+j;
                int distance=e.when==prior_macro?Ranks::instructions:i-e.when-1;
                assert(rank>=0&&distance>=0);
                prior_macro=e.when;
                change.rank[kind][j]=uint16_t(min(rank,Ranks::memory));
                if(!kind)change.distance[j]=uint16_t(min(distance,Ranks::instructions));
                for(int k=0;k<4;k++){
                    auto&g=change.ctx[k]->position[kind][j];
                    Word pred=val+Word(int64_t(g.delta));
                    if(!k)choose(plain,pred,g.count);
                    choose(combined,pred,g.count);choose(global[kind],pred,g.count);
                    if(extended){
                        auto&expanded=*change.ctx[k]->additional;
                        if(rank<Ranks::memory){
                            const auto&by_mem=expanded.dispatch[kind][rank];
                            choose(combined,val+Word(int64_t(by_mem.delta)),by_mem.count);
                        }
                        if(!kind&&distance<Ranks::instructions){
                            const auto&by_inst=expanded.macro[distance];
                            choose(combined,val+Word(int64_t(by_inst.delta)),by_inst.count);
                        }
                    }
                }
                if(latest){
                    Run&arg=pairs[e.id];
                    change.cross[j]=&arg;
                    if(roi)s.work++;
                    if(arg.count>pair.count&&within(arg.val)){
                        pair={val+arg.val,arg.count};source=&e;offset=arg.val;guessed=guess;
                    }
                }
            }
        }
        if(!roi)continue;
        Word actual=target.val;
        if(base.count>=cut)s.base.add(base.val==actual);
        if(combined.count>=cut){
            s.global_ctx.add(combined.val==actual);
            if(base.count<cut)s.extra_gctx.add(combined.val==actual);
        }
        if(plain.count>=cut)s.global_plain.add(plain.val==actual);
        if(global[0].count>=cut)s.global_mem.add(global[0].val==actual);
        if(global[1].count>=cut)s.global_ld.add(global[1].val==actual);
        if(o.miss)s.eligible_miss.add(true);
        if(o.critical)s.eligible_critical.add(true);
        if(o.best_advance>=2)s.early_eligible.add(true);
        if(pair.count<cut)continue;
        bool good=pair.val==actual;
        s.cross.add(good);
        if(base.count>=cut)continue;
        s.extra.add(good);
        bool fresh=find(raw,raw+used,actual)==raw+used;
        if(fresh)s.fresh.add(good);
        if(plain.count<cut)s.over_plain.add(good);
        if(plain.count<cut&&combined.count>=cut)s.pathonly.add(good);
        if(combined.count>=cut)continue;
        assert(source);const auto&prior=op[source->when];
        s.over_global.add(good);
#define ADD(k,p) if(p)s.k.add(good)
        ADD(fresh_global,fresh);
        ADD(exact_source,offset==0);
        ADD(affine,offset&&fresh&&(source->key>>1)!=o.pc);
        ADD(separate,(source->key>>1)!=o.pc);
        ADD(store,(source->key&1));
        ADD(different_ea,source->ea!=target.ea);
        ADD(other_diff,(source->key>>1)!=o.pc&&source->ea!=target.ea);
        ADD(out_width,!fits(target.size,pair.val));
        ADD(critical,o.critical);
        ADD(early2,o.best_advance>=2);
        ADD(early8,o.best_advance>=8);
        ADD(miss,o.miss);
        ADD(critical_miss,o.critical&&o.miss);
        ADD(stackless,!source->stack&&!target.stack);
        ADD(fresh_critical,fresh&&o.critical);
        ADD(lead4,o.done-decision-2>=4);
        ADD(lead16,o.done-decision-2>=16);
        ADD(gctx_critical,fresh&&o.best_advance>=2);
        ADD(wait_zero,prior.done+1>decision);
        ADD(use_placeholder,guessed);
        ADD(held,prior.ret+1>decision);
#undef ADD
    }
    size_t pairs=0;for(auto&m:tcp)pairs+=m.second.size();
    size_t ctx=0;for(auto&m:contexts)ctx+=m.size();
    string key=mode==Fixed?"fixed":mode==Committed?"commit":mode==Masked?"masked":mode==Fallback?"fallback":"place";
    s.dump(name,n-warm,key,gp,cut,ctx,pairs,tline.mispredict);
}
int main(int argc,char**argv){
    if(argc==1){Sink::header();return 0;}
    assert(argc==7);
    int total=stoi(argv[3]),warm=stoi(argv[4]);int gp=stoi(argv[5]);
    TimeLine times(argv[1],total,gp);
    for(char c:string(argv[6])){
        assert(c>='0'&&c<='4');
        run(times,warm,argv[2],32,ReadyMode(c-'0'),gp);
    }
}
