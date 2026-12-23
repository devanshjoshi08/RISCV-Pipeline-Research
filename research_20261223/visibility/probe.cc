// Independent x86-only observation mask. No dynamic lookup for missed targets.
#include "../memory/cbp.h"
namespace vis {
bool advance_local=true,advance_global=true, learn_sc=true,need_provider=false;
bool alloc_tage=false,count_alloc=false;
int allocs=0;
}
#include "../branches/refbp.h"
namespace vis {
struct Edge {u64 pc,next,start;u32 n;u8 type,tk,broken,pad;};
static_assert(sizeof(Edge)==32);
enum Policy {BOTH,HITS,SPLIT,BASE,ALLOC,PROVIDER,SPLIT_ALLOC,ALL,FLAG,FLAG_SPLIT,PLAIN,HIT_PROVIDER,RAW,HIT_RAW,COUNT};
struct Tag {u64 pc=0;unsigned time=0;bool nt=false,back=false;};
struct Obs {Edge e;bool hit,nt,back;};
struct Pending {Obs b;bool pred,tagged;};
auto& bp=cbp2016_tage_sc_l;
struct Run {
 int mode,delay,pack;
 vector<array<Tag,4>> btb;
 unsigned serial=0;
 deque<Pending> q;
 int n=0,hits=0,hidden=0,targets=0,miss=0,nt_miss=0,tage=0,no_tag=0;
 int bypass=0,firstnt=0,train=0,miss_train=0,base_train=0,allow=0;
 u64 hist=0,digest=0,flags=0;
 bool in_roi=false;
 Obs lookup(const Edge& e){
    auto& set=btb[scramble(e.pc)&(btb.size()-1)];
    auto oldest=&set[0], found=(Tag*)nullptr;
    for(auto& tag:set){
        if (tag.time && tag.pc==e.pc) found=&tag;
        if(tag.time<oldest->time)oldest=&tag;
    }
    bool neg=found&&found->nt, back=found&&found->back;
    if(e.tk){
        if(!found)*oldest=Tag{e.pc,++serial,false,e.next<e.pc};
        else found->time=++serial;
    }else if(found&&e.type==COND)found->nt=true;
    return Obs{e,found!=nullptr,neg,back};
 }
 void drain(unsigned before){
    while(!q.empty() && q.front().b.e.n+delay<=before){
       auto [o,issued,tagged]=q.front();q.pop_front();
       auto& e=o.e;bool recover=!o.hit&&e.tk;
       learn_sc=o.hit||mode==BOTH||mode==ALLOC||mode==ALL||mode==PLAIN;
       if(mode==RAW||mode==HIT_RAW)learn_sc=false;
       if(mode==PROVIDER||mode==HIT_PROVIDER)learn_sc=o.hit&&tagged;
       alloc_tage=(recover&&(mode==ALLOC||mode==SPLIT_ALLOC))||mode==RAW||mode==HIT_RAW;
       count_alloc=recover&&e.n>=first;
       if(recover && mode==BASE){
         bp.BI=((e.pc<<2)^e.pc)&((1u<<LOGB)-1);
         bp.getbim();bp.baseupdate(true);continue;
       }
       if(recover&&mode!=ALL){
          bool ok=bp.pred_time_histories.emplace(bp.get_unique_inst_id(e.n,0),bp.active_hist).second;
          assert(ok);
       }
       bp.update(e.n,0,e.pc<<2,bool(e.tk),issued,e.next<<2);
    }
 }
 void advance(const Obs&o){
    auto&e=o.e;
    advance_global=e.tk||mode==PLAIN;advance_local=e.type==COND;
    hist=scramble(hist^((e.pc*23)^(u64(e.n)<<23)^(e.tk+2ull*advance_global)));
    if(e.type==COND){
      u64 next=(repair&&o.back&&!e.tk)?(e.pc<<2)-1:e.next<<2;
      bp.history_update(e.n,0,e.pc<<2,1,bool(e.tk),bool(e.tk),next);
    }else if(e.tk||mode==PLAIN){
      bp.TrackOtherInst(e.pc<<2,e.type==IJMP||e.type==RET||e.type==ICALL?2:0,true,bool(e.tk),e.next<<2);
    }
 }
 unsigned first;bool repair;
 void play(const char* file,unsigned count){
    ifstream f(file,ios::binary);assert(f);
    Edge e{};Obs last{};bool buffered=false;
    unsigned prev=0;
    while(f.read((char*)&e,sizeof(e))){
      assert(e.n<count&&e.type<NONE&&e.n>=prev&&e.tk<2);prev=e.n+1;
      if(buffered&&((last.e.pc^e.pc)>=32)){advance(last);buffered=false;}
      drain(e.n);
      Obs o=lookup(e);
      in_roi=e.n>=first;
      if(e.type==COND){
        bool neg=!o.hit&&!e.tk,may_train=!neg||mode==ALL;
        bool filter=mode==FLAG||mode==FLAG_SPLIT;
        bool forced=filter&&o.hit&&!o.nt;
        if(!o.hit&&(mode==HITS||mode==HIT_PROVIDER||mode==HIT_RAW||mode==FLAG))may_train=false;
        if(forced&&e.tk)may_train=false; // train on the first opposite outcome
        bool p=false,t=false,tagged=false;
        if(o.hit||mode==ALL){
          p=bp.predict(e.n,0,e.pc<<2);t=bp.tage_pred;tagged=bp.HitBank!=0;
          if(mode==RAW||mode==HIT_RAW)p=t;
          if(!may_train)assert(bp.pred_time_histories.erase(bp.get_unique_inst_id(e.n,0))==1);
        }
        bool answer=forced||p;
        if(may_train)q.push_back({o,answer,tagged});
        if(in_roi){
           n++;hits+=o.hit;hidden+=neg;targets+=!o.hit&&e.tk;
           bool wrong=o.hit&&answer!=e.tk;
           miss+=wrong;nt_miss+=wrong&&!e.tk;tage+=o.hit&&t!=e.tk;
           no_tag+=o.hit&&!tagged;
           train+=may_train;miss_train+=may_train&&!o.hit&&e.tk;
           base_train+=may_train&&!o.hit&&e.tk&&mode==BASE;
           bypass+=forced;firstnt+=forced&&!e.tk;
           flags=scramble(flags^((u64(e.n)<<5)|o.hit|(o.nt<<1)|(e.tk<<2)));
           digest=scramble(digest^((u64(e.n)<<5)|(o.hit&&answer)));
        }
        if(!delay||(o.hit&&answer!=e.tk)||(!o.hit&&e.tk))drain(UINT_MAX);
      }
      if((e.type==COND&&(o.hit||e.tk))||(e.type!=COND&&e.tk)){
        if(!pack||e.tk){advance(o);buffered=false;}
        else {last=o;buffered=true;}
      }
    }
    assert(f.eof()&&f.gcount()==0);
    if(buffered)advance(last);
    drain(UINT_MAX);assert(q.empty()&&bp.pred_time_histories.empty());
    assert(n==hits+hidden+targets&&nt_miss<=miss);
    cout<<n<<','<<hits<<','<<hidden<<','<<targets<<','<<miss<<','<<nt_miss<<','<<tage<<','<<no_tag<<','<<train<<','<<miss_train<<','<<base_train<<','<<allocs<<','<<bypass<<','<<firstnt<<','<<hex<<hist<<','<<flags<<','<<digest<<'\n';
 }
};
}
int main(int argc,char**argv){
 assert(argc==10);
 vis::Run run{};
 unsigned count=stoul(argv[2]);run.first=count/3;
 run.mode=stoi(argv[3]);run.delay=stoi(argv[4]);run.pack=stoi(argv[5]);run.repair=stoi(argv[6]);
 assert(run.mode>=0&&run.mode<vis::COUNT);
 run.btb.resize(stoi(argv[7])/4);assert(has_single_bit(run.btb.size()));
 random_mode=stoi(argv[8]);seed_key=stoull(argv[9]);choices.setup();
 vis::bp.setup();Seed=seed_key;
 run.play(argv[1],count);
 vis::bp.terminate();
}
