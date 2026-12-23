#pragma once
namespace gate {
enum Mode{BASE,EXACT,RECENT,SAME,SMALL,DEEP,EVERY,RAW,PRE,KEY3,PC3,SAME3,KEY2,STREAM,ENDOK,PREF4,PREF1,CTX1,CTX128,KEY3L,FLIP3,PRIOR3,KEY1,TWICE,SUCC,DUAL,ROW64,ROWANY,ROWSAME,ROWIND,ROWLONG,ROWSHORT,ROWMID,ROWPC,SPARSE,SPARSEPC,LAST2,LASTFLIP,LASTPC,DENSE,PAIRED,BRACKET,BRFIXED,FIXED9,MAXMODE};
constexpr int N=28;
struct Snapshot{
 int time=-1;u32 key[N+1]{};
};
struct Site{
 int tag=-1;Snapshot context[2][4];
};
struct Set{Site row[2]{};int victim=0;};
inline array<Set,32> small;
inline unordered_map<u64,Site> all;
inline Snapshot anonymous[32];
inline int ordinal=0,attempts=0,blocked=0,written=0,idxsum=0,coverage=0,warm=0;
inline int retries=0;
inline int mode=0,seed=-1,placed_bank=0;
inline u32 deny=0;
inline u64 marker=0;
inline bool scored=false;
inline array<u64,16> seen{};
inline void start(u64 n,bool active){marker=n;scored=active;if(seed>=0)seen.fill(0);}
inline u32 number(int site,int lane){
 assert(site>=0&&site<16&&lane>=0&&lane<64);
 if(seen[site]&(u64(1)<<lane))retries++;
 seen[site]|=u64(1)<<lane;
 return u32(scramble(scramble(101731+seed)^((marker<<12)|(site<<6)|lane)));
}
inline Site& row(u64 pc){
 if(mode!=SMALL)return all[pc];
 u64 folded=scramble(pc);
 auto&set=small[folded&31];int t=(folded>>5)&1023;
 for(int j=0;j<2;j++)if(set.row[j].tag==t){set.victim=1-j;return set.row[j];}
 auto&r=set.row[set.victim];r={};r.tag=t;set.victim^=1;return r;
}
inline unsigned fold(u32 x,int bits){
 unsigned y=0;for(int i=0;i<32;i+=bits)y^=x>>i;return y&((1u<<bits)-1);
}
// Port of witness/sketch.hpp modes 9,19,20. One entry per direction,
// expanded bytes in the simulator since 27*3 > 64. Never veto group 28.
struct ShortEntry{int tag=-1;bool valid[2]{};u8 mark[2][N]{};};
inline ShortEntry bank[256][2];
inline ShortEntry previous[64][2];
inline u8 victim[256]{};
struct WideEntry{int tag=-1;Snapshot vector[2];};
inline WideEntry full[64][2];
inline unordered_map<u64,unordered_map<u32,WideEntry>> long_rows;
inline u64 hash_pc(u64 x){
 u64 t=x^(x>>21)^(x>>42)^(x>>63);t^=t>>11;t^=t>>6;return t;
}
inline void prefix(u64 pc,bool y,const unsigned*idx,const unsigned*tag){
 bool key=mode!=PC3&&mode!=SPARSEPC;
 bool sparse=mode==SPARSE||mode==SPARSEPC;
 int width=mode==KEY1?1:(mode==KEY2||mode==TWICE?2:3);
 int logsets=mode==KEY3L?8:sparse?7:6;
 if(mode==PRIOR3)y=false;
 u64 h=hash_pc(pc);
 if(key){u64 q=(idx[1]<<16)|tag[1];h^=(q>>2)^(q<<5)^(q>>13);}
 int set=h&((1<<logsets)-1),id=(h>>logsets)&4095;
 int way=bank[set][0].tag==id?0:bank[set][1].tag==id?1:victim[set];
 auto&s=bank[set][way];if(s.tag!=id){s={};s.tag=id;if(mode==TWICE)previous[set][way]={};}victim[set]=way^1;
 int seek=(mode==SAME3||mode==PRIOR3)?y:!y;bool same=s.valid[seek];
 bool extra=mode==TWICE&&previous[set][way].valid[seek];
 if(key&&same)deny|=1u<<1;
 for(int i=1+int(key)*(sparse?4:1);i<N;i+=sparse?4:1){
    int j=i-1;
    int f=fold(rotl<u32>(idx[i],(j*7+3)%16+1)^rotl<u32>(tag[i],(j*5)%16),width);
    same&=f==s.mark[seek][i];
    if(mode==TWICE){
      auto&p=previous[set][way];extra&=f==p.mark[seek][i];p.mark[y][i]=s.mark[y][i];
    }
    if(same||extra)deny|=sparse?((1u<<(i+1))-2):(1u<<i);
    s.mark[y][i]=f;
 }
 if(mode==TWICE)previous[set][way].valid[y]=s.valid[y];
 if(mode==FLIP3)s.valid[!y]=false;
 if(mode==SUCC)deny|=(deny<<1)&((1u<<N)-1);
 s.valid[y]=true;
}
// Separate unlimited exact-context depth-one from a partial-key bounded row.
inline void wide_prefix(u64 pc,bool y,const Snapshot&s){
 WideEntry*row=nullptr;
 if(mode==CTX1)row=&long_rows[pc][s.key[1]];
 else{
   u64 q=s.key[1],h=hash_pc(pc)^(q>>2)^(q<<5)^(q>>13);
   int set=h&63,id=(h>>6)&4095;
   int way=full[set][0].tag==id?0:full[set][1].tag==id?1:victim[set];
   row=&full[set][way];if(row->tag!=id){*row={};row->tag=id;}
   victim[set]=way^1;
 }
 auto&z=row->vector[!y];
 if(z.time>=0){
   deny|=1u<<1;
   for(int i=2;i<N&&z.key[i]==s.key[i];i++)deny|=1u<<i;
 }
 row->vector[y]=s;
}
#include "ng_bloom.h"
#include "ng_narrow.h"
inline void observe(u64 n,u64 pc,bool y,const unsigned*idx,const unsigned*tag,const int*lengths,const uint8_t*gh,int pos){
 assert(n==marker);ordinal++;deny=0;
 if(mode==BASE||mode==DEEP)return;
 if(mode>=LAST2){slim.step(pc,y,idx,tag);return;}
 if(mode>=DUAL&&mode<=ROWPC){nested.step(pc,y,idx,tag);return;}
 if((mode>=KEY3&&mode<=KEY2)||mode>=KEY3L){prefix(pc,y,idx,tag);return;}
 if(mode==EVERY||mode==STREAM){
   int best=0;
   const int stride=mode==STREAM?5:1,cap=mode==STREAM?560:112,upper=mode==STREAM?160:64;
   for(int k=stride;k<=upper;k+=stride){int j=0;while(j<cap&&gh[(pos+j)&8191]==gh[(pos+k+j)&8191])j++;best=max(best,j);}
   for(int i=1;i<=N;i++)if(lengths[i]<=best)deny|=1u<<i;
   return;
 }
 Snapshot s;s.time=ordinal;
 for(int i=1;i<=N;i++){
   assert(idx[i]<65536&&tag[i]<(1u<<14));
   u32 x=(idx[i]<<16)|tag[i];s.key[i]=mode==SMALL?fold(x,i==1?7:5):x;
 }
 if(mode==CTX1||mode==CTX128){wide_prefix(pc,y,s);return;}
 if(mode==RAW){
   for(int k=0;k<32;k++)if(anonymous[k].time>0)for(int i=1;i<=N;i++)if(anonymous[k].key[i]==s.key[i])deny|=1u<<i;
   anonymous[ordinal&31]=s;return;
 }
 auto&owner=row(pc);int other=mode==SAME?y:!y;
 for(int k=0;k<4;k++){
   auto&p=owner.context[other][k];
   if((mode==PREF1&&k>0)||p.time<0||(mode==RECENT&&ordinal-p.time>32))break;
   bool prev=true;
   for(int i=1;i<=N;i++){
      bool match=s.key[i]==p.key[i];
      if((mode==PREF4||mode==PREF1)&&!match)break;
      if(match&&(mode!=SMALL||prev))deny|=1u<<i;
      prev=match;
   }
 }
 if(mode==ENDOK||mode==PREF4||mode==PREF1)deny&=~(1u<<N);
 auto&a=owner.context[y];for(int j=3;j>0;j--)a[j]=a[j-1];a[0]=s;
}
inline void enter(){if(scored){attempts++;coverage+=bool(deny);}}
inline bool reject(int i){
 bool test=(deny>>i)&1;
 if(scored)blocked+=test;
 return test;
}
inline void placed(int i){placed_bank=i;if(scored){written++;idxsum+=i;}}
}
