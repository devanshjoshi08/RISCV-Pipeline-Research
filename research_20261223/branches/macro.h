#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cmath>
#include <climits>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
#include <zlib.h>
#include <zstd.h>
#include <lzma.h>

using u8=uint8_t;
using u32=uint32_t;
using u64=uint64_t;
using namespace std;
static inline u64 scramble(u64 x) {
  x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
  x=(x^(x>>27))*0x94d049bb133111ebULL;
  return x^(x>>31);
}
enum Type:u8{JMP,IJMP,COND,CALL,ICALL,RET,OTHER,NONE};
struct Macro{
 u64 pc=0,target=0,addr=0;
 u64 value[8]={};
 u8 nout=0,dst[8]={};
 Type type=NONE;
 bool taken=false,load=false;
};
struct Input{
 vector<u8> bytes;
 size_t pos=0;
 int width;
 explicit Input(int width_):width(width_){} // Streaming branch_io.h fills complete records.
 // Prefix decoding: only fully decompressed records are used.
 Input(string path,int w,int count):width(w){
   ifstream f(path,ios::binary|ios::ate);
   if(!f)throw runtime_error(path);
   vector<u8> z(f.tellg());f.seekg(0);f.read((char*)z.data(),z.size());assert(f);
   size_t outsize=w?size_t(count+1)*w:128ULL<<20;
   bytes.resize(outsize);
   if(path.ends_with("xz")){
     lzma_stream s=LZMA_STREAM_INIT;
     assert(lzma_stream_decoder(&s,UINT64_MAX,0)==LZMA_OK);
     s.next_in=z.data();s.avail_in=z.size();
     s.next_out=bytes.data();s.avail_out=bytes.size();
     auto ret=lzma_code(&s,LZMA_RUN);
     assert(ret==LZMA_OK||ret==LZMA_STREAM_END);
     bytes.resize(s.total_out);lzma_end(&s);
   }else if(path.ends_with("zstprefix")){
     auto ctx=ZSTD_createDStream();assert(ctx);
     auto ret=ZSTD_initDStream(ctx);assert(!ZSTD_isError(ret));
     ZSTD_inBuffer in{z.data(),z.size(),0}; ZSTD_outBuffer out{bytes.data(),bytes.size(),0};
     while(in.pos<in.size&&out.pos<out.size){
       auto old=in.pos; auto r=ZSTD_decompressStream(ctx,&out,&in);
       assert(!ZSTD_isError(r)&&in.pos>=old);
     }
     bytes.resize(out.pos);ZSTD_freeDStream(ctx);
   }else{
     z_stream s{};assert(inflateInit2(&s,31)==Z_OK);
     s.next_in=z.data();s.avail_in=z.size();
     s.next_out=bytes.data();s.avail_out=bytes.size();
     auto ret=inflate(&s,Z_NO_FLUSH);
     assert(ret==Z_OK||ret==Z_STREAM_END);
     if(!w)assert(ret==Z_STREAM_END);
     bytes.resize(s.total_out);inflateEnd(&s);
   }
   if(w)assert(bytes.size()==outsize);
 }
 template<class T>T read(){
  T v;assert(pos+sizeof(T)<=bytes.size());memcpy(&v,bytes.data()+pos,sizeof(T));pos+=sizeof(T);return v;
 }
 Macro next(){
   Macro a;
   if(width==0){
    a.pc=read<u64>();auto op=read<u8>();assert(op<12&&op!=8);
    static constexpr Type types[]={NONE,NONE,NONE,COND,JMP,IJMP,NONE,NONE,NONE,CALL,ICALL,RET};
    a.type=types[op];a.load=op==1;
    if(op==1||op==2){a.addr=read<u64>();pos+=2+(op==2);}
    if(a.type!=NONE){auto t=read<u8>();assert(t<2&&(t||op==3));a.taken=t;a.target=t?read<u64>():a.pc+4;}
    auto ns=read<u8>();pos+=ns;
    a.nout=read<u8>();assert(a.nout<=8);
    for(int k=0;k<a.nout;k++)a.dst[k]=read<u8>();
    for(int k=0;k<a.nout;k++){a.value[k]=read<u64>();if(a.dst[k]>=32&&a.dst[k]<64)pos+=8;}
   }else{
    assert(pos+width+8<=bytes.size());
    auto p=bytes.data()+pos;
    memcpy(&a.pc,p,8);memcpy(&a.target,p+width,8);
    assert(p[8]<2&&p[9]<2);
    bool ws=false,wi=false,rs=false,ri=false,rf=false,ro=false;
    for(int j=10;j<12;j++){
      int r=p[j];ws|=r==6;wi|=r==26;
      if(r&&r!=26){a.dst[a.nout++]=r;}
    }
    for(int j=12;j<16;j++){
     int r=p[j];rs|=r==6;ri|=r==26;rf|=r==25;ro|=r&&r!=6&&r!=25&&r!=26;
    }
    if(width==512&&(p[121]&1)){assert(p[120]<=7);a.type=Type(p[120]);}
    else if(wi){
     if(!rs&&!rf&&!ro)a.type=JMP;
     else if(!rs&&!ri&&!rf&&ro)a.type=IJMP;
     else if(!rs&&ri&&!ws&&(rf||ro))a.type=COND;
     else if(rs&&ri&&ws&&!rf)a.type=ro?ICALL:CALL;
     else if(rs&&!ri&&ws)a.type=RET;else a.type=OTHER;
    }
    a.taken=a.type!=NONE&&(a.type==COND||a.type==OTHER?p[9]:true);
    memcpy(&a.addr,p+32,8);a.load=a.addr;
    if(a.load&&width==512&&a.nout&&p[112]>0&&p[112]<=8)memcpy(&a.value[0],p+128,p[112]);
    pos+=width;
   }
   assert(a.pc);
   return a;
 }
};
