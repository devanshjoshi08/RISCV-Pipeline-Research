#pragma once
#include <zstd.h>
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using U=uint32_t;
using U64=uint64_t;
using Bytes=vector<unsigned char>;
struct Op { U literal,match,off,code; };
struct Block { U first,last,start,stop,type,compressed; };
vector<Op> op;
vector<Block> blocks;
extern "C" void extracted(U l,U m,U off,U code){
 assert(m>=3&&off>0&&code<=4);op.push_back({l,m,off,code});
}
extern "C" void completed(U n,U compressed,U mode){
 U offset=blocks.empty()?0:blocks.back().stop;
 U first=blocks.empty()?0:blocks.back().last;
 blocks.push_back({first,U(op.size()),offset,offset+n,mode,compressed});
}
Bytes stdin_data(U max_bytes){
 Bytes x(max_bytes);x.resize(fread(x.data(),1,x.size(),stdin));
 assert(!x.empty());return x;
}
struct Frame {
 Bytes compressed,output;
 Frame(const Bytes& original,int level){
  compressed.resize(ZSTD_compressBound(original.size()));output.resize(original.size());
  size_t c=ZSTD_compress(compressed.data(),compressed.size(),original.data(),original.size(),level);
  assert(!ZSTD_isError(c));compressed.resize(c);
  op.clear();blocks.clear();
  size_t n=ZSTD_decompress(output.data(),output.size(),compressed.data(),compressed.size());
  assert(!ZSTD_isError(n)&&n==original.size()&&output==original);
  assert(!blocks.empty()&&blocks.back().stop==n);
 }
};
struct Census{
 U64 motions=0,literal=0,matched=0,external=0,back=0,self=0,patches=0,exits=0,rep=0,minus1=0,maxindex=0;
 void inspect(const Bytes& y){
  // Affine symbols i*2^35-d encode incoming repeat slot i-1 minus d.
  // Explicit offsets are always below 2^32. A valid block has at most 43690 matches.
  constexpr U64 stride=U64(1)<<35;
  array<U64,3> base={1,4,8};
  for(auto b:blocks){
   U x=b.start;
   array<U64,3> r={stride,2*stride,3*stride};
   auto bind=[&](U64 q)->U64{
    if(q<stride/2)return q;
    auto k=(q+stride/2)/stride;
    assert(k>=1&&k<=3&&k*stride>=q&&k*stride-q<base[k-1]);return base[k-1]-(k*stride-q);
   };
   for(U i=b.first;i<b.last;i++){
    auto [l,m,d,c]=op[i];
    assert(x+l+m<=b.stop);x+=l;
    U64 v=c==0?d:c==4?r[0]-1:r[c-1];rep+=c!=0;minus1+=c==4;
    assert(bind(v)==d&&d<=x);
    if(v>=stride/2){patches++;maxindex=max(maxindex,U64(i-b.first+1));}
    if(c!=1)r={v,r[0],r[c==2?2:1]};
    assert(!memcmp(y.data()+x,y.data()+x-d,m));
    matched+=m;literal+=l;self+=m>d;
    if(x-d<b.start){back++;external+=min(m,b.start-(x-d));}
    x+=m;
   }
   if(b.last>b.first){
    if(any_of(r.begin(),r.end(),[&](auto v){return v>=stride/2;}))exits++;
    base={bind(r[0]),bind(r[1]),bind(r[2])};
   }
   literal+=b.stop-x;motions+=b.last-b.first;
  }
  assert(literal+matched==y.size());
 }
};
