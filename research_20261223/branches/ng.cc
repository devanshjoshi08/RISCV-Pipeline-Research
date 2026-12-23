// Probe the stronger CBP-NG reference on already held correct-path traces.
// Original source is fetched by content hash together with its MIT license.
#include "branch_io.h"
#include "ng_mask.h"
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>
#ifdef UNTOUCHED
#include "seznec_cbp2025.h"
#else
#include "patched.h"
#endif
static CBP2025 ng_reference;
struct Pending{u64 id,pc,next;int n;bool y,p;};
void trial(const BranchInput&input,const char*name,int first,int delay,int shift,int mode,int seed,u8*base){
 gate::mode=mode;gate::seed=seed;
 deque<Pending> q;
 auto drain=[&](int n){
   while(!q.empty()&&q.front().n+delay<=n){
      auto w=q.front();q.pop_front();
      gate::start(w.id,w.n>=first);
      ng_reference.update(w.id,0,w.pc,w.y,w.p,w.next);
   }
 };
 int cid=0,total=0,miss=0,prior=0,changed=0;
 u64 serial=0,checksum=0;
 for(auto&e:input.ctrl){
    ++serial;
    u64 pc=e.pc<<shift,target=e.target<<shift;
    drain(e.n);
    if(e.type!=COND){
      ng_reference.TrackOtherInst(pc,(e.type==IJMP||e.type==ICALL||e.type==RET)?2:0,true,target);
      continue;
    }
    bool pred=ng_reference.predict(serial,0,pc);
    ng_reference.history_update(serial,0,pc,1,e.taken,target);
    q.push_back({serial,pc,target,e.n,e.taken,pred});
    if(!delay||pred!=e.taken)drain(INT_MAX-delay);
    if(!mode)base[cid]=pred;
    bool prev=base[cid++];
    checksum=scramble(checksum^(u64(e.n)<<1)^pred);
    if(e.n>=first){
       total++;miss+=pred!=e.taken;prior+=prev!=e.taken;changed+=prev!=pred;
    }
 }
 drain(INT_MAX-delay);assert(ng_reference.pred_time_histories.empty()&&cid==input.ncond&&gate::retries==0);
#ifndef UNTOUCHED
 assert(gate::ordinal==cid);
#endif
 printf("%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%llx\n",name,delay,shift,seed,mode,total,prior,miss,changed,gate::attempts,gate::coverage,gate::blocked,gate::written,gate::idxsum,(unsigned long long)checksum);
}
int main(int argc,char**argv){
 assert(argc==11);
 BranchInput input(argv[1],atoi(argv[3]),atoi(argv[4]));int first=atoi(argv[5]),delay=atoi(argv[7]),shift=atoi(argv[8]);u64 mask=strtoull(argv[6],nullptr,10);if(first<0)first=input.count/3;
 auto*base=(u8*)mmap(nullptr,input.ncond,PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANON,-1,0);assert(base!=MAP_FAILED);
 for(int seed=atoi(argv[9]);seed<atoi(argv[10]);seed++)for(int mode=0;mode<gate::MAXMODE;mode++)if(mask&(1ULL<<mode)){
   fflush(nullptr);auto pid=fork();assert(pid>=0);
   if(!pid){trial(input,argv[2],first,delay,shift,mode,seed,base);fflush(stdout);_exit(0);}
   int status=0;assert(waitpid(pid,&status,0)==pid&&WIFEXITED(status)&&!WEXITSTATUS(status));
 }
 assert(!munmap(base,input.ncond));
}
