#pragma once
#include "macro.h"
struct Control{
 u64 pc,target;int n;Type type;bool taken;
 Macro unfold()const{return Macro{.pc=pc,.target=target,.type=type,.taken=taken};}
};
// Expand only control records. Fixed-size x86 inputs may be deliberately
// truncated compressed prefixes. Keep one complete macro for target lookahead.
struct BranchInput{
 vector<Control> ctrl; int count=0,ncond=0,reps=0,self=0;
 void observe(const Macro&a){
   reps+=a.pc==a.target;
   self+=a.type==COND&&a.pc==a.target;
   ncond+=a.type==COND;
   if(a.type!=NONE)ctrl.push_back({a.pc,a.target,count,a.type,a.taken});
   count++;
 }
 BranchInput(string path,int width,int stop){
   if(!width){
    Input in(path,width,stop);
    for(int n=0;n<stop;n++)observe(in.next());
    assert(in.pos==in.bytes.size());
    return;
   }
   assert(width==64||width==512);
   ifstream f(path,ios::binary|ios::ate);
   if(!f)throw runtime_error(path);
   vector<u8> z(f.tellg());f.seekg(0);f.read((char*)z.data(),z.size());assert(f);
   Input in(width);
   in.bytes.resize(1024*1024+width);
   size_t extra=0;
   auto consume=[&](size_t size){
      in.pos=0; size+=extra;
      while(in.pos+2*width<=size && (!stop||count<stop))observe(in.next());
      if(stop&&count==stop)return false;
      extra=size-in.pos;
      assert(extra<size_t(2*width));
      memmove(in.bytes.data(),in.bytes.data()+in.pos,extra);
      return true;
   };
   if(path.ends_with("xz")||path.ends_with("xzprefix")){
     lzma_stream s=LZMA_STREAM_INIT;
     assert(lzma_stream_decoder(&s,UINT64_MAX,0)==LZMA_OK);
     s.next_in=z.data();s.avail_in=z.size();
     for(;;){
      size_t available=in.bytes.size()-extra;
      s.next_out=in.bytes.data()+extra;s.avail_out=available;
      auto ret=lzma_code(&s,LZMA_RUN);
      assert(ret==LZMA_OK||ret==LZMA_STREAM_END);
      if(!consume(available-s.avail_out)||ret==LZMA_STREAM_END||(!s.avail_in&&s.avail_out))break;
     }
     lzma_end(&s);
   }else if(path.ends_with("zstprefix")){
     auto ctx=ZSTD_createDStream();assert(ctx&&!ZSTD_isError(ZSTD_initDStream(ctx)));
     ZSTD_inBuffer source{z.data(),z.size(),0};
     for(;;){
      ZSTD_outBuffer out{in.bytes.data()+extra,in.bytes.size()-extra,0};
      auto prior=source.pos, ret=ZSTD_decompressStream(ctx,&out,&source);
      assert(!ZSTD_isError(ret)&&source.pos>=prior);
      if(!consume(out.pos)||(source.pos==source.size&&out.pos<out.size))break;
     }
     ZSTD_freeDStream(ctx);
   }else{
     z_stream s{};assert(inflateInit2(&s,31)==Z_OK);
     s.next_in=z.data();s.avail_in=z.size();assert(s.avail_in==z.size());
     for(;;){
      size_t available=in.bytes.size()-extra;
      s.next_out=in.bytes.data()+extra;s.avail_out=available;
      auto ret=inflate(&s,Z_NO_FLUSH);
      assert(ret==Z_OK||ret==Z_STREAM_END||(ret==Z_BUF_ERROR&&!s.avail_in));
      if(!consume(available-s.avail_out)||ret==Z_STREAM_END||(!s.avail_in&&s.avail_out))break;
     }
     inflateEnd(&s);
   }
   assert(count>0&&(!stop||count==stop));
 }
};
