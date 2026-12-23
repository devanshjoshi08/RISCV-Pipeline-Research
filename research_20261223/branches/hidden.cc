#include <unordered_set>
// Compare TAGE on a fixed set of conditional BTB hits. The BTB is driven by
// the same correct-path transfers in every mode. All taken edges, including
// uncovered targets, enter history as soon as the corrected stream resumes.
#include "branch_io.h"
#include <sys/wait.h>
#include <unistd.h>
#include "hidden_route.h"
#include "seznec_cbp2025.h"
namespace hid {
static bool fixed_drain,hidden_base;
#include "parts.h"
enum Mode{ALL,VISIBLE,SKIP,TAKEN,PRIOR_TK,PRIOR_PC,ALL_SKIP,TA_VIS,TA_ALL,VI_TA,VI_ALL,AL_VIS,TA_SKIP,TV_SKIP,TV_EVER,TV_NEVER,TV_BIM,TV_SC,TV_TAG,TV_SAMPLE,TV_BIAS,TV_BLOOM,TV_ONLY,TV_FAIR,TV_HITSC,TV_HITTAG,TV_QUARTER,TV_GLOBAL,TV_REPEAT,TV_FIRST,NR_HITSC,NR_SKIP,SAMP_SC,SAMP_FAKE,SAMP_REV,SAMP_LATE,SAMP_TOK,ALLO_SKIP,ALLO_HIT,DENY_SKIP,DENY_HIT,RAW_SKIP,RAW_HIT,XS_ONLY,XS_LAUNCH,NR_LOW,MPP_PRIOR,MPP_INC,MPP_SC,MPP_PLUS,MPP_TAGE,DEFAULT_T,MPP_LIFE,MPP_LIFEPLUS,INJ_PRIOR,RAW_ONLY,BIM_RESTORE,FIRST_RESTORE,RETURN_RESTORE,BALANCED_ALL,RAW_ALL,NOALLOC_LOW,TRAIN_LOW,ASSERT_LOW,COUNT};
struct Set{
 u64 way[4]{};bool observed[4]{};bool prior;
 bool access(u64 pc,bool taken){
   int i=0;while(i<4&&way[i]!=pc)i++;bool hit=i<4;
   prior=hit&&observed[i];
   if(taken){if(i==4)i=3;for(;i;i--){way[i]=way[i-1];observed[i]=observed[i-1];}way[0]=pc;observed[0]=prior;}
   else if(hit)observed[i]=true;
   return hit;
 }
};
struct Branch{u64 pc,next;int n,id,packet,type;bool hit,tk,seen,ever,bloom,observed,lifetime;};
struct Event{Branch e;bool p,provider;};
struct Front{
 vector<Branch> v;
 int start,shift;
 Front(const BranchInput&in,int bytes,int entries,int sh):start(in.count/3),shift(sh){
   vector<Set> btb(entries/4);unordered_map<u64,int> seen;unordered_set<u64> lifetime;
   u8 bits[3][8192]{};int id=0,packet=0;u64 last=~0ULL;
   for(auto&e:in.ctrl){
     auto&prior=seen[e.pc];u64 b=e.pc/bytes;
     if(last!=b)packet++;
     last=e.taken?~0ULL:b;
     auto&set=btb[scramble(e.pc)&(btb.size()-1)];bool hit=set.access(e.pc,e.taken);
     bool bloom=true;
     for(int j=0;j<3;j++){
       auto&cell=bits[j][(scramble(e.pc)>>(13*j))&8191];
       if(!cell)bloom=false;
       if(e.type==COND&&e.taken)cell=1;
     }
     v.push_back({e.pc<<sh,e.target<<sh,e.n,++id,packet,int(e.type),hit,e.taken,prior>0,prior>1,bloom,set.prior,lifetime.count(e.pc)!=0});
     if(!e.taken&&e.type==COND)lifetime.insert(e.pc);
     prior=max(prior,1+e.taken);
   }
 }
};
#include "hidden_margin.h"
struct Stats{
  int n=0,nt=0,hidden=0,cold=0,stable=0,prior=0,hits=0,miss=0,target=0,unknown_error=0,untaken_error=0,htkerr=0,bulk=0,affected=0,near=0,nearerr=0,updates=0;
};
static CBP2025 bp;
struct Trial{
 int mode,delay; bool packed;Stats st;
 int start;int label=0,mask=255;
 deque<Event> q;
 void drain(int n){
  while(!q.empty()&&q.front().e.n+delay<=n){
    auto [e,p,provider]=q.front();q.pop_front();
    bool hidden=!e.hit&&!e.tk;
    if(!e.hit&&mode==BIM_RESTORE){
       BI=(e.pc>>2)&((1u<<LOGB)-1);bp.getbim();bp.baseupdate(true);
    }else if(hidden&&mode==TV_GLOBAL){
       if((scramble(e.id)&7)==0)bp.ctrupdate(CountMiss11,false,8);
    }else if(hidden&&(mode==TV_BIM||hidden_base)){
       BI=(e.pc>>2)&((1u<<LOGB)-1);bp.getbim();bp.baseupdate(false);
    }else{
       // A previously unseen taken branch forces recovery. At the update
       // below, history has not yet advanced past this missed transfer.
       if(!e.hit&&(mode==NR_SKIP||mode==NR_HITSC||(mode>=ALLO_SKIP&&mode!=BALANCED_ALL&&mode!=RAW_ALL)||(hidden&&mode==SAMP_LATE))){
         auto [it,inserted]=bp.pred_time_histories.emplace(bp.get_unique_inst_id(e.id,0),bp.active_hist);
         assert(inserted);
       }
       ht::learnsc=!(hidden&&mode==TV_TAG)&&!(!e.hit&&(mode==TV_HITSC||mode==NR_HITSC));
       ht::learnglobal=!(hidden&&(mode==TV_SC||(mode>=SAMP_SC&&mode<=SAMP_TOK)))&&!(!e.hit&&mode==TV_HITTAG);
       ht::parts=e.hit?255:mask;
       ht::stats=e.hit?&ht::hit:e.tk?&ht::target:&ht::hidden;
       ht::roi=e.n>=start;ht::id=e.id;
       ht::route=0;ht::decouple_u=false;
       bool xs=mode==XS_ONLY||mode==XS_LAUNCH;
       if(xs)ht::learnsc=e.hit&&provider;
       if(mode==ALLO_HIT||mode==DENY_HIT||mode==RAW_HIT||mode==NR_LOW)ht::learnsc=e.hit;
       if(!e.hit&&(mode==ALLO_SKIP||mode==ALLO_HIT))ht::route=1;
       if(!e.hit&&(mode==DENY_SKIP||mode==DENY_HIT))ht::route=2;
       if(mode==RAW_SKIP||mode==RAW_HIT){ht::route=1;ht::decouple_u=true;}
       if((mode==NR_LOW&&!e.hit)||(xs&&(!e.hit||!provider))){ht::route=3;ht::decouple_u=true;}
       if(mode==RAW_ONLY||mode==RAW_ALL){ht::route=1;ht::decouple_u=true;}
       if(!e.hit&&(mode==FIRST_RESTORE||mode==RETURN_RESTORE||mode==NOALLOC_LOW||mode==TRAIN_LOW||mode==ASSERT_LOW)){
         ht::route=mode==NOALLOC_LOW?2:3;ht::decouple_u=true;ht::learnsc=mode==TRAIN_LOW;
       }
       if((mode>=MPP_PRIOR&&mode<=INJ_PRIOR)){
         bool gate=e.hit&&(e.observed||(!e.tk&&mode!=MPP_PRIOR&&mode!=INJ_PRIOR));
         if(mode==MPP_LIFE||mode==MPP_LIFEPLUS)gate=e.hit&&(e.lifetime||!e.tk);
         if(mode==DEFAULT_T)gate=e.hit;
         ht::learnsc=gate;
         ht::learnglobal=gate||(mode==MPP_SC||mode==MPP_TAGE)||(mode==MPP_PLUS&&!e.hit)||(mode==MPP_LIFEPLUS&&!e.hit)||((mode==INJ_PRIOR)&&!e.hit);
         if(!gate){ht::route=3;ht::decouple_u=true;}
       }
       u64 pc=e.pc;
       if(hidden&&mode==SAMP_FAKE)pc=(scramble(e.pc)&0xffffffffffULL)<<2;
       if(hidden&&mode==SAMP_TOK)pc=0xffffbcadc000ULL;
       ht::nosc=!e.hit&&mode==ASSERT_LOW;
       bp.update(e.id,0,pc,e.tk||(hidden&&mode==SAMP_REV),p,e.next);
    }
  }
 }
 void record(const Branch&e,bool global=true,bool local=true){
   ht::global=global;ht::local=local;
   if(e.type==COND)bp.history_update(e.id,0,e.pc,1,e.tk,e.next);
   else bp.TrackOtherInst(e.pc,(e.type==IJMP||e.type==ICALL||e.type==RET)?2:0,true,e.next);
 }
 void play(const Front&f,const char*name,int entries){
   label=mode;
   if(mode>=64){
     mask=parts[mode%64];
     mode=mode<128?TRAIN_LOW:mode<192?NR_SKIP:RAW_SKIP;
   }
   start=f.start;Margin margin;int recent=-999;
   Branch last{},local{};bool prior=false,localprior=false;
   auto flush=[&](){
     if(prior&&localprior&&last.id==local.id)record(last);
     else{
       if(prior)record(last,true,false);
       if(localprior)record(local,false,true);
     }
     prior=localprior=false;
   };
   for(auto&e:f.v){
     if((prior&&e.packet!=last.packet)||(localprior&&e.packet!=local.packet))flush();
     drain(e.n);
     bool untracked=e.type==COND&&!e.hit&&!e.tk;
     bool see=!untracked,sc=true;
     if(e.type==COND){
        switch(mode){
         case ALL:case ALL_SKIP:see=true;break;
         case PRIOR_TK:see=e.tk||e.ever;break;
         case PRIOR_PC:see=e.tk||e.seen;break;
         case TAKEN:case TA_SKIP:case TA_VIS:case TA_ALL:see=e.tk;break;
         case AL_VIS:see=true;break;
        }
        sc=see;
        if(mode==TA_VIS||mode==AL_VIS)sc=!untracked;
        if(mode==TA_ALL||mode==VI_ALL)sc=true;
        if(mode==VI_TA)sc=e.tk;
        bool train=!untracked||(mode!=SKIP&&mode!=ALL_SKIP&&mode!=TA_SKIP);
        if(mode>=TV_SKIP){
           see=e.tk;sc=!untracked;
           if(untracked){
             if(mode==TV_SKIP)train=false;
             if(mode==TV_EVER)train=e.ever;
             if(mode==TV_NEVER)train=!e.ever;
             if(mode==TV_BLOOM)train=e.bloom;
             if(mode==TV_SAMPLE)train=(scramble(e.id)&15)==0;
             if(mode==TV_BIAS){
               auto i=(e.pc>>2)&((1u<<LOGB)-1);
               train=btable[i].pred||btable[i>>HYSTSHIFT].hyst<=1;
             }
           }
        }
        if(mode>=TV_ONLY&&!e.hit){
           if(mode==TV_ONLY)train=false;
           if(mode==TV_FAIR)train=(scramble(e.id)&15)==0;
           if(mode==TV_HITSC||mode==TV_HITTAG)train=e.tk;
           if(mode==TV_QUARTER)train=e.tk||(scramble(e.id)&3)==0;
           if(mode==TV_REPEAT)train=e.tk&&e.ever;
           if(mode==TV_FIRST)train=e.tk&&!e.ever;
           if(mode==NR_HITSC||mode==NR_SKIP||mode>=ALLO_SKIP)train=e.tk&&mode!=XS_ONLY;
           if(mode==RAW_ONLY)train=false;
           if(mode==FIRST_RESTORE)train=e.tk&&!e.ever;
           if(mode==RETURN_RESTORE)train=e.tk&&e.ever;
           if(mode==BALANCED_ALL||mode==RAW_ALL)train=true;
           if((mode>=SAMP_SC&&mode<=SAMP_TOK))train=e.tk||(scramble(e.id)&15)==0;
           if((mode>=MPP_PRIOR&&mode<=INJ_PRIOR))train=e.tk&&(mode==MPP_PLUS||mode==MPP_TAGE||mode==MPP_LIFEPLUS||mode==INJ_PRIOR);
        }
        if(untracked&&hidden_base)train=true;
        bool pred=false,bypass=false;
        if(train){
           bool late=!e.hit&&(mode==NR_SKIP||mode==NR_HITSC||(mode>=ALLO_SKIP&&mode!=BALANCED_ALL&&mode!=RAW_ALL)||(untracked&&mode==SAMP_LATE));
           if(untracked&&hidden_base){}else if(!late&&untracked&&(mode>=SAMP_SC&&mode<=SAMP_TOK)){
             auto [it,inserted]=bp.pred_time_histories.emplace(bp.get_unique_inst_id(e.id,0),bp.active_hist);
             assert(inserted);
           }else if(!late&&(!untracked||(mode!=TV_BIM&&mode!=TV_GLOBAL)))pred=bp.predict(e.id,0,e.pc);
           bool provider=e.hit&&HitBank>0;
           bypass=e.hit&&(mode==XS_ONLY||mode==XS_LAUNCH)&&!provider;
           if(bypass)pred=tage_pred;
           if(e.hit&&(mode>=MPP_PRIOR&&mode<=INJ_PRIOR)){
             bypass=!(mode==MPP_LIFE||mode==MPP_LIFEPLUS?e.lifetime:e.observed);
             if(bypass)pred=(mode==MPP_SC||mode==MPP_TAGE)?tage_pred:true;
           }
           q.push_back({e,pred,provider});
        }
        if(e.hit)margin.add(e,pred,e.n>=f.start,bypass);
        bool miss=e.hit&&pred!=e.tk;
        if(e.n>=f.start){
          st.n++;st.nt+=!e.tk;st.hidden+=untracked;st.cold+=untracked&&!e.seen;
          st.stable+=untracked&&e.seen&&!e.ever;st.prior+=untracked&&e.ever;
          st.hits+=e.hit;st.miss+=miss;st.target+=!e.hit&&e.tk;
          st.unknown_error+=!e.hit&&pred!=e.tk;st.untaken_error+=miss&&!e.tk;st.htkerr+=miss&&e.tk;
          st.updates+=train;st.bulk+=see;st.affected+=e.hit&&e.packet-recent<=8;
          st.near+=e.hit&&e.packet-recent<=2;st.nearerr+=miss&&e.packet-recent<=2;
        }
        if(untracked)recent=e.packet;
        if(delay==0||(miss&&!fixed_drain)||(!e.hit&&e.tk))drain(INT_MAX-delay);
     }
     if(see||sc){
        if(packed){if(see){last=e;prior=true;}if(sc){local=e;localprior=true;}}
        else record(e,see,sc);
     }
   }
   drain(INT_MAX-delay);assert(bp.pred_time_histories.empty());auto&s=st;
   assert(margin.misses==s.miss&&margin.hit==s.hits);margin.dump(name,label,packed);ht::print(name,label,packed);
   printf("%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",name,entries,label,int(packed),delay,s.n,s.nt,s.hidden,s.cold,s.stable,s.prior,s.hits,s.miss,s.target,s.unknown_error,s.untaken_error,s.htkerr,s.bulk,s.affected,s.near,s.nearerr,s.updates,f.start);
 }
};
}
int main(int argc,char**argv){
 using namespace hid;assert(argc==15);ht::seed=atoi(argv[9]);int profile=atoi(argv[10]);fixed_drain=atoi(argv[11]);
 BranchInput input(argv[1],atoi(argv[2]),atoi(argv[3]));int entries=atoi(argv[5]),delay=atoi(argv[6]),pack=atoi(argv[8]);u64 mask=strtoull(argv[7],nullptr,10);
 Front f(input,32,entries,atoi(argv[2])?2:0);
 int start=atoi(argv[12]),initial=atoi(argv[13]);hidden_base=atoi(argv[14]);
 if(start>=0){assert(start<input.count);f.start=start;}
 // Input -4 strong NT, -3 NT with hysteresis 2, 0..3 T with 0..3.
 // Default -1 here leaves native NT hysteresis 1. Explicit weak NT uses -2.
 if(initial!=-1)for(int i=0;i<(1<<LOGB);i++){
    btable[i].pred=initial>=0;
    btable[i].hyst=initial>=0?initial:initial==-2?0:-initial-1;
 }
 for(int packed=0;packed<2;packed++)if(pack&(1<<packed))
 for(int m=0;m<COUNT;m++)if(mask&(1ULL<<m)){
   fflush(nullptr);auto pid=fork();assert(pid>=0);
   if(!pid){Trial t{m+64*profile,delay,bool(packed)};t.play(f,argv[4],entries);fflush(stdout);_exit(0);}
   int s=0;assert(waitpid(pid,&s,0)==pid&&WIFEXITED(s)&&!WEXITSTATUS(s));
 }
}
