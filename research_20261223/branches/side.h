#pragma once
// Equal-ish storage screen. 64 total rows replace one 2048x18 bank, or
// 128 rows replace two. Each stores for each polarity 4 signatures of
// 7+12*5=67 bits, a 10-bit PC tag, 2 three-bit valid counts, 1/2 MRU bit.
// Always leave H3000 eligible. Physical SRAM and update path not costed.
namespace enforce{
constexpr int G=13;
constexpr int representative[]={2,6,9,11,13,15,17,19,21,24,26,28,32};
constexpr int lengths[]={6,12,26,37,54,78,112,161,232,335,482,695,1444};
enum Mode{BASE,SMALL,LARGE,ANONOPP,ANONANY,RAW,SAME,DEPTH50,DEPTH75,RAND25,ANONPC,PERIOD,WRITEONLY,SHAM,PENALTY,WEAKEN,LAST};
constexpr int highest=LAST-1;
struct Snapshot{
 bool y=false;
 u32 value[G]{};
};
struct Site{Snapshot h[2][4]{};int tag=-1,n[2]{};};
struct Set{Site row[2];int victim=0;};
inline array<Set,64> store;
inline array<Snapshot,32> recent{};
inline __uint128_t gh=0;
inline u64 mask=0;
inline int mode=0,ordinal=0,tries=0,banned=0,selected=0,prior=0,affected=0;
inline int hits=0,replaced=0,trained=0;
inline bool measured=false;
inline int threshold(){return mode==DEPTH50?64:mode==DEPTH75?96:32;}
inline unsigned fingerprint(unsigned x,int bits){
  unsigned y=0;for(int i=0;i<32;i+=bits)y^=x>>i;
  return y&((1u<<bits)-1);
}
inline Site& lookup(u64 pc){
  u64 h=scramble(pc);
  auto&set=store[h&(mode==SMALL?31:63)];
  int tag=(h>>8)&1023;
  for(int w=0;w<2;w++)if(set.row[w].tag==tag){
    set.victim=1-w;hits+=measured;return set.row[w];
  }
  auto&entry=set.row[set.victim];set.victim^=1;
  replaced+=measured&&entry.tag>=0;
  entry={};entry.tag=tag;return entry;
}
inline void deny(int j){
 int i=representative[j];
 mask|=u64(1)<<i;if(i&1)mask|=u64(1)<<(i+1);
}
inline void observe(u64 pc,bool dir,const int*index,const unsigned*tag,const bool*active,bool mistake,bool weak){
 measured=erng::stamp>=erng::start;mask=0;
 if(mode==BASE||mode==DEPTH50||mode==DEPTH75)return;
 if(mode==RAND25){
   for(int i=1;i<=36;i++)if(active[i]&&(scramble((u64(erng::stamp)<<8)+i+0xbb1d82e751ULL)&3)==0)mask|=u64(1)<<i;
   return;
 }
 if(mode==RAW||mode==PERIOD){
   int best=0;
   for(int k=1;k<=min(ordinal,32);k++){
     if(mode==RAW&&bool((gh>>(k-1))&1)==dir)continue;
     int c=countr_zero(u64((gh>>k)^gh));best=max(best,2*c);
   }
   for(int j=0;j<G;j++)if(lengths[j]<=best)deny(j);
   gh=gh*2+dir;ordinal++;return;
 }
 Snapshot snap;snap.y=dir;
 bool compact=mode==LARGE||mode==SMALL||mode==SAME||mode>=WRITEONLY;
 for(int j=0;j<G;j++){
   int i=representative[j];assert(active[i]&&index[i]>=0&&index[i]<65536&&tag[i]<65536);
   u32 exact=(u32(index[i])<<16)|tag[i];
   if(compact)snap.value[j]=fingerprint(exact,j?5:7);
   else if(mode==ANONPC)snap.value[j]=exact;
   else{
     // Remove the PC's additive XOR contribution. Inactive odd banks
     // retain their raw 11-bit data even when only the even bank participates.
     int o=(i-1)|1;u32 x=((u32(index[o])^u32(pc)^(u32(pc)>>(abs(11-o)+1)))&2047);
     u32 y=(tag[o]^u32(pc))&((1u<<(o>=13?14:10))-1);
     snap.value[j]=(x<<16)|y;
   }
 }
 if(!compact){
   for(int k=1;k<=min(32,ordinal);k++){
     auto&p=recent[(ordinal-k)&31];if(mode!=ANONANY&&p.y==dir)continue;
     for(int j=0;j<G;j++)if(p.value[j]==snap.value[j])deny(j);
   }
   recent[ordinal++&31]=snap;return;
 }
 auto&site=lookup(pc);trained+=measured;
 int y=mode==SAME?dir:!dir;
 for(int k=0;k<site.n[y];k++){
   auto&p=site.h[y][k];bool prev=true;
   for(int j=0;j<G;j++){
      bool match=p.value[j]==snap.value[j];
      if(match&&prev)deny(j);
      prev=match;
   }
 }
 auto&prior_y=site.h[dir];for(int k=3;k>0;k--)prior_y[k]=prior_y[k-1];
 prior_y[0]=snap;site.n[dir]=min(4,site.n[dir]+1);
}
inline void enter(){if(measured){tries++;affected+=mask!=0;}}
inline int skipped_write=0,skipped_penalty=0,skipped_weaken=0,resets=0;
inline bool allow(int i,int u,int ctr){
 bool avoid=(mask>>i)&1;
 bool penalty=u!=0;
 bool weaken=!penalty&&abs(2*ctr+1)>3;
 bool can_write=!penalty&&!weaken;
 if(mode==WRITEONLY)avoid=avoid&&can_write;
 if(mode==SHAM)avoid=avoid&&!can_write;
 if(mode==PENALTY)avoid=avoid&&penalty;
 if(mode==WEAKEN)avoid=avoid&&weaken;
 if(measured&&avoid){skipped_write+=can_write;skipped_penalty+=penalty;skipped_weaken+=weaken;}
 if(measured)banned+=avoid;
 return !avoid;
}
inline void placed(int i){
 if(measured){selected++;prior+=i;}
}
}
