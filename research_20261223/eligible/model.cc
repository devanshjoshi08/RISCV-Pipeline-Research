// Single-core DPC4 callback. The correct-path simulator advances branch history
// after each control. No wrong-path labels are inserted.
#include "../memory/cbp.h"
namespace vis {
bool tag_only=false, advance_local=true, advance_global=true, learn_sc=true, need_provider=false;
bool alloc_tage=false,count_alloc=false;
int allocs=0;
}
#include "../branches/refbp.h"
namespace vis {
enum Policy{BOTH,HITS,SPLIT,BASE,ALL,PC,REPLAY,EARLY,VERIFY,COUNT};
enum Action:uint8_t{SKIP,TRAIN,TAG,SMALL};
struct E {
    u64 pc,target,btb;
    u32 id,fetch,done,service;
    u8 y,issued,forced,pre,action,warm,hbank,raw;
};
static_assert(sizeof(E)==48);
unsigned get(const char*key,unsigned fallback){return getenv(key)?unsigned(stoul(getenv(key))):fallback;}
struct Sim {
    CBP2016_TAGE_SC_L&bp=cbp2016_tage_sc_l;
    unsigned begin=get("V_CUT",500000),end=get("V_END",1500000),policy=get("V_MODE",0);
    unsigned slots=get("V_SLOTS",1),lat=get("V_LATENCY",2),reserve=get("V_RESERVE",0);
    unsigned now=0,count=0,warm_count=0,peak=0,peak_ctx=0;
    size_t head=0,nctx=0;
    u64 stream=0,wpath=0,snap=0;
    vector<E> rec;
    vector<unsigned> map_id,wait;
    Sim(){
       assert(begin<end&&slots&&policy<COUNT);
       map_id.resize(end+65536,UINT32_MAX);
       rec.reserve(end/4);wait.reserve(end/4);
       random_mode=get("V_RNG",4);seed_key=get("V_SEED",0);
       choices.setup();bp.setup();Seed=seed_key;
       assert(btable[0].hyst==int(!getenv("STRONG_NT")));
    }
    void apply(E&e,unsigned t){
       assert(!e.service);
       if(e.id>=begin)assert(e.done&&e.done+lat<=t);
       if(e.action==SMALL){
           bp.BI=((e.pc<<2)^e.pc)&((1u<<LOGB)-1);
           bp.getbim();bp.baseupdate(e.y);
       }else if(e.action!=SKIP){
           assert(nctx>0);nctx--;
           tag_only=(e.action==TAG&&policy!=VERIFY);learn_sc=(e.action!=TAG);
           alloc_tage=(e.action==TAG);count_alloc=e.id>=begin&&!e.btb;
           bp.update(e.id,0,e.pc<<2,e.y,e.pre,e.target<<2);
           tag_only=false;
       }
       e.service=t;
    }
    void tick(unsigned t){
       for(unsigned i=0;i<slots&&head<wait.size();++i){
          auto&e=rec[wait[head]];
          if(!e.done||e.done+lat>t)break;
          apply(e,t);++head;
       }
    }
    void ready(u64 id,unsigned t){
       assert(id<map_id.size()&&map_id[id]!=UINT32_MAX);
       E&e=rec[map_id[id]];assert(!e.done&&e.fetch<=t&&e.id==id);
       e.done=t;
    }
    bool predict(u64 id,u64 ip,int type,bool y,u64 dst,u64 guess,bool forced,bool fallback,unsigned t,bool warm){
       assert(id==count++&&id<map_id.size()&&now<=t&&type>=0&&type<=NONE);now=t;
       if(warm)warm_count=count;
       if(type==NONE)return fallback;
       u64 pc=ip<<2, next=dst<<2;
       if(id>=begin&&id<end)stream=scramble(stream^scramble(ip)^scramble(guess)^scramble(dst)^((id<<8)|(type<<3)|(y<<2)|forced));
       if(warm)wpath=scramble(wpath^ip^(id<<20)^t);
       if(type!=COND){
          if(y){
             advance_global=true;advance_local=false;
             bp.TrackOtherInst(pc,type==IJMP||type==ICALL||type==RET?2:0,true,true,next);
          }
          return fallback;
       }
       assert(map_id[id]==UINT32_MAX);map_id[id]=rec.size();
       E&e=rec.emplace_back();
       e.id=id;e.pc=ip;e.target=dst;e.btb=guess;e.y=y;e.fetch=t;e.forced=forced;e.warm=warm;
       bool hit=guess!=0;
       bool eager=policy==EARLY;
       bool complete=policy==ALL||eager;
       e.action=hit||complete?TRAIN:SKIP;
       if(!hit&&!complete){
          if(y){
             if(policy==BOTH)e.action=TRAIN;
             if(policy==SPLIT||policy==PC||policy==VERIFY)e.action=TAG;
             if(policy==BASE)e.action=SMALL;
          }else if(policy==PC)e.action=SMALL;
       }
       if(hit||eager){
           e.pre=bp.predict(id,0,pc);e.hbank=bp.HitBank;e.raw=bp.tage_pred;nctx++;
       }else if(e.action==TRAIN||e.action==TAG){
           // Diagnostic checkpoint of the recovery context. No prediction.
           auto k=bp.get_unique_inst_id(id,0);
           bool ok=bp.pred_time_histories.emplace(k,bp.active_hist).second;
           assert(ok);nctx++;
       }
       e.issued=e.pre||forced;
       if(hit||y){
           advance_global=y;advance_local=true;
           u64 synthetic=y?next:((guess<ip)?pc-1:pc+1);
           bp.history_update(id,0,pc,1,e.issued,y,synthetic);
       }
       // Training on the initial prefix is immediate. All later feedback
       // requires an actual completion, including any warm-phase overdraw.
       if(id<begin){if(e.action!=SKIP||reserve)apply(e,t);}
       else if(e.action!=SKIP||reserve)wait.push_back(map_id[id]);
       peak=max(peak,unsigned(wait.size()-head));
       peak_ctx=max(peak_ctx,unsigned(nctx));
       return e.issued;
    }
    ~Sim(){
       assert(count>=end&&bp.pred_time_histories.size()==nctx);
       FILE*f=fopen(getenv("V_OUT"),"wb");assert(f);
       assert(fwrite(rec.data(),sizeof(E),rec.size(),f)==rec.size());assert(!fclose(f));
       ofstream summary(getenv("V_STATS"));
       summary<<count<<','<<warm_count<<','<<rec.size()<<','<<wait.size()<<','<<head<<','<<peak<<','<<peak_ctx<<','<<nctx<<','<<allocs<<','<<hex<<stream<<','<<wpath<<'\n';
       assert(summary.good());bp.terminate();
    }
};
Sim&driver(){static Sim x;return x;}
}
extern "C" bool eligible_predict(uint64_t id,uint64_t pc,int type,bool y,uint64_t actual,uint64_t btb,bool forced,bool def,unsigned t,bool warm){
    return vis::driver().predict(id,pc,type,y,actual,btb,forced,def,t,warm);
}
extern "C" void eligible_ready(uint64_t id,unsigned t){vis::driver().ready(id,t);}
extern "C" void eligible_tick(unsigned t){vis::driver().tick(t);}
