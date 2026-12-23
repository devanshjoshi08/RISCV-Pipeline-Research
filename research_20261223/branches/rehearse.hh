#pragma once
namespace replay {
inline int mode=0;
inline bool scoring=false,truth=false,capture=false,discard=false;
inline int updates=0,pos=0,writepos=0;
struct Row{
 int8_t*addr;
 int before;
};
struct Prior{
 int seq=0,epoch=0,score=0,threshold=0,key=0,n=0;
 bool sc=false,tsc=false,final=false;
 Row row[72];
};
inline Prior cache[2048],*ptr;
struct Counts{
 long n=0,misp=0,unsafe=0,ran=0,oldtrain=0,train=0,delta=0,pollution=0,scflip=0,tscflip=0,other=0;
 long same=0,quiet=0,proof=0,saved=0,late=0,wide=0,wideerr=0,loose=0,looseerr=0;
 long reads=0,changed=0,alt=0,write=0,stale=0,writealt=0,jobs=0,stalejob=0,stalequiet=0;
 void dump(const char*name){
   fprintf(stderr,"\nREHEARSE,%s,%d",name,mode);
   for(long v:{n,misp,unsafe,ran,oldtrain,train,delta,pollution,scflip,tscflip,other,same,quiet,proof,saved,late,wide,wideerr,loose,looseerr,reads,changed,alt,write,stale,writealt,jobs,stalejob,stalequiet})fprintf(stderr,",%ld",v);
   fprintf(stderr,"\n");
 }
} stat;
inline int key(){
  return (INDBIASLMAP)|((INDBIASALTTAGE)<<2)|((INDBIASBIM)<<10)|((INDBIASLMHCALT)<<16);
}
inline bool no_train(const Prior&t){
 return t.sc==truth&&abs(t.score)>=t.threshold;
}
inline bool fresh=false,same=false,safe=false;
inline bool start(int seq,bool look){
  capture=look;
  ptr=&cache[seq&2047];
  auto&t=*ptr;
  pos=0;writepos=0;discard=false;fresh=t.epoch==updates;same=t.key==key();safe=no_train(t);
  if(look){
     t.seq=seq;t.epoch=updates;t.key=key();
     return false;
  }
  assert(seq==t.seq);
  if(scoring){
    stat.n++;stat.misp+=t.final!=truth;stat.unsafe+=!safe;
    stat.same+=same;stat.quiet+=fresh;stat.proof+=fresh&&same&&safe;
  }
  switch(mode){
   case 0:break; // normal re-read
   case 1:discard=safe; break;
   case 2:discard=safe&&same&&fresh;break;
   case 3:discard=safe&&abs(t.score)>=2*t.threshold;break;
   case 4:discard=t.final==truth;break;
   case 5:discard=safe&&same;break;
   case 6:discard=t.sc==truth&&abs(t.score)>=t.threshold/2;break;
  }
  if(discard){
    ht::learnsc=false;predSC=t.sc;predTSC=t.tsc;pred_taken=t.final;
    return true;
  }
  return false;
}
inline bool stamp(int threshold){
 auto&t=*ptr;
 if(capture){
  t.n=pos;t.threshold=threshold;t.score=SUMSC;t.sc=predSC;t.tsc=predTSC;t.final=pred_taken;
 }else{
  assert(pos==t.n);
  bool train=predSC!=truth||abs(SUMSC)<threshold;
  bool flipped=predSC!=t.sc||predTSC!=t.tsc;
  if(fresh&&same)assert(!flipped&&SUMSC==t.score&&threshold==t.threshold&&pred_taken==t.final);
  if(scoring){
    stat.ran++;stat.oldtrain+=!safe;stat.train+=train;stat.delta+=safe&&train;
    stat.pollution+=!safe&&!train;stat.scflip+=predSC!=t.sc;stat.tscflip+=predTSC!=t.tsc;
    stat.other+=safe&&flipped;
    stat.saved+=safe&&!train&&!flipped;
    stat.late+=safe&&(train||flipped);
    bool wide=t.sc==truth&&abs(t.score)>=2*t.threshold;
    bool loose=t.sc==truth&&abs(t.score)>=t.threshold/2;
    stat.wide+=wide;stat.wideerr+=wide&&(train||flipped);
    stat.loose+=loose;stat.looseerr+=loose&&(train||flipped);
    if(train){
      bool diff=false;
      for(int k=0;k<t.n;k++)diff|=*t.row[k].addr!=t.row[k].before;
      stat.jobs++;stat.stalejob+=diff;stat.stalequiet+=fresh&&diff;
    }
  }
  updates+=train;
 }
 return pred_taken;
}
inline int8_t observe(int8_t&weight){
 auto&t=*ptr;
 int i=pos++;assert(i<72);
 if(capture)t.row[i]={&weight,weight};
 else{
    auto&old=t.row[i];
    if(scoring){stat.reads++;stat.alt+=old.addr!=&weight;stat.changed+=old.addr==&weight&&old.before!=weight;}
 }
 return weight;
}
inline void write(int8_t&weight){
 auto&old=ptr->row[writepos++];
 if(scoring){stat.write++;stat.writealt+=old.addr!=&weight;stat.stale+=old.addr==&weight&&old.before!=weight;}
}
}
