#pragma once
// Equal or smaller storage than the 128-row, 2-bit full-history sketch.
// 512 rows x 2-way MRU: 12 tag bits, 1 or 2 valid/direction bits, <=14 payload bits.
struct Slim {
 struct Row{int id=-1,mid=13;bool valid[2]{},last=false;u8 code[2][28]{};};
 Row set[256][2];u8 victim[256]{};
 void step(u64 pc,bool y,const unsigned*idx,const unsigned*tag){
   bool key=mode!=LASTPC;
   bool bracket=mode==BRACKET||mode==BRFIXED;
   bool dual=mode==PAIRED;
   bool require_flip=bracket||mode==LASTFLIP||mode==FIXED9;
   u64 p=hash_pc(pc),q=(idx[1]<<16)|tag[1];
   if(key)p^=(q>>2)^(q<<5)^(q>>13);
   int slot=p&255,id=(p>>8)&4095;
   int w=set[slot][0].id==id?0:set[slot][1].id==id?1:victim[slot];
   auto&e=set[slot][w];victim[slot]=1-w;if(e.id!=id){e={};e.id=id;}
   int source=dual?!y:0,dest=dual?y:0;
   bool use=e.valid[source]&&(!require_flip||e.last!=y);
   int best=key&&use;
   auto code=[&](int i,int width){
      int j=i-1;
      u32 x=rotl<u32>(idx[i],(j*7+3)%16+1)^rotl<u32>(tag[i],(j*5)%16);
      // Rotating all 32 bits before a full parity fold is redundant.
      if(width==1)x&=0xb52f5d97u;
      return fold(x,width);
   };
   if(mode==FIXED9){best=use?9:0;}
   else if(bracket){
      if(use){
         int matches=0;
         for(int i=e.mid-5;i<=e.mid+5;i+=5){
            if(e.code[source][i]!=code(i,3))break;
            matches++;best=i;
         }
         if(mode==BRACKET)e.mid=clamp(e.mid+2*matches-3,7,22);
      }
      for(int i=e.mid-5;i<=e.mid+5;i+=5)e.code[dest][i]=code(i,3);
   }else{
      int stride=mode==DENSE?2:4;
      for(int i=1+stride*int(key);i<N;i+=stride){
         u32 f=code(i,mode==DENSE||dual?1:2);
         use&=f==e.code[source][i];
         if(use)best=i;
         e.code[dest][i]=f;
      }
   }
   e.valid[dest]=true;e.last=y;
   deny=(1u<<(best+1))-2;
 }
};
inline Slim slim{};
