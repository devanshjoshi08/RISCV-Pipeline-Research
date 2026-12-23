// Compile this translation unit from zrun after stage.py prepares a
// pinned libzstd decoder and the action callback.
#include "work/observe.c"
#include <stdio.h>
#include <stdlib.h>
#define REQUIRE(a) do { if (!(a)) {fprintf(stderr,"failed %d %s\n",__LINE__,#a);abort();} } while (0)
// Valid, nonempty compressed blocks only. Caller handles raw and RLE.
typedef struct {
 ZSTD_DCtx* d;
 const unsigned char* data;
 unsigned bytes, literals, seqHeader, litType, seqType, tree;
 int count;
} LogLane;
void gather_tables(LogLane* z,const LogLane* prev){
 const BYTE* p=z->data;
 U32 code=(p[0]>>2)&3;
 U32 type=p[0]&3;
 U32 header=0,n=0;
 size_t st=0;
 ZSTD_DCtx* d=ZSTD_createDCtx();
 REQUIRE(d&&!ZSTD_isError(ZSTD_decompressBegin(d)));
 z->d=d;d->isFrameDecompression=0;
 if(prev){
  d->LLTptr=prev->d->LLTptr;d->MLTptr=prev->d->MLTptr;d->OFTptr=prev->d->OFTptr;
  d->HUFptr=prev->d->HUFptr;d->fseEntropy=prev->d->fseEntropy;d->litEntropy=prev->d->litEntropy;
 }
 z->litType=type;
 if(type<=1){
  header=code==3?3:code==1?2:1;
  n=type==1?1:header==1?p[0]>>3:header==2?MEM_readLE16(p)>>4:MEM_readLE24(p)>>4;
 }else{
  U32 v=MEM_readLE32(p);
  header=code<=1?3:code+2;
  n=header==3?(v>>14)&1023:header==4?v>>18:(v>>22)+(p[4]<<10);
  if(type==2){
   st=HUF_readDTableX1_wksp(d->entropy.hufTable,p+header,n,d->workspace,sizeof(d->workspace),0);
   REQUIRE(!HUF_isError(st));z->tree=(unsigned)st;
   d->litEntropy=1;d->HUFptr=d->entropy.hufTable;
  }
 }
 z->literals=header+n;
 REQUIRE(z->literals<z->bytes);
 p+=z->literals;
 st=ZSTD_decodeSeqHeaders(d,&z->count,p,z->bytes-z->literals);
 REQUIRE(!ZSTD_isError(st));
 z->seqHeader=(unsigned)st;
 if(z->count){
  unsigned skip=*p<128?1:*p==255?3:2;
  z->seqType=p[skip];d->fseEntropy=1;
 }
}
unsigned entropy_only(LogLane* z,BYTE* temporary,unsigned arbitrary){
 ZSTD_DCtx* d=z->d;
 size_t size=ZSTD_decodeLiteralsBlock(d,z->data,z->bytes,temporary,300000,not_streaming);
 if(size!=z->literals)fprintf(stderr,"mode %u got %zu expected %u size %u %s\n",z->litType,size,z->literals,z->bytes,ZSTD_getErrorName(size));
 REQUIRE(size==z->literals&&d->litSize<=131072);
 if(d->litSize)memmove(temporary,d->litPtr,d->litSize);
 if(z->count){
  seqState_t s;
  size_t skip=z->literals+z->seqHeader;
  int i;
  for(i=0;i<3;i++)s.prevOffset[i]=arbitrary+10000*i;
  REQUIRE(!ERR_isError(BIT_initDStream(&s.DStream,z->data+skip,z->bytes-skip)));
  ZSTD_initFseState(&s.stateLL,&s.DStream,d->LLTptr);
  ZSTD_initFseState(&s.stateOffb,&s.DStream,d->OFTptr);
  ZSTD_initFseState(&s.stateML,&s.DStream,d->MLTptr);
  for(i=z->count;i>0;i--)(void)ZSTD_decodeSequence(&s,ZSTD_lo_isRegularOffset,i==1);
  REQUIRE(BIT_endOfDStream(&s.DStream));
 }
 return (unsigned)d->litSize;
}
