#pragma once
namespace ht{
inline bool global=true,local=true,learnsc=true,learnglobal=true;
inline int parts=255;
inline int route=0; // 0 native, 1 no SC veto, 2 force veto, 3 raw TAGE
inline bool nosc=false,decouple_u=false,roi=false;
inline int seed=-1,id,placed_bank;
inline unsigned number(int site,int lane){
 return unsigned(scramble((u64(seed)<<44)^(u64(id)<<10)^(site<<6)^lane))&0x7fffffff;
}
struct Counts{
 int train=0,wrong_longest=0,wrong_tsc=0,accepted=0,writes=0,resets=0;
 void print(){fprintf(stderr,",%d,%d,%d,%d,%d,%d",train,wrong_longest,wrong_tsc,accepted,writes,resets);}
};
inline Counts hit,target,hidden;
inline Counts *stats;
inline bool allow(bool eligible,bool wrong_tsc,bool wrong_tage){
 if(roi){stats->train++;stats->wrong_longest+=eligible;stats->wrong_tsc+=eligible&&wrong_tsc;}
 return route==0?wrong_tsc:route==1?true:route==2?false:wrong_tage;
}
inline void print(const char*name,int mode,int packed){
 fprintf(stderr,"\nROUTE,%s,%d,%d,%d",name,mode,packed,seed);
 hit.print();target.print();hidden.print();fprintf(stderr,"\n");
}
}
