// Independent reproduction from textual protocol. No original predictor code used.
// Correct-path x86 macro records only. No current target value / address is
// used as a feature of the cross-PC or global-position candidates.
#include "common.hh"
struct Queue{
    int end=0;
    array<Event,span> data{};
    void push(Event e){data[(end++)&(span-1)]=e;}
    const Event& prior(int j)const{return data[(end-j-1)&(span-1)];}
};
struct Site{
    unordered_map<int,Run> pairs;
    array<array<Run,span>,2> global{};
};
struct Deferred{
    struct Change{Run* state; Word source;};
    vector<Change> change;
    array<Local*,4> locals{};
    array<Event,6> accesses{};
    int n=0;
    bool target=false;
    Word truth=0,ea=0;
    void reveal(Queue& mem,Queue& loads){
        if(target){
            for(auto*l:locals)l->observe(truth,ea);
            for(auto&x:change)x.state->update(truth-x.source);
        }
        for(int i=0;i<n;i++){
            auto&e=accesses[i];mem.push(e);
            if(!(e.key&1))loads.push(e);
        }
        n=0;target=false;change.clear();
    }
};
#define COUNTS(X) X(base) X(last) X(stride) X(avd) X(cross) X(extra) X(fresh) X(gmem) X(gload) X(extra_gmem) X(extra_gload) X(over_global) X(fresh_global) X(oracle_remain) X(samepc) X(source_store) X(same_ea) X(zero_offset) X(nonzero_offset) X(src_branch) X(src_stack) X(tgt_stack) X(either_stack) X(narrow) X(impossible) X(recent64) X(recent96) X(recent160) X(rare) X(raw_global_match) X(src_wide) X(strict_context) X(no_stack_fresh) X(fresh_store) X(only_store) X(same_ea_zero) X(truly_cross) X(only_load) X(diffwidth) X(exact_prior) X(truly_affine) X(visible_recent)
struct Report{
#define DECL(k) Count k;
    COUNTS(DECL)
#undef DECL
    long long eligible=0,loose=0,train=0;
    int earliest=numeric_limits<int>::max();
    void emit(const string&name,int n,int delay,int cut,size_t pairs,size_t sites){
        cout<<name<<','<<n<<','<<delay<<','<<cut<<','<<eligible<<','<<pairs<<','<<sites<<','<<loose<<','<<train<<','<<earliest;
#define FIELD(k) cout<<','<<k.hit<<','<<k.bad;
        COUNTS(FIELD)
#undef FIELD
        cout<<'\n';
    }
    static void header(){
        cout<<"program,n,delay,cutoff,eligible,pairs,sites,accesses,training,min_age";
#define LABEL(k) cout<<"," #k "," #k "_bad";
        COUNTS(LABEL)
#undef LABEL
        cout<<'\n';
    }
};
int main(int argc,char**argv){
    if(argc==1){Report::header();return 0;}
    assert(argc==7);
    Stream stream(argv[1]);
    int total=stoi(argv[3]),warm=stoi(argv[4]),delay=stoi(argv[5]),cut=stoi(argv[6]);
    vector<Deferred> pipeline(delay+1);
    unordered_map<Word,Site> table;
    array<unordered_map<Word,Local>,4> locals;
    unordered_map<Word,int> source_id;
    vector<int> visited(1,-1);
    Queue mem,loads;
    Report report;
    Word history=0;
    constexpr int bits[4]={0,4,12,24};
    for(int t=0;t<total;t++){
        auto&pending=pipeline[t%(delay+1)];
        pending.reveal(mem,loads); // feedback n available immediately before n+delay+1
        const Raw&r=stream.next();
        Word pc=r.pc();assert(!(pc>>63));
        if(eligible(r)){
            pending.target=true;
            auto&s=table[pc];
            Run base,lv,stride,avd;
            array<Word,12> raw{};int raw_n=0;
            for(int k=0;k<4;k++){
                auto&slot=locals[k][mix(pc)^(history&((1ULL<<bits[k])-1))];
                pending.locals[k]=&slot;
                Word pred=slot.last.val+slot.step.val*Word(1+slot.inflight);
                choose(lv,slot.last.val,slot.last.count);
                choose(stride,pred,slot.step.count);
                choose(base,slot.last.val,slot.last.count);
                choose(base,pred,slot.step.count);
                // Only the AVD diagnostic uses current EA; base does not.
                choose(avd,r.address(0)+slot.avd.val,slot.avd.count);
                if(slot.last.count)raw[raw_n++]=slot.last.val;
                if(slot.step.count)raw[raw_n++]=pred;
                if(slot.avd.count)raw[raw_n++]=r.address(0)+slot.avd.val;
                ++slot.inflight;
            }
            Choice cross,global[2];
            Word global_raw[2*span];int nraw=0;
            bool exactprior=false;
            for(int k=0;k<2;k++){
                auto&streamq=k?loads:mem;
                for(int j=0;j<min(span,streamq.end);j++){
                    auto&e=streamq.prior(j);
                    assert(t>e.when+delay);
                    bool first=!k&&visited[e.id]!=t;
                    if(!k)visited[e.id]=t;
                    if(e.size<1||e.size>8)continue;
                    auto&g=s.global[k][j];
                    global[k].offer(e,g,j); // target PC x distance; same ±4096 gate
                    if(g.count)global_raw[nraw++]=e.val+g.val;
                    pending.change.push_back({&g,e.val});
                    if(first){
                        Run&u=s.pairs[e.id];
                        cross.offer(e,u,j);
                        pending.change.push_back({&u,e.val});
                        if(t>=warm)report.train++;
                    }
                }
            }
            // Truth is only exposed to scoring here; training takes place in reveal().
            Word truth=r.data(0),address=r.address(0);
            pending.truth=truth;pending.ea=address;
            if(t>=warm){
                report.eligible++;
                if(base.count>=cut)report.base.add(base.val==truth);
                if(lv.count>=cut)report.last.add(lv.val==truth);
                if(stride.count>=cut)report.stride.add(stride.val==truth);
                if(avd.count>=cut)report.avd.add(avd.val==truth);
                for(int k=0;k<2;k++)if(global[k].conf>=cut){
                    bool correct=global[k].prediction==truth;
                    (k?report.gload:report.gmem).add(correct);
                    if(base.count<cut)(k?report.extra_gload:report.extra_gmem).add(correct);
                }
                if(cross.conf>=cut){
                    bool good=cross.prediction==truth;
                    report.cross.add(good);
                    if(base.count<cut){
                        auto&e=*cross.from;
                        int age=t-e.when;report.earliest=min(report.earliest,age);
                        report.extra.add(good);
                        bool residual=find(raw.begin(),raw.begin()+raw_n,truth)==raw.begin()+raw_n;
                        bool global_absent=max(global[0].conf,global[1].conf)<cut;
                        bool orphan=find(global_raw,global_raw+nraw,truth)==global_raw+nraw;
                        bool target_stack=is_stack(r);
                        for(int j=0;j<min(mem.end,span);j++){
                            auto&z=mem.prior(j);
                            if(z.size<=8&&z.val==truth)exactprior=true;
                        }
#define ADD(k,c) if(c)report.k.add(good)
                        ADD(fresh,residual);
                        ADD(over_global,global_absent);
                        ADD(fresh_global,residual&&global_absent);
                        ADD(oracle_remain,residual&&orphan);
                        ADD(samepc,(e.key>>1)==pc);
                        ADD(source_store,(e.key&1));
                        ADD(same_ea,e.ea==address);
                        ADD(zero_offset,cross.delta==0);
                        ADD(nonzero_offset,cross.delta!=0);
                        ADD(src_branch,e.branch);
                        ADD(src_stack,e.stack);
                        ADD(tgt_stack,target_stack);
                        ADD(either_stack,e.stack||target_stack);
                        ADD(narrow,r.size(0)<8);
                        ADD(impossible,!fits(r.size(0),cross.prediction));
                        ADD(recent64,age<=64);
                        ADD(recent96,age<=96);
                        ADD(recent160,age<=160);
                        ADD(rare,residual&&(e.key>>1)!=pc&&e.ea!=address&&cross.delta);
                        ADD(raw_global_match,!orphan);
                        ADD(src_wide,e.size==8);
                        ADD(strict_context,residual&&global_absent&&(e.key>>1)!=pc&&!e.stack&&!target_stack);
                        ADD(no_stack_fresh,residual&&!e.stack&&!target_stack);
                        ADD(fresh_store,residual&&(e.key&1));
                        ADD(only_store,residual&&global_absent&&(e.key&1));
                        ADD(only_load,residual&&global_absent&&!(e.key&1));
                        ADD(same_ea_zero,e.ea==address&&!cross.delta);
                        ADD(truly_cross,(e.key>>1)!=pc);
                        ADD(diffwidth,e.size!=r.size(0));
                        ADD(exact_prior,exactprior);
                        ADD(truly_affine,residual&&global_absent&&cross.delta!=0&&(e.key>>1)!=pc);
                        ADD(visible_recent,residual&&global_absent&&!exactprior);
#undef ADD
                    }
                }
            }
        }
        if(r.bytes[8])history=(history<<4)^(mix(pc)&14)^r.bytes[9];
        for(int j=0;j<6;j++){
            if(!r.address(j))continue;
            Word key=(pc<<1)|(j>=4);
            auto[it,inserted]=source_id.try_emplace(key,int(source_id.size())+1);
            if(inserted)visited.push_back(-1);
            auto&e=pending.accesses[pending.n++];
            e={key,r.address(j),r.size(j)<=8?r.data(j):0,t,it->second,r.size(j),is_stack(r),bool(r.bytes[8])};
            if(t>=warm)report.loose++;
        }
    }
    size_t pairs=0;for(auto&kv:table)pairs+=kv.second.pairs.size();
    report.emit(argv[2],total-warm,delay,cut,pairs,table.size());
}
