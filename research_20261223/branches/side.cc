#include "branch_io.h"
#include "event_rng.h"
#include "side.h"
#include "refbp.h"
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>
void test(const BranchInput&in,const char*name,int seed,int mode,int begin,u8*base){
 erng::seed=seed;erng::start=begin;enforce::mode=mode;
 int total=0,prior=0,miss=0,changed=0,id=0;
 {
  Reference predictor(64);
  for(auto&e:in.ctrl){
    auto g=predictor.at(e.unfold(),e.n);
    if(e.type!=COND)continue;
    if(!mode)base[id]=g.pred;
    bool ref=base[id++];
    if(e.n<begin)continue;
    prior+=ref!=e.taken;changed+=ref!=g.pred;miss+=g.pred!=e.taken;total++;
  }
 }
 assert(total==erng::audit.published&&id==in.ncond);
 printf("%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%zu,%d,%d,%d,%d,%d,%d,%d\n",name,seed,mode,total,prior,miss,changed,enforce::tries,enforce::affected,enforce::banned,enforce::selected,enforce::prior,size_t(0),enforce::hits,enforce::trained,enforce::replaced,enforce::skipped_write,enforce::skipped_penalty,enforce::skipped_weaken,enforce::resets);
}
int main(int argc,char**argv){
 assert(argc==9);
 BranchInput in(argv[1],atoi(argv[3]),atoi(argv[4]));
 int first=atoi(argv[5]);if(first<0)first=in.count/3;
 auto*base=(u8*)mmap(nullptr,in.ncond,PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANON,-1,0);
 assert(base!=MAP_FAILED);
 for(int seed=atoi(argv[6]);seed<atoi(argv[7]);seed++)for(int mode=0;mode<=enforce::highest;mode++)if((1<<mode)&atoi(argv[8])){
   fflush(nullptr);
   auto pid=fork();assert(pid>=0);
   if(!pid){test(in,argv[2],seed,mode,first,base);fflush(stdout);_exit(0);}
   int status=0;assert(waitpid(pid,&status,0)==pid&&WIFEXITED(status)&&!WEXITSTATUS(status));
 }
 assert(!munmap(base,in.ncond));
}
