#pragma once
// B11 controls: distinguish PC and label effects from direction/path
// repetition in the TAGE inputs. Do not count inactive lengths.
namespace enforce{
constexpr int G=13;
constexpr int representative[]={2,6,9,11,13,15,17,19,21,24,26,28,32};
constexpr int lengths[]={6,12,26,37,54,78,112,161,232,335,482,695,1444};
enum Mode{BASE,CANON,SAMEPC,DIFFPC,OPPPC,SAMEY,OVERLAP,DISJOINT,GHD,GHDP,SHIFT,SHIFT_PATH,SHIFT_OPP,SHIFT_SHORT,MAXMODE};
constexpr int highest=MAXMODE-1;
struct Snapshot{
 bool y=false;
 u64 pc=0,path=0;
 int pos=0;
 u32 value[G]{};
};
inline array<Snapshot,32> recent{};
inline u64 mask=0;
inline int mode=0,ordinal=0,tries=0,banned=0,selected=0,prior=0,affected=0;
inline int hits=0,replaced=0,trained=0;
inline bool measured=false;
inline int threshold(){return 32;}
inline void deny(int j){
 int i=representative[j];
 mask|=u64(1)<<i;if(i&1)mask|=u64(1)<<(i+1);
}
inline int longest(const array<uint8_t,4096>&gh,int a,int b,int limit){
   if(limit<=0)return 0;
   int i=0;while(i<limit&&gh[(a+i)&4095]==gh[(b+i)&4095])++i;return i;
}
inline void observe(u64 pc,bool dir,const int*index,const unsigned*tag,const bool*active,const array<uint8_t,4096>&gh,u64 path,int pos){
 measured=erng::stamp>=erng::start;mask=0;
 if(mode==BASE)return;
 Snapshot snap;snap.y=dir;snap.pc=pc;snap.path=path;snap.pos=pos;
 if(mode<GHD)for(int j=0;j<G;j++){
   int i=representative[j],o=(i-1)|1;
   assert(active[i]);
   u32 x=((u32(index[o])^u32(pc)^(u32(pc)>>(abs(11-o)+1)))&2047);
   u32 y=(tag[o]^u32(pc))&((1u<<(o>=13?14:10))-1);
   snap.value[j]=(x<<16)|y;
 }
 int best=0;
 for(int k=1;k<=min(mode==SHIFT_SHORT?8:32,ordinal);k++){
   auto&p=recent[(ordinal-k)&31];
   bool same=p.pc==pc;
   int lag=p.pos-pos;assert(lag>0);
   if((mode==SAMEPC&&!same)||(mode==DIFFPC&&same)||(mode==OPPPC&&(!same||p.y==dir))||(mode==SAMEY&&(!same||p.y!=dir)))continue;
   if(mode<GHD){
      for(int j=0;j<G;j++)if(p.value[j]==snap.value[j]){
         if(mode==OVERLAP&&lag>=lengths[j])continue;
         if(mode==DISJOINT&&lag<lengths[j])continue;
         deny(j);
      }
   }else{
      if(mode==SHIFT_OPP&&p.y==dir)continue;
      if(mode>=SHIFT&&lag>128)continue;
      int length=longest(gh,pos,p.pos,min(mode>=SHIFT?112:1444,4096-lag));
      if((mode==GHDP||mode==SHIFT_PATH||mode==SHIFT_SHORT)&&path!=p.path)length=min(length,countr_zero(path^p.path));
      best=max(best,length);
   }
 }
 if(mode>=GHD)for(int j=0;j<G;j++)if(lengths[j]<=best)deny(j);
 recent[ordinal++&31]=snap;
}
inline void enter(){if(measured){tries++;affected+=mask!=0;}}
inline bool allow(int i){
 bool avoid=(mask>>i)&1;
 if(measured)banned+=avoid;
 return !avoid;
}
inline void placed(int i){
 if(measured){selected++;prior+=i;}
}
}
