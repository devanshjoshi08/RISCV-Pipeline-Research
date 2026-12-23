#pragma once
// B11 compressed trial. Index and tag fingerprints from all active TAGE
// lengths are updated with labels in serial order, after decision. The parent
// control observes the same timing and calls, without modifying allocation.
namespace enforce{
constexpr int groups=14;
constexpr int representative[]={2,6,9,11,13,15,17,19,21,24,26,28,32,36};
constexpr int width=5;
constexpr int highest=12;
enum Mode{BASE,EXACT,SAME,BEYOND,FAST,COMPACT,HOT,HOT2,TINY,WEAK,ALIGNED,HALF,RAND};
struct Snapshot{
 int time=-1;
 u32 values[groups]{};
};
struct Site{
 Snapshot history[2][4];
 int tag=-1;
};
struct Set{Site row[2];u8 victim=0;};
inline unordered_map<u64,Site> recent;
inline array<Set,128> storage;
inline u64 mask=0;
inline int mode=0,ordinal=0,tries=0,banned=0,selected=0,prior=0,affected=0;
inline int hits=0,replaced=0,trained=0,last=0;
inline bool measured=false;
inline unsigned fingerprint(unsigned x,int bits){
  unsigned y=0;for(int i=0;i<32;i+=bits)y^=x>>i;
  return y&((1u<<bits)-1);
}
inline Site* lookup(u64 pc,bool mistake,bool weak){
  if(mode<=BEYOND)return &recent[pc];
  u64 h=scramble(pc);
  int capacity=mode==TINY?64:mode==HALF?256:128;
  auto&set=storage[h&(capacity/2-1)];
  int tag=(h>>8)&1023;
  for(int w=0;w<2;w++)if(set.row[w].tag==tag){
    set.victim=1-w;hits+=measured;return &set.row[w];
  }
  if(mode!=FAST&&mode!=COMPACT&&!mistake&&(mode!=WEAK||!weak))return nullptr;
  auto&entry=set.row[set.victim];set.victim^=1;
  replaced+=measured&&entry.tag>=0;
  entry={};entry.tag=tag;return &entry;
}
inline void observe(u64 pc,bool dir,const int*index,const unsigned*tag,const bool*active,bool mistake,bool weak){
 ++ordinal;
 measured=erng::stamp>=erng::start;
 mask=0;last=0;
 if(!mode)return;
 if(mode==RAND){
   for(int i=1;i<=36;i++)if(active[i]&&(scramble((u64(erng::stamp)<<8)+i+0xbb1d82e751ULL)&7)==0)mask|=u64(1)<<i;
   return;
 }
 auto*ref=lookup(pc,mistake,weak);
 if(!ref)return;
 trained+=measured;
 auto&prior_y=ref->history[dir];auto&prior_not=ref->history[!dir];
 Snapshot snap;
 snap.time=ordinal;
 bool compress=mode>=COMPACT;
 for(int j=0;j<groups;j++){
   int i=representative[j];
   assert(active[i]&&index[i]>=0&&index[i]<65536&&tag[i]<65536);
   u32 exact=(u32(index[i])<<16)|tag[i];
   snap.values[j]=compress?fingerprint(exact,j?width:7):exact;
 }
 int depth=mode==HOT2||mode==HALF?2:4;
 for(int k=0;k<depth;k++){
   auto&p=(mode==SAME?prior_y:prior_not)[k];
   if(p.time<0)break;
   if(mode==BEYOND&&ordinal-p.time<=32)continue;
   bool prev=true;
   for(int j=0;j<groups;j++){
      int i=representative[j];
      bool match=p.values[j]==snap.values[j];
      if(match&&(!compress||prev||mode==ALIGNED)){
         mask|=u64(1)<<i;
         if(i&1)mask|=u64(1)<<(i+1);
      }
      prev=match;
   }
 }
 for(int k=depth-1;k>0;k--)prior_y[k]=prior_y[k-1];
 prior_y[0]=snap;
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
