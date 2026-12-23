// Change only logical SIMD register names at dead-value boundaries.
// The physical assignment is always a permutation of the same 32 names.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <zlib.h>
using Word=std::uint32_t;
using Byte=std::uint8_t;
using Wide=std::uint64_t;
bool simd(Byte b){return b>=32&&b<64;}
Word bit(Byte b){return simd(b)?Word(1)<<(b-32):0;}
struct Record{Word srcOff,dstOff,src,dst,live;Byte ns,nd;};
struct Totals{Wide conflicts=0,renamed=0,srcReplaced=0,dstReplaced=0,reads=0,writes=0,live=0;unsigned peak=0;};
int main(int argc,char**argv){
 assert(argc==3);
 gzFile f=gzopen(argv[1],"rb");assert(f);gzbuffer(f,1<<18);
 std::vector<Byte> data;
 while(true){
   auto sz=data.size();data.resize(sz+(1<<20));
   int n=gzread(f,data.data()+sz,1<<20);assert(n>=0);data.resize(sz+n);
   if(n==0)break;
 }
 assert(gzeof(f)&&gzclose(f)==Z_OK);
 std::vector<Record> records;records.reserve(2400000);Word p=0;
 while(p<data.size()){
   p+=8;auto kind=data.at(p++);assert(kind<=11&&kind!=8);
   if(kind==1||kind==2)p+=8+2+(kind==2);
   else if((kind>=3&&kind<=5)||kind>=9){auto taken=data.at(p++);assert(taken<2);p+=taken*8;}
   Record r{};r.ns=data.at(p++);r.srcOff=p;
   for(unsigned k=0;k<r.ns;k++){auto reg=data.at(p++);assert(reg<=65);r.src|=bit(reg);}
   r.nd=data.at(p++);r.dstOff=p;
   for(unsigned k=0;k<r.nd;k++){
      auto reg=data.at(p++);assert(reg<=65);
      assert(!(r.dst&bit(reg)));r.dst|=bit(reg);
   }
   p+=8*(r.nd+std::popcount(r.dst));records.push_back(r);
 }
 assert(p==data.size()&&records.size()==2400000);
 Word live=~Word(0);
 for(auto it=records.rbegin();it!=records.rend();++it){it->live=live;live=(live&~it->dst)|it->src;}
 std::array<Byte,32> map{};
 std::array<Wide,32> logical{},assigned{};
 for(unsigned i=0;i<32;i++){map[i]=i;logical[i]=assigned[i]=i+1;}
 Totals stats[2]{};
 unsigned seq=0;
 for(auto&r:records){
   auto &q=stats[seq>=400000];++seq;
   for(unsigned k=0;k<r.ns;k++){
     Byte& reg=data[r.srcOff+k];if(!simd(reg))continue;
     auto d=reg-32,physical=int(map[d]);
     assert(logical[d]==assigned[physical]);++q.reads;
     q.srcReplaced+=d!=physical;reg=32+physical;
   }
   Word overlap=r.src&r.dst;
   Word available=~(r.live|r.src|r.dst);
   q.conflicts+=std::popcount(overlap);q.live+=std::popcount(r.live);
   q.peak=std::max(q.peak,unsigned(std::popcount(r.live)));
   while(overlap&&available){
     unsigned d=std::countr_zero(overlap),victim=std::countr_zero(available);
     std::swap(map[d],map[victim]);++q.renamed;
     available&=available-1;overlap&=overlap-1;
   }
   for(unsigned k=0;k<r.nd;k++){
     Byte& reg=data[r.dstOff+k];if(!simd(reg))continue;
     auto d=reg-32,physical=int(map[d]);
     logical[d]=assigned[physical]=(Wide(seq)<<8)|k;++q.writes;
     q.dstReplaced+=d!=physical;reg=32+physical;
   }
 }
 Word used=0;
 for(unsigned d=0;d<32;d++){
   assert(logical[d]==assigned[map[d]]);
   used|=Word(1)<<map[d];
 }
 assert(used==~Word(0));
 f=gzopen(argv[2],"wb1");assert(f);gzbuffer(f,1<<18);
 auto wrote=gzwrite(f,data.data(),unsigned(data.size()));assert(wrote==int(data.size()));
 assert(gzclose(f)==Z_OK);
 std::cout<<"roi,reads,writes,conflicts,freshened,src_names_changed,dst_names_changed,summed_live,peak_live\n";
 for(int s=0;s<2;s++){
   auto&q=stats[s];std::cout<<s<<","<<q.reads<<","<<q.writes<<","<<q.conflicts<<","<<q.renamed<<","<<q.srcReplaced<<","<<q.dstReplaced<<","<<q.live<<","<<q.peak<<"\n";
 }
}
