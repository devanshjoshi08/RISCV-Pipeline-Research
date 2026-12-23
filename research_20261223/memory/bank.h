// One configurable bank permutation per L1 set. Physical line size 64 bytes.
// For mode 0, bank = word xor rotation[set].
// For mode d>0, pairs of physical banks j and j xor d can be swapped independently.
#pragma once
#include "qsample.h"
#include <bit>
struct RowAddress {
  int set=0,logical=0;
  bool valid=false;
  RowAddress()=default;
  RowAddress(u64 ea,int width):set((ea>>6)&63),valid(width<=16&&(ea>>6)==((ea+width-1)>>6)){
    if(valid){
      int begin=(ea>>3)&7,len=int(((ea+width-1)>>3)-(ea>>3))+1;
      logical=((1<<len)-1)<<begin;
    }
  }
};
struct BankMap {
   struct Row{int rotation=0,score[8]{};};
   int mode,threshold;
   Row table[64]{};
   unsigned state;
   int blocked=0,moving=0;
   static inline int perm[256][8]{};
   static void init(){
     for(int m=0;m<256;m++)for(int d=0;d<8;d++){
       int p=0;
       for(int j=0;j<8;j++)if(m&(1<<j))p|=1<<(j^d);
       perm[m][d]=p;
     }
   }
   BankMap(int m,int t,int seed=1234567):mode(m),threshold(t),state(seed){}
   int index(RowAddress a)const{
      int rotation=table[a.set].rotation;
      if(!mode)return perm[a.logical][rotation];
      return (a.logical&~rotation)|perm[a.logical&rotation][mode];
   }
   // Ask at most one symmetric training question for each multi-load bundle.
   // If a move launches this cycle its banks are protected in subsequent cycles.
   int train(const RowAddress* x,int n,int when,int duration){
      if(n<2||threshold==0)return 0;
      state=state*1664525u+1013904223u;
      int first=static_cast<int>((static_cast<u64>(state)*n)>>32);
      int second=(first+1+(n==3&&((state>>8)&1)))%n;
      RowAddress a=x[first],b=x[second];
      if(!a.valid||!b.valid||a.set==b.set)return 0;
      Row& r=table[a.set];
      int A=index(a),B=index(b),swap=0;
      bool free=when>=blocked;
      if(!mode){
         // Update each candidate on differences in binary overlap.
         int base=!!(A&B),best=r.rotation;
         for(int d=0;d<8;d++){
             int other=!!(perm[a.logical][d]&B);
             r.score[d]=clamp(r.score[d]+base-other,-threshold/2,threshold);
             if(r.score[d]>r.score[best])best=d;
         }
         if(free && r.score[best]==threshold){
            r={};r.rotation=best;swap=255;
         }
      }else{
         // A pair with exactly one word from each access has two possible outcomes.
         int m=A;
         while(m){
            int lane=__builtin_ctz(m),j=min(lane,lane^mode);
            int pair=(1<<lane)|(1<<(lane^mode));m&=~pair;
            if(!has_single_bit(unsigned(A&pair))||!has_single_bit(unsigned(B&pair)))continue;
            r.score[j]=clamp(r.score[j]+((A&B&pair)?1:-1),-threshold/2,threshold);
            if(free && r.score[j]==threshold){
              r.rotation^=pair;r.score[j]=0;swap|=pair;
            }
         }
      }
      if(swap){moving=swap;blocked=when+duration+1;}
      return swap;
   }
};
