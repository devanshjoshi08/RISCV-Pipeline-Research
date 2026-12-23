#include "sim.hh"
int main(int argc,char**argv){
  assert(argc==5);
  int n=atoi(argv[3]),warm=atoi(argv[4]);
  sub::Program p(argv[1],n,warm);
  int entries=getenv("ENTRIES")?atoi(getenv("ENTRIES")):16;
  int cap=getenv("CAP")?atoi(getenv("CAP")):8;
  for(int mode=0;mode<=3;mode++){
     sub::Machine machine(p,mode,cap,entries);auto s=machine.run();
     cout<<argv[2]<<","<<mode<<","<<entries<<","<<cap<<","<<p.errors<<","<<p.split<<","<<p.high<<","<<s.loads<<","<<s.stores<<","<<s.prim<<","<<s.second<<","<<s.hr<<","<<s.full<<","<<s.over<<","<<s.multi
         <<","<<s.peak<<","<<s.blocked<<","<<s.main<<","<<s.forward<<","<<s.attempts<<","<<s.groups<<","<<s.waiters<<","<<s.ab8<<","<<s.ab16<<","<<s.ab32<<","<<s.excess<<","<<s.maxline<<","<<s.waitAgain<<","<<s.q<<","<<s.prior<<","<<s.clock<<endl;
  }
}
