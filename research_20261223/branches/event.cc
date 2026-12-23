// Causal paired controls. Each model starts from identical cold upstream
// predictor state in a single sequential child. mmap contains only the current
// seed's baseline decisions and is used solely to score differential drift.
#include "macro.h"
#include "event_rng.h"
#define RHYTHM_LIB
#include "rhythm.cc"
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>
enum Mode{BASE,FIX,RUN,BOTH,SHIFT,MODES};
static const char* modes[]={"base","loop","run","looprun","shift"};
static bool advice(runs::Predictor&r,u64 pc,int n,Reference::Guess g){
 r.drain(n);
 auto it=r.histories.find(pc);
 if(it==r.histories.end())return g.pred;
 auto&site=it->second;
 int len=site.pick[runs::CHANGING].n;
 if(!len||site.len>len)return g.pred;
 bool pred=site.dir^(site.len==len);
 if(pred==g.pred)return g.pred;
 auto&table=r.models[(pc<<1)|site.dir];
 int bin=g.confidence*2+(g.pred!=site.dir);
 return table.chosen[runs::CHANGING][bin]>=3?pred:g.pred;
}
void simulate(const BranchInput&in,const char*name,int seed,Mode mode,int first,int delay,u8*reference){
 bool vary_native=getenv("BRANCH_VARY_NATIVE")!=nullptr;
 erng::seed=vary_native?-1:seed;erng::repair=mode==FIX||mode==BOTH;erng::start=first;
 runs::Predictor r(delay,first);
 int total=0,refmiss=0,passive=0,miss=0,drift=0,changed=0,wins=0,losses=0;
 int target=-1;
 u64 checksum=0,digest=0;
 {
   Reference bp(delay);
   if(vary_native&&seed>=0)Seed=seed;
   size_t id=0;
   for(auto&e:in.ctrl){
     if(e.type!=COND){bp.at(e.unfold(),e.n);continue;}
     bool final=false,pick=false;
     auto g=bp.decide(e.unfold(),e.n,[&](Reference::Guess guess){
        pick=advice(r,e.pc,e.n,guess);
        final=mode==RUN||mode==BOTH?pick:guess.pred;
        if(mode==SHIFT&&target<0&&e.n>=first){target=e.n;final=!guess.pred;}
        return final;
     },mode!=SHIFT);
     r.at(e,g);
     if(mode==BASE)reference[id]=g.pred;
     bool before=reference[id++];
     checksum=scramble(checksum^(u64(e.n)<<1)^final);
     digest=scramble(digest^(u64(e.n)<<1)^g.pred);
     if(e.n<first)continue;
     total++;refmiss+=before!=e.taken;passive+=pick!=e.taken;
     miss+=final!=e.taken;changed+=before!=final;drift+=before!=g.pred;
     wins+=final!=g.pred&&final==e.taken;losses+=final!=g.pred&&final!=e.taken;
   }
   assert(id==size_t(in.ncond));
 }
 auto a=erng::audit;
 assert(a.published==total&&a.spurious+a.missed==a.stale);
 int shadow=miss+wins-losses;
 assert(shadow-passive==r.score[runs::CHANGING].win-r.score[runs::CHANGING].loss);
 printf("%s,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%llx,%llx\n",
    name,seed,modes[mode],in.count-first,total,refmiss,shadow,passive,miss,wins,losses,drift,changed,
    a.stale,a.spurious,a.missed,a.reverted,a.looplive,a.published,a.draws,a.allocdraws,target,
    (unsigned long long)digest,(unsigned long long)checksum);
}
int main(int argc,char**argv){
 assert(argc==10);
 int w=atoi(argv[2]),count=atoi(argv[3]),first=atoi(argv[4]),delay=atoi(argv[5]),from=atoi(argv[6]),to=atoi(argv[7]),mask=atoi(argv[8]);
 BranchInput in(argv[1],w,count);
 if(first<0)first=in.count/3;
 assert(from>=-1&&to>from&&in.ncond>0&&mask&1);
 auto*map=(u8*)mmap(nullptr,in.ncond,PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANON,-1,0);assert(map!=MAP_FAILED);
 for(int seed=from;seed<to;seed++)for(int m=0;m<MODES;m++)if(mask&(1<<m)){
   fflush(nullptr);
   pid_t pid=fork();assert(pid>=0);
   if(!pid){
     simulate(in,argv[9],seed,Mode(m),first,delay,map);
     fflush(stdout);_exit(0);
   }
   int status=0;assert(waitpid(pid,&status,0)==pid&&WIFEXITED(status)&&WEXITSTATUS(status)==0);
 }
 assert(!munmap(map,in.ncond));
}
