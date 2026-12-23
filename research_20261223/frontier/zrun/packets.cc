#define PACKET_SIM 1
#include "replay.cc"
int main(int argc,char**argv){
 assert(argc==4);auto x=stdin_data(U(atoi(argv[3]))<<20);int lv=atoi(argv[2]);
 Frame f(x,lv);Census c;c.inspect(x);
 for(U k:{8})for(U mode:{0,1}){
  Measure m;stripe_log.clear();m.replay(x,k,mode);
  for(U power:{7,9,11})for(U penalty:{1})for(U policy:{0,1})for(U depth:{1,4}){
   U64 duration=0,checks=0,waste=0,meta=0,init=0,work=0;
   for(const auto& v:stripe_log){
    auto o=model(v,power,k,penalty,policy,depth);duration+=o.cycles;checks+=o.attempt;waste+=o.failed;meta+=o.tagbits;init+=o.scan;work+=o.spent;
   }
   assert(checks==m.matches+waste&&work==m.fix);
   cout<<argv[1]<<","<<lv<<","<<x.size()<<","<<f.compressed.size()<<","<<blocks.size()<<","<<op.size()<<","<<k<<","<<mode<<","<<power<<","<<penalty<<","<<policy<<","<<depth<<","<<m.tags<<","<<m.written<<","<<m.matches<<","<<m.delayed_bytes<<","<<m.base<<","<<m.stage<<","<<m.fix<<","<<duration<<","<<checks<<","<<waste<<","<<meta<<","<<init<<","<<double(m.base)/(m.stage+duration)<<","<<double(m.base)/(m.stage+duration+init)<<"\n";
  }
 }
}
