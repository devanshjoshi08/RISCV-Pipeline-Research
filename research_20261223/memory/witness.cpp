#include "witness.hh"
int main(int argc,char**argv){
  assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);assert(warm>384&&n>warm);
  Graph g(n,384,6,10,2);g.read(argv[1],!string(argv[1]).ends_with(".gz"),false);
  Replay raw(g,warm);raw.ingest(argv[1]);CauseStudy p(g,raw);Witnesses w(raw,argv[1]);
  for(int gated:{0,1}){
     string prefix=string(argv[2])+",";
     p.run(prefix+"0",gated,2,0,[](int,auto&){return 0;});
     for(int kind:{0,1,2,4,8,14,30,46})for(int k:{2,4,14,31})
       if((k==2||k==4)&&kind!=1&&kind!=14&&kind!=46)continue;
       else if(gated&&k!=14&&k!=31)continue;
       else p.run(prefix+to_string(kind),gated,2,k,[&](int i,auto&t){return w(i,t,kind);});
  }
}
