#pragma once
// Counterfactual single lane for the full second-stage predictor. An
// independently trained first stage provides a response for every slot.
namespace slotlab{
enum Pick{LITE,FULL,HEAD,HEAD2,FIRSTTAKEN,WEAK,ERROR,NET,PCNET,REACH,REACH2,ORACLE,ORACLE2,IDLE,COUNT};
constexpr int NB=3;
struct Net{
 int n=0,t=0,error=0,net=0;
 void learn(bool truth,bool base,bool full){
    n++;t+=truth;error+=truth!=base;net+=(truth!=base)-(truth!=full);
    if(n==1024){n>>=1;t>>=1;error>>=1;net/=2;}
 }
 double ratio(int value,double p,int strength=16)const{return(value+p*strength)/(n+strength);}
};
struct Meta{
 int pc,conf;
 bool base;
 double prob,err,gain,local,weak;
};
struct Choice{
 Meta w[NB];bool full,truth;
 int pcindex,ghindex;
};
struct Point{int id;bool valid;Choice saved;};
struct Calibration{
 Net meta[NB][128],local[NB][4096];
 Point pending[512]{};
 // 3b BIM, 3b 12-bit gshare, 2b chooser, total 8 KiB for tournament.
 // Initialize T on BTB hits. Update only at the usual hit delay.
 int8_t bim[8192]{},gh[8192]{},choose[8192]{};
 void snapshot(Choice&v,u64 pc,bool full){
    v.full=full;
    int p=v.pcindex=scramble(pc)&8191;
    int g=v.ghindex=p^(bp.active_hist.GH&4095);
    for(int b=0;b<NB;b++){
       int x=bim[p],y=gh[g],z=choose[p];
       int strength=b==0?x:b==1?y:z<0?x:y;
       auto&u=v.w[b];u.base=strength>=0;
       u.pc=p&4095;
       int conf=(abs(2*strength+1)>>1);
       int alt=(abs(2*(b==0?y:b==1?x:z<0?y:x)+1)>>1);
       u.conf=conf+4*((x>=0)==(y>=0))+8*alt+32*int(u.base)+64*(z<0);
       assert(u.conf>=0&&u.conf<128);
       auto&global=meta[b][u.conf];auto&f=local[b][u.pc];
       double prior=.33/(1<<conf);
       u.weak=3-conf;
       u.err=global.ratio(global.error,prior);
       u.gain=global.ratio(global.net,prior/4);
       u.local=f.ratio(f.net,u.gain,32);
       u.prob=global.ratio(global.t,u.base?1-prior:prior);
    }
 }
 static void train(int8_t&x,bool t,int top=4){x=clamp(int(x)+(t?1:-1),-top,top-1);}
 void update(const Branch&e){
   if(!e.hit)return;
   auto&z=pending[e.id&511];assert(z.id==e.id);
   if(!z.valid)return;
   auto&s=z.saved;
   train(bim[s.pcindex],e.tk);
   train(gh[s.ghindex],e.tk);
   if(s.w[0].base!=s.w[1].base)train(choose[s.pcindex],e.tk==s.w[1].base,2);
   for(int b=0;b<NB;b++){
     auto&v=s.w[b];
     meta[b][v.conf].learn(e.tk,v.base,s.full);
     local[b][v.pc].learn(e.tk,v.base,s.full);
   }
 }
};
}
