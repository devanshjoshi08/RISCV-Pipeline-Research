// Independent event-order replay of the instrumented reference's library calls.
// Exact reproduction shares only the learner primitive and its random function.
// Altered policies hold event times fixed, so report conditional errors only.
#define EXTERNAL_DRIVER
#include "replay.cc"
#include <climits>
namespace vis{
bool tag_only=false,advance_local=true,advance_global=true,learn_sc=true,need_provider=false;
bool alloc_tage=false,count_alloc=false;
int allocs=0;
}
static inline U scramble(U x){
    x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    x=(x^(x>>27))*0x94d049bb133111ebULL;
    return x^(x>>31);
}
#include "ref.h"
enum Scenario{ORIGINAL,NO_HIDDEN_NT,NO_SILENT_NT,FULLTAG,FULLBYTE,NO_FORCED_EMPTY,SKIP_BARRIER,REVEAL_NT,COUNT};
struct Pending{
    W ready;
    W id;
    U pc,actual_target;
    bool y;
    int action;
};
auto& model=cbp2016_tage_sc_l;
void service(Pending p){
    assert(p.action);
    if(p.action==3){
        auto id=((p.pc<<2)^p.pc)&((1u<<LOGB)-1);
        int ctr=btable[id].pred*2+btable[id>>HYSTSHIFT].hyst;
        ctr=clamp(ctr+(p.y?1:-1),0,3);
        btable[id].pred=ctr/2;
        btable[id>>HYSTSHIFT].hyst=ctr%2;
    }else{
        vis::learn_sc=p.action==1;
        vis::alloc_tage=p.action==2;
        // Full learner recomputation even for tag-only applies. Proves equivalence
        // without relying on early-return state in tag-only implementation.
        assert(!vis::tag_only);
        model.update(p.id,0,p.pc<<2,p.y,false,p.actual_target<<2);
    }
}
void run(int mode,int scenario,bool fixed){
    auto rows=readbinary<Trace>("gtrace_v2_tango_1508192.trace");
    auto e=readbinary<Event>("pilot/tango_"+to_string(fixed?0:mode)+".bp");
    auto d=readbinary<Stop>("pilot/tango_"+to_string(fixed?0:mode)+".hit");
    bool exact=scenario==ORIGINAL&&(!fixed||mode==0);
    W n=e.back().id+1;
    Target btb(scenario==FULLTAG||scenario==FULLBYTE?0:2,scenario==FULLBYTE?0:2);
    deque<Pending> pending;
    W j=0,h=0,serv=0,barrier=0;
    U errors=0,visible=0,hidden=0,missing=0,issuederr=0,hand=0,handled=0,saved=0,readout=0;
    W priorcorrection=0,unresolved=0;
    for(W i=0;i<n;++i){
        auto&r=rows[i];auto pc=r.pc;
        auto kind=r.type();
        bool y=kind==CND||kind==OTHER?r.taken:kind!=NONE;
        U actual=y?rows[i+1].pc:0;
        auto a=btb.access(i,pc,kind,actual,y,scenario==NO_HIDDEN_NT?1:scenario==NO_SILENT_NT?2:0);
        if(kind==NONE)continue;
        if(kind!=CND){
            if(y){
                vis::advance_global=true;vis::advance_local=false;
                model.TrackOtherInst(pc<<2,kind==IND||kind==ICALL||kind==RET?2:0,true,true,actual<<2);
            }
            continue;
        }
        const auto&q=e.at(j++);
        assert(q.id==i&&q.pc==pc);
        while(!pending.empty()&&pending.front().ready&&pending.front().ready<=q.fetch){
            service(pending.front());
            pending.pop_front();
        }
        if(exact)assert(q.fetch>=priorcorrection);
        bool guess=false;
        if(a.live()){
            guess=model.predict_using_given_hist(i,0,pc<<2,model.active_hist,true);
            if(exact)assert(q.raw==model.tage_pred&&q.bank==model.HitBank);
        }
        bool issue=guess||(a.forced()&&(scenario!=NO_FORCED_EMPTY||a.live()));
        if(exact)assert(q.pre==guess&&q.issued==issue&&q.guess==a.guess);
        bool reveal=a.live();
        // Pilot-only service replay uses the correction ledger to distinguish
        // revealed missing taken redirects from unobserved misses.
        if(exact&&!q.warm){
            while(h<d.size()&&d[h].id<i)h++;
            bool corrected=h<d.size()&&d[h].id==i;
            if(corrected){
                auto end=d[h].done+241513;
                if(end+1>q.fetch)priorcorrection=end+1;
                bool recovered=!!(d[h].flags&2);
                assert(recovered==y);
                reveal|=recovered;
            }else if(!q.done){
                ++unresolved;
                assert(i>=endROI);
                if((issue!=y)||(issue&&a.guess!=actual))assert(i==e.back().id);
                reveal|=y;
            }else assert(issue==y&&(!issue||a.guess==actual));
        }else reveal|=y;
        bool redirectedNT=scenario==REVEAL_NT&&!a.live()&&!y&&a.forced();
        reveal|=redirectedNT;
        const int takenAction[]={1,0,2,3,1,2};
        int action=redirectedNT||a.live()||mode==4?1:reveal?takenAction[mode]:mode==5?3:0;
        if(exact)assert(action==q.action&&reveal==(a.live()||y));
        if(action==1||action==2){
            auto uid=model.get_unique_inst_id(i,0);
            assert(model.pred_time_histories.emplace(uid,model.active_hist).second);
            ++saved;
        }
        if(reveal){
            vis::advance_local=true;vis::advance_global=y;
            const auto address=y?(actual<<2):((pc<<2)+(a.guess<pc?-1ULL:1ULL));
            model.history_update(i,0,pc<<2,1,issue,y,address);
        }
        if(action){
            Pending p{0,i,pc,actual,y,action};
            if(i<beginROI)service(p);
            else{
                p.ready=q.done?max({q.done+2,serv+1,barrier}):0;
                if(exact&&q.service)assert(p.ready==q.service);
                serv=p.ready;
                pending.push_back(p);
            }
        }else if(scenario==SKIP_BARRIER&&i>=beginROI)barrier=max(barrier,q.done+2);
        if(i>=beginROI&&i<endROI){
            hand+=action!=0;handled+=action==2;
            readout+=a.live()&&a.owner==pc&&guess!=y;
            visible+=a.live();hidden+=!a.live()&&!y;missing+=!a.live()&&y;
            errors+=a.live()&&issue!=y;
            issuederr+=issue!=y;
        }
    }
    assert(j==e.size());
    cout<<mode<<','<<scenario<<','<<fixed<<','<<j<<','<<visible<<','<<hidden<<','<<missing<<','<<hand<<','<<handled<<','<<errors<<','<<readout<<','<<issuederr<<','<<saved<<','<<unresolved<<'\n';
}
#ifndef LEARNER_ONLY
int main(int argc,char**argv){
    assert(argc==4);
    int mode=stoi(argv[1]),scenario=stoi(argv[2]),fixed=stoi(argv[3]);
    assert(mode>=0&&mode<6&&scenario>=0&&scenario<COUNT&&(fixed==0||fixed==1));
    random_mode=4;seed_key=0;choices.setup();model.setup();Seed=0;
    run(mode,scenario,fixed);
    model.terminate();
}

#endif
