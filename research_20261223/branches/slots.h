#pragma once
// Passive service arbitration with all original update feedback.
// Positions and context at the prediction packet are frozen. The policy
// never consults future correctness (except the explicitly named oracle).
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
};
struct Point{int id;bool valid;Choice saved;};
struct Calibration{
 Net meta[NB][128],local[NB][4096];
 Point pending[512]{};
 void snapshot(Choice&v,u64 pc,bool full){
    v.full=full;
    for(int b=0;b<NB;b++){
       auto&u=v.w[b];u.base=b==0?tage_pred:b==1?predTSC:(BIM>=0);
       u.pc=(scramble(pc)&4095);u.conf=TAGECONF+4*(HitBank>0)+8*int(LongestMatchPred==alttaken)+16*((BIM>=0)==LongestMatchPred)+32*int(u.base)+64*(tage_pred!=u.base);
       assert(u.conf>=0&&u.conf<128);
       auto&g=meta[b][u.conf];auto&f=local[b][u.pc];
       double prior=.25/(1<<TAGECONF);
       u.weak=3-(b==2?(abs(2*BIM+1)>>1):TAGECONF);
       u.err=g.ratio(g.error,prior);
       u.gain=g.ratio(g.net,prior/4);
       u.local=f.ratio(f.net,u.gain,32);
       u.prob=g.ratio(g.t,u.base?1-prior:prior);
    }
 }
 void update(const Branch&e){
   if(!e.hit)return;
   auto&z=pending[e.id&511];assert(z.id==e.id);
   if(!z.valid)return;
   for(int b=0;b<NB;b++){
     auto&v=z.saved.w[b];
     meta[b][v.conf].learn(e.tk,v.base,z.saved.full);
     local[b][v.pc].learn(e.tk,v.base,z.saved.full);
   }
 }
};
struct Stats{
 int blocks=0,n=0,issued=0,wrong=0,work=0,ignored=0,reissued=0,chosen_wrong=0,fix=0,hurt=0,redirect=0;
 void dump(const char*name,int b,int r,int i){
   fprintf(stderr,"\nSLOT,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",name,b,r,i,blocks,n,issued,wrong,work,ignored,reissued,chosen_wrong,fix,hurt,redirect);
 }
 void score(Choice*v,int b,int rule,int total,int used){
   blocks++;n+=used;issued+=total;
   bool any=false;
   int start=0;
   while(start<total){
     unsigned chosen=0;
     if(rule==FULL)chosen=~0u;
     else if(rule!=LITE){
       int limit=rule==HEAD2||rule==REACH2||rule==ORACLE2?2:1;
       int first=-1,second=-1,raw_t=0;
       double x0=-100,x1=-100,survive=1;
       for(int i=start;i<total;i++){
         auto&m=v[i].w[b];double value=0;
         switch(rule){
           case HEAD:case HEAD2:value=-i;break;
           case FIRSTTAKEN:value=m.base;break;
           case WEAK:value=m.weak;break;
           case ERROR:value=m.err;break;
           case NET:value=m.gain;break;
           case PCNET:value=m.local;break;
           case REACH:case REACH2:case IDLE:value=survive*m.local;break;
           case ORACLE:case ORACLE2:value=(i<used&&m.base!=v[i].truth&&v[i].full==v[i].truth)?1:-1;break;
         }
         if(value>x0){x1=x0;second=first;x0=value;first=i;}
         else if(value>x1){x1=value;second=i;}
         survive*=1-m.prob;
         if(m.base&&++raw_t>=limit)break;
       }
       if(first>=0&&(rule!=IDLE||x0>0.005)&&(rule!=ORACLE&&rule!=ORACLE2||x0>0))chosen|=1u<<first;
       if(limit>1&&second>=0&&(rule!=ORACLE2||x1>0))chosen|=1u<<second;
     }
     for(int i=start;i<total;i++)if((chosen>>i)&1){work++;ignored+=i>=used;reissued+=start>0;}
     // A wrong taken prediction restarts the next sequential slot. All
     // other directions either continue or end the architectural packet.
     int resume=total;
     for(int i=start;i<used;i++){
        bool assign=(chosen>>i)&1,a=v[i].w[b].base,t=v[i].truth;
        bool y=assign?v[i].full:a;
        if(assign){fix+=a!=t&&y==t;hurt+=a==t&&y!=t;chosen_wrong+=a!=t;}
        wrong+=y!=t;any|=y!=t;
        if(y){if(!t)resume=i+1;break;}
     }
     start=resume;
   }
   redirect+=any;
 }
};
struct Trial{
 Calibration c;
 Stats score[NB][COUNT][5];Choice v[32];
 void close(int n,int used){
    if(!n)return;
    for(int b=0;b<NB;b++)for(int j=0;j<COUNT;j++)score[b][j][min(n,4)].score(v,b,j,n,used);
 }
 void dump(const char*name){
    for(int b=0;b<NB;b++)for(int j=0;j<COUNT;j++)for(int k=1;k<=4;k++)score[b][j][k].dump(name,b,j,k);
 }
};
}
