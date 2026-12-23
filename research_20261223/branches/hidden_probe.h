#pragma once
// Included from the generated translation unit in namespace hid after Branch.
// Called only at recovery before recording the current missed target.
// Directly index the real skewed TAGE table with at most two selected lengths.
namespace rec {
struct Choice {
 int bank; // >0 fixed, -1 static hash of PC over the first 4
 int ways; // 1 direct or 2 skewed
 int policy; // 0 no BIM, 1 gate on BIM negative, 2 train BIM but ignore its direction
 int u,ctr;
 int second; // 0 if only one table is probed
 int sample; // N>0 invokes full TAGE replay at 1 in 2^N
};
#include "choices.h"
struct Probe{
 int id=-1;
 // Numbers below count measurement only.
 struct Stats {int n=0,bim=0,bimneg=0,banks=0,ways=0,matches=0,changed=0,attempt=0,install=0,busy=0,full=0,reads=0;} z,dummy;
 bool run(const Branch&e,bool roi){
   if(id<0||e.hit||!e.tk)return false;
   assert(e.type==COND);
   auto q=choice[id];auto&c=roi?z:dummy;c.n++;
   if(q.sample&&!(scramble(e.id)&((1u<<q.sample)-1))){c.full++;c.banks+=NHIST;c.ways+=NHIST*ASSOC;c.reads++;return false;}
   u64 pc=e.pc>>2;
   bool train=true;
   if(q.policy){
     BI=ht::slot_bias>=0?e.slot<<HYSTSHIFT:pc&((1u<<LOGB)-1);bool positive=bp.getbim();c.bimneg+=!positive;
     if(q.policy==6)btable[BI].pred=1;
     else if(q.policy>=3&&!positive){
       btable[BI].pred=1;btable[BI>>HYSTSHIFT].hyst=q.policy==3?0:q.policy==4?1:3;
     }else bp.baseupdate(true);
     c.bim++;c.reads++;
     train=!positive||q.policy==2;
   }
   if(!q.bank)return true;
   auto&h=bp.active_hist;int start=(pc^(pc>>4)^(h.phist&((1u<<m[1])-1)))%NBANK;
   int bank=q.bank<0?1+((pc^(pc>>4)^(pc>>9))&3):q.bank;
   bool seeded=false;
   for(int i:{bank,q.second}){
     if(!i)continue;
     if(q.second&&seeded)break;
     auto tag=bp.gtag(pc,i,h.phist,h.ch_t[0],h.ch_t[1]);
     int row=(bp.gindex(pc,i,h.phist,h.ch_i)+(((start+i)%NBANK)<<LOGG))*ASSOC;
     int rows[]={row,(row^((tag&255)<<1))+1};
     // Detached software assertion every 1024th dynamic control, disabled by
     // default. Only for validating the row formulas against upstream code.
#ifdef CHECK_PROBE
     if(!(e.id&1023)){
       bp.Tagepred(pc,h);
       assert(tag==GTAG[i]&&rows[0]==GGI[0][i]&&rows[1]==GGI[1][i]+1);
     }
#endif
     int first=(tag^pc^(pc>>6))&1;
     c.banks++;c.ways+=q.ways;
     int match=-1,victim=-1;
     for(int k=0;k<q.ways;k++){
       int j=(first+k)&1;
       auto&line=gtable[i][rows[j]];
       if(line.tag==tag)match=match<0?j:min(match,j);
       if(!line.u&&victim<0)victim=j;
     }
     if(match>=0){
       auto&line=gtable[i][rows[match]];c.matches++;c.changed+=line.ctr==-1;
       bp.ctrupdate(line.ctr,true,CWIDTH);
       continue;
     }
     if(train){
       c.attempt++;
       if(victim<0){c.busy++;continue;}
       auto&line=gtable[i][rows[victim]];line.tag=tag;line.u=q.u;line.ctr=q.ctr;
       c.install++;seeded=true;
     }
   }
   return true;
 }
 void dump(const char*name,int label){
   auto&c=z;
   fprintf(stderr,"\nREC,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",name,label,c.n,c.bim,c.bimneg,c.banks,c.ways,c.matches,c.changed,c.attempt,c.install,c.busy,c.full,c.reads);
 }
};
}
