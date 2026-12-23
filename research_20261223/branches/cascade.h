#pragma once
// Correct-path-only opportunities after a prior BTB-hit direction miss.
// A committed FIFO updates signed predictors of the original predictor's
// error. The gate is passive, so the full reference trajectory is identical.
namespace cas{
constexpr int S=17,B=1<<16;
struct Counter{
 int8_t n[B]{};
 bool flip(int key)const{return n[key]>=3;}
 void update(int key,bool err){n[key]=clamp(n[key]+(err?1:-1),-8,7);}
};
struct Sample{
 int id=0,seed[S]{},active=0;bool pred=false;
};
struct Prior{
 u64 pc=0;int packet=-100,time=-99999,conf=0;bool label=false;
};
struct Row{
 int offered=0,wrong=0,unusual=0,fix[S]{},harm[S]{};
 unordered_map<u64,pair<int,int>> hindsight;
 void print(const char*name,int group){
    int best=0,regular=0;
    for(auto&[_,z]:hindsight){int n=max(0,z.first-z.second);best+=n;if(z.first+z.second>=8)regular+=n;}
    for(int i=0;i<S;i++)fprintf(stderr,"\nCAS,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",name,group,i,offered,wrong,unusual,fix[i],harm[i],best,regular);
 }
};
struct Cascade{
 static constexpr int G=5;
 Sample pending[512];vector<Counter> table=vector<Counter>(S);
 Row row[G];
 Prior prev{},last{};
 int now=0;u64 path=0;
 void update(const Branch&e){
   if(!e.hit)return;
   auto&a=pending[e.id&511];assert(a.id==e.id);
   for(int i=0;i<S;i++)if(a.active&(1<<i))table[i].update(a.seed[i],e.tk!=a.pred);
 }
 void observe(const Branch&e,bool pred,bool roi){
   if(!e.hit)return;
   auto&a=pending[e.id&511];a.id=e.id;a.pred=pred;
   int lag=now-last.time;
   bool same=e.packet==last.packet;
   int g=same?0:lag<=4?1:lag<=16?2:lag<=64?3:4;
   auto&v=row[g];
   int bucket=min(3,abs(SUMSC)/32);
   bool surprise=last.conf>=2;
   u64 pc=scramble(e.pc)^u64(pred),m=scramble(last.pc),p=scramble(prev.pc);
   u64 conf=TAGECONF+4*LongestMatchPred+8*(HitBank>0)+16*bucket;
   u64 age=lag<=4?lag:4+bit_width(unsigned(lag));
   u64 pair=pc^rotl(m,7)^(u64(last.label)<<60);
   u64 keys[S]={
     pc,pc^(conf<<4),pc^rotl(p,7)^(u64(prev.label)<<60),pc^rotl(path,13),
     pc^(g<<2),pc^(u64(g)<<3)^(conf<<8),pair,pair^age*4,
     pair^(u64(surprise)<<18),pair^(conf<<13),pc^(TAGECONF<<4)^(u64(last.label)<<13),
     pc,pc^rotl(p,7),pair,pair^(bucket<<8),
     (conf<<4)^(u64(pred)<<2)^(u64(surprise)<<1)^u64(last.label),pc^((path&15)<<2)};
   a.active=15;
   if(g<=3)a.active|=0x7f0|(1<<16);
   if(g==0)a.active|=0xf800;
   bool err=e.tk!=pred;
   for(int i=0;i<S;i++){
      int k=scramble(keys[i])&(B-1);a.seed[i]=k;
      if(roi&&(a.active&(1<<i))&&table[i].flip(k)){
         if(err)v.fix[i]++;else v.harm[i]++;
      }
   }
   if(roi){
      v.offered++;v.wrong+=err;v.unusual+=surprise&&err;
      auto&z=v.hindsight[pc];if(err)z.first++;else z.second++;
   }
   prev={e.pc,e.packet,now,bucket,e.tk};
   if(err)last=prev;
   now++;path=(path<<1)|e.tk;
 }
 void dump(const char*name){for(int i=0;i<G;i++)row[i].print(name,i);}
};
}
