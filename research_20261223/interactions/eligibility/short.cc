// Reconstructing the shortest-bank context from taken controls only.
// The short-arm implementation under test and its suffix code are NOT included.
#define LEARNER_ONLY
#include "tage.cc"
struct Token{W lo,width;};
struct Context{W direction,path;};
struct Recent {
    deque<Token> history;
    void push(U ip,Type k){
        if(history.size()==3)history.pop_front();
        history.push_back({W(ip&1023),W(k==IND||k==ICALL||k==RET?3:2)});
    }
    Context rebuild()const{
        W d=0,p=0;
        for(auto [ip,w]:history){
            W dpart=(ip<<2)^ip^1u;
            W ppart=(ip<<2)^ip^(ip>>2);
            for(W r=0;r<w;++r){
                d=(d<<1)|((dpart>>r)&1u);
                p=(p<<1)^(ppart>>r);
            }
        }
        return {d&63,p&63};
    }
};
struct Location {unsigned cell,tag;};
Location encode(U ip,Context h){
    auto [d,p]=h;
    // Simplified odd/even-pair hash, PC in 4x byte-address units.
    W high=(ip>>9)&2047;
    W idx=high^((ip&256)<<2)^((p^d)<<1);
    W tag=((ip&255)<<2)^d^(d<<1);
    // Preserve PC bits above bit 31 when choosing among the ten banks.
    W bank=((((ip<<2)&~63ULL)%10)+(((ip&15)<<2)^p))%10;
    return {idx+(bank<<11),tag};
}
struct Request{Pending update;Context suffix;};
struct Record{W id,start,release,service,cell;bool warm;};
map<string,U> c;
void commit(const Request&r){
    auto [z,h]=r;
    if(z.action!=4)return service(z);
    bool count=z.id>=beginROI&&z.id<endROI;
    auto [idx,tag]=encode(z.pc,h);
    auto&v=gtable[2][idx];assert(z.y);
    if(v.tag==tag){
        c["match"]+=count;
        if(v.ctr<3)++v.ctr;
    }else if(v.u)c["busy"]+=count;
    else {
        c["write"]+=count;
        v.ctr=0;v.tag=tag;v.u=0;
    }
}
int main(int argc,char**argv){
    assert(argc==2);
    int mode=stoi(argv[1]);assert(mode==9||mode==10);
    random_mode=4;seed_key=0;choices.setup();model.setup();Seed=0;
    auto rows=readbinary<Trace>("gtrace_v2_tango_1508192.trace");
    auto path="short/tango_"+to_string(mode);
    auto e=readbinary<Event>(path+".bp");
    auto d=readbinary<Stop>(path+".hit");
    vector<W> readbanks(2400000);
    vector<Record> records;
    deque<Request> pending;
    Target btb;
    Recent tape;
    W j=0,h=0,svc=0,earliest=0;
    for(W id=0;id<=e.back().id;id++){
        auto&r=rows[id];
        auto pc=r.pc;
        auto k=r.type();
        bool y=k==CND||k==OTHER?r.taken:k!=NONE;
        U addr=y?rows[id+1].pc:0;
        auto a=btb.access(id,pc,k,addr,y);
        if(k==NONE)continue;
        if(k!=CND){
            if(y){
                vis::advance_global=true;vis::advance_local=false;
                model.TrackOtherInst(pc<<2,k==IND||k==ICALL||k==RET?2:0,true,true,addr<<2);
                tape.push(pc,k);
            }
            continue;
        }
        const auto&q=e.at(j++);
        assert(q.id==id&&q.pc==pc&&q.y==y&&q.guess==a.guess&&q.fetch>=earliest);
        while(!pending.empty()&&pending.front().update.ready&&pending.front().update.ready<=q.fetch){
            commit(pending.front());pending.pop_front();
        }
        bool issue=a.forced();
        if(a.live()){
            bool guess=model.predict(id,0,pc<<2);
            issue|=guess;
            assert(q.pre==guess&&q.raw==model.tage_pred&&q.bank==model.HitBank);
            for(int b=2;b<13;b++)if(NOSKIP[b])readbanks.at(q.fetch)|=1u<<(model.GI[b]>>11);
        }else assert(!q.pre&&!q.raw&&!q.bank);
        assert(issue==q.issued);
        bool observed=a.live();W recovered=0;
        if(!q.warm){
            while(h<d.size()&&d[h].id<id)++h;
            if(h<d.size()&&d[h].id==id){
                recovered=d[h].done+241513;
                earliest=recovered+1;
                assert(!!(d[h].flags&2)==y&&recovered>=q.fetch);
                observed|=bool(d[h].flags&2);
            }else if(q.done)assert(y==issue&&(!y||a.guess==addr));
            else { assert(id>=endROI);observed|=y; }
        }else observed|=y;
        int action=a.live()?1:observed?4:mode==10?3:0;
        assert(action==q.action);
        Context ctx=tape.rebuild();
        assert(ctx.path==(model.active_hist.phist&63)&&ctx.direction==model.active_hist.ch_i[1].comp);
        if(!a.live())model.Tagepred(pc<<2,model.active_hist); // verification only
        auto [idx,tag]=encode(pc,ctx);
        assert(idx==unsigned(model.GI[2])&&tag==unsigned(model.GTAG[2]));
        ++c["checks"];
        if(action==4&&id>=beginROI&&id<endROI){
            assert(q.service&&q.done&&q.service>=q.done+2&&q.done>=recovered);
            assert(recovered||q.warm);
            c["recovery_warm"]+=q.warm;
            c["early_release"]+=recovered&&recovered<q.done;
            records.push_back({id,q.fetch,recovered,q.service,idx,bool(q.warm)});
        }
        if(id>=beginROI&&id<endROI)c["hit_errors"]+=a.live()&&issue!=y;
        if(observed){
            vis::advance_local=true;vis::advance_global=y;
            U next=y?addr<<2:(pc<<2)+(a.guess<pc?-1ULL:1ULL);
            model.history_update(id,0,pc<<2,1,issue,y,next);
        }
        if(y)tape.push(pc,k);
        if(action){
            Request req{{0,id,pc,addr,y,action},ctx};
            if(id<beginROI)commit(req);
            else{
                req.update.ready=q.done?max(svc+1,q.done+2):0;
                if(q.service)assert(req.update.ready==q.service);
                svc=req.update.ready;
                pending.push_back(req);
            }
        }else assert(!q.service);
    }
    assert(j==e.size());
    deque<W> at_fetch,at_redirect;
    vector<W> waits;
    array<deque<W>,5> cap;
    for(auto&r:records){
        c["total"]++;
        while(!at_fetch.empty()&&at_fetch.front()<=r.start)at_fetch.pop_front();
        at_fetch.push_back(r.service);
        c["peak_fetch"]=max(c["peak_fetch"],U(at_fetch.size()));
        if(r.warm)continue;
        ++c["nonwarm"];
        W lag=r.service-r.release;waits.push_back(lag);
        while(!at_redirect.empty()&&at_redirect.front()>0&&at_redirect.front()<r.release)at_redirect.pop_front();
        c["peak_release_inclusive"]=max(c["peak_release_inclusive"],U(at_redirect.size()+1));
        while(!at_redirect.empty()&&at_redirect.front()<=r.release)at_redirect.pop_front();
        at_redirect.push_back(r.service);
        c["peak_release"]=max(c["peak_release"],U(at_redirect.size()));
        for(unsigned i=0;i<5;i++){
            auto&q=cap[i];
            while(!q.empty()&&q.front()<=r.release)q.pop_front();
            c["overflow_"+to_string(i+1)]+=q.size()==i+1;
            if(q.size()<i+1)q.push_back(r.service);
        }
        W mask=1u<<(r.cell>>11);
        auto cell=[&](int age){return readbanks.at(r.service-age);};
        c["visible_fetch_at_read"]+=!!cell(1);
        c["samebank_at_read"]+=!!(cell(1)&mask);
        c["samebank_at_both"]+=!!(cell(1)&cell(2)&mask);
        c["samebank_at_service"]+=!!(cell(0)&mask);
        c["lag_eq2"]+=lag==2;
        c["lag_gt8"]+=lag>8;
        c["lag_gt32"]+=lag>32;
    }
    sort(waits.begin(),waits.end());
    c["lag_median"]=waits[waits.size()/2];
    c["lag_p95"]=waits[waits.size()*95/100];c["lag_max"]=waits.back();
    ifstream detail(dir+path+".detail");
    int peak,end,total,match,write,busy,avoid;char delim;
    detail>>peak>>delim>>end>>delim>>total>>delim>>match>>delim>>write>>delim>>busy>>delim>>avoid;
    assert(detail&&!end&&!avoid);
    assert(c["total"]==U(total)&&c["peak_fetch"]==U(peak)&&c["match"]==U(match)&&c["write"]==U(write)&&c["busy"]==U(busy));
    line(to_string(mode),c);
    model.terminate();
}
