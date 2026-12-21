// Read only the settled previous cycle. The selector registers the winning redirect.
#include "VTop_Top.h"
#include "VTop_SoC.h"
#include "VTop_Core.h"
#include <cstdlib>
#include <cstdio>
#define REQUIRE(b) do { if (!(b)) {fprintf(stderr,"check failed line %d %s\n",__LINE__,#b); std::abort();} } while(0)
template<class T> static unsigned field(const T& data,int lo,int width){
 unsigned long long word=data[lo/32];
 if((lo%32)+width>32)word|=(unsigned long long)data[lo/32+1]<<32;
 return (word>>(lo%32))&((1ULL<<width)-1);
}
struct Sample{
 unsigned valid,seq,spc,claim,byte,queued,stall,nack,admit,dual,prior,lpc,span,ready,rival;
};
static Sample sample;
static unsigned pc(VTop_Core* c,unsigned seq){
 return 2*field(c->__PVT__tc_sq[seq],47,31);
}
static void snapshot(VTop_Core* c){
 sample={};
 auto& offer=c->__Vcellout__lb__OUT_branch;
 if(!field(offer,0,1))return;
 REQUIRE(field(offer,71,3)==5 && !field(offer,68,1)); // RV32IM, no SC
 sample.seq=field(offer,21,7);
 sample.spc=pc(c,sample.seq);
 sample.prior=field(c->branch,0,1);
 sample.rival=field(c->__PVT__bsel__DOT__intPortBranch,0,1);
 for(int a=0;a<2;a++){
   auto& u=c->__PVT__AGU_uop[a];
   if(!field(u,0,1)||!field(u,42,1)||!c->__PVT__lb__DOT__storeIsConflict[a])continue;
   if(field(u,25,7)!=sample.seq){sample.dual++; continue;}
   REQUIRE(!field(u,40,2) && ++sample.valid==1);
   unsigned addr=field(u,50,32),size=field(u,43,2);
   REQUIRE(addr==c->__PVT__lb__DOT__wAddrToMatch[a] && size<3 && !(addr&((1<<size)-1)));
   auto mask=c->__PVT__lb__DOT__isBefore[a];
   for(unsigned j=0;j<16;j++){
     auto ent=c->__PVT__lb__DOT__entries[j];
     if((ent&5)!=5||!(mask&(1<<j)))continue;
     unsigned laddr=ent>>7,lsize=(ent>>39)&3,lseq=(ent>>48)&127;
     REQUIRE((((addr^laddr)>>2)==0)==bool((c->__PVT__lb__DOT__wAddrMatch[a]>>j)&1));
     if((addr^laddr)>>2)continue;
     REQUIRE(lsize<3 && !(laddr&((1<<lsize)-1)));
     auto diff=addr^laddr;
     bool rtl=size==2||(size==1&&(lsize==2||!(diff&2)))||(size==0&&(lsize>0||diff==0));
     bool exact=(((1u<<(1u<<size))-1)<<(addr&3)) & (((1u<<(1u<<lsize))-1)<<(laddr&3));
     REQUIRE(rtl||!exact);
     if(!rtl)continue;
     unsigned bit=1u<<j;
     if(!sample.claim){sample.lpc=pc(c,lseq);sample.span=(lseq-sample.seq)&127;}
     sample.claim|=bit;
     if(!exact)sample.byte|=bit;
     for(int p=0;p<2;p++){
       auto matches=[&](const auto& ld){
         if(!field(ld,0,1)||field(ld,2,1)||field(ld,5,7)!=lseq)return false;
         REQUIRE(field(ld,19,4)==j && field(ld,36,32)==laddr && field(ld,33,2)==lsize);
         return true;
       };
       if(matches(c->__PVT__lb__DOT__lateLoadUOp[p])){
         sample.queued|=bit;
         if(c->__PVT__LS_AGULD_uopStall[p])sample.stall|=bit;
       }
       auto& req=c->__PVT__lsu__DOT__curLd[p];
       if(matches(req)){
         auto ack=c->__PVT__LSU_ldAck[p];
         if((ack&11)==9){
           REQUIRE(((ack>>4)&127)==field(req,19,7) && (ack>>11)==laddr);
           sample.nack|=bit;
         }else{
           sample.admit|=bit;
           auto& slot=c->__PVT__lsu__DOT__LRB_uop[p];
           REQUIRE(field(slot,0,1) && !field(slot,2,1) && field(slot,3,7)==lseq);
           REQUIRE(field(slot,21,32)==laddr && field(slot,19,2)==lsize);
           REQUIRE(field(slot,10,7)==((ent>>41)&127));
           if(field(slot,17,1) && !field(req,1,4) && !field(slot,1,2)
              && !field(u,1,2) && !(ent&0x58))sample.ready|=bit;
         }
       }
     }
   }
 }
 REQUIRE(sample.valid==1 && sample.claim);
 REQUIRE(!(sample.queued&(sample.admit|sample.nack)) && !(sample.admit&sample.nack));
}
static void accepted(VTop_Core* c,unsigned tick) {
 REQUIRE(sample.valid==1 && sample.seq==field(c->branch,21,7));
 const auto& v=sample;
 std::printf("MATCH %u %u %u %u %u %u %u %u %u %u %u %u %u %u\n",tick,v.spc,v.lpc,v.span,v.claim,v.byte,v.queued,v.stall,v.nack,v.admit,v.dual,v.prior,v.ready,v.rival);
}
