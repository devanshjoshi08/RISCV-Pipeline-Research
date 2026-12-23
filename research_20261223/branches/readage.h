#pragma once
namespace age {
struct Four{
 int a,b,c,d,t;
 int sum()const{return a+b+c+d;}
};
struct State{
 int8_t lm[4],alt[128],bim[64],conf[512];u64 pc;
 int p[1<<LOGSIZEUPS],s[1<<LOGSIZEUPS],q;
 void copy(u64 id){
    pc=id;
    memcpy(lm,BiasLMAP,sizeof(lm));memcpy(alt,BiasAlt,sizeof(alt));memcpy(bim,BiasBIM,sizeof(bim));memcpy(conf,BiasLMHCALT,sizeof(conf));
    memcpy(p,Pupdatethreshold,sizeof(p));memcpy(s,Supdatethreshold,sizeof(s));q=updatethreshold;
 }
 Four sample(u64 PCBR){
    return {incval(lm[INDBIASLMAP]),incval(alt[INDBIASALTTAGE]),incval(bim[INDBIASBIM]),incval(conf[INDBIASLMHCALT]),(p[INDUPDS]+s[INDUPDS0]+q)/2};
 }
};
struct Stats{
 int n=0,err=0,blocked=0,fix=0,harm=0,samefix=0,sameharm=0;
 void test(const Branch&e,bool pred,int score,int cut,bool same){
   bool next=TAGECONF!=3||abs(score)>=cut?score>=0:LongestMatchPred;
   n++;err+=pred!=e.tk;blocked+=score!=SUMSC;
   if(next!=pred){
      if(e.tk==next){fix++;samefix+=same;}
      else{harm++;sameharm+=same;}
   }
 }
 void show(const char*name,int k,int j,int recent){
   fprintf(stderr,"\nAGE,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",name,k,j,recent,n,err,blocked,fix,harm,samefix,sameharm);
 }
};
struct Monitor{
 State bank[64]{};Stats stats[7][10][2]{};
 int now=0,seq=0,recent=-999;
 void update(const Branch&e){if(e.hit)bank[now++&63].copy(e.pc);}
 void observe(const Branch&e,bool pred,bool roi){
    if(!e.hit)return;
    int scope=seq-recent<=4;
    if(pred!=e.tk)recent=seq;
    seq++;
    if(!roi)return;
    u64 PCBR=e.pc>>2;
    Four a={incval(BiasLMAP[INDBIASLMAP]),incval(BiasAlt[INDBIASALTTAGE]),incval(BiasBIM[INDBIASBIM]),incval(BiasLMHCALT[INDBIASLMHCALT]),(Pupdatethreshold[INDUPDS]+Supdatethreshold[INDUPDS0]+updatethreshold)/2};
    assert(pred==((TAGECONF!=3||abs(SUMSC)>=a.t)?SUMSC>=0:LongestMatchPred));
    for(int i=0;i<7;i++){
       int k=1<<i;auto&o=bank[(now-k)&63];Four b=o.sample(PCBR);int z=b.sum()-a.sum();
       auto eval=[&](int j,int d,int cut){stats[i][j][scope].test(e,pred,SUMSC+d,cut,o.pc==e.pc);};
       eval(0,z,a.t);eval(1,b.a-a.a,a.t);eval(2,b.b-a.b,a.t);
       eval(3,b.c-a.c,a.t);eval(4,b.d-a.d,a.t);eval(5,z-(b.a-a.a),a.t);
       eval(6,0,b.t);eval(7,z,b.t);
       eval(8,-a.sum(),a.t);eval(9,-a.sum()/2,a.t);
    }
 }
 void dump(const char*name){for(int i=0;i<7;i++)for(int j=0;j<10;j++)for(int s=0;s<2;s++)stats[i][j][s].show(name,1<<i,j,s);}
};
}
