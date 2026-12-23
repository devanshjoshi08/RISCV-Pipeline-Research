// Replay DPC4 architectural names and compare effective producer sets of supplied register edits.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <cstring>
#include <string>
#include "../interactions/aliases/gpr.hh"
using u8=uint8_t;
using u64=uint64_t;
struct Instr{u64 pc;u8 branch,taken,dst[2],src[4];u64 addresses[6];};
static_assert(sizeof(Instr)==64);
struct Producers {
 unsigned w[32]{};int n=0;
 void add(unsigned x){if(x&&std::find(w,w+n,x)==w+n){assert(n<32);w[n++]=x;}}
 bool operator==(const Producers&o)const{
    if(n!=o.n)return false;
    for(int i=0;i<n;i++)if(std::find(o.w,o.w+o.n,w[i])==o.w+o.n)return false;
    return true;
 }
};
template<size_t N>bool has(const u8(&r)[N],int id){return std::find(r,r+N,id)!=r+N;}
bool other(const Instr&i){for(auto r:i.src)if(r&&r!=6&&r!=25&&r!=26)return true;return false;}
int classify(const Instr&i){
 bool sp=has(i.src,6),ip=has(i.src,26),fl=has(i.src,25),o=other(i),dst=has(i.dst,6);
 if(!has(i.dst,26))return i.branch?8:7;
 if(!sp&&!fl&&!o)return 0;
 if(!sp&&!ip&&!fl&&o)return 1;
 if(!sp&&ip&&!dst&&(fl||o))return 2;
 if(sp&&ip&&dst&&!fl)return o?4:3;
 if(sp&&!ip&&dst)return 5;
 return 6;
}
void fold(Instr&i){
 if(!has(i.dst,6))return;
 bool mem=false;for(auto a:i.addresses)mem|=a!=0;
 if(i.branch||has(i.dst,26)||mem||!other(i))for(auto &r:i.dst)if(r==6)r=0;
}
struct Alias {
 // Dynamic defining instruction IDs by v1 register, by merged parent and by byte.
 unsigned raw[256]{},parent[256]{},lane[256][8]{};
 void consume(const Instr&i,Producers&plain,Producers&renamed,Producers&exact){
   for(u8 r:i.src)if(r){
     auto [id,read_mask,write_mask]=pin_alias::id(r);
     plain.add(raw[r]);renamed.add(parent[id]);
     for(unsigned b=0;b<8;b++)if(read_mask&(1u<<b))exact.add(lane[id][b]);
   }
 }
 void update(const Instr&i,unsigned n){
    for(u8 r:i.dst)if(r){
       auto [id,read_mask,write_mask]=pin_alias::id(r);
       raw[r]=n;parent[id]=n;
       for(unsigned b=0;b<8;b++)if(write_mask&(1u<<b))lane[id][b]=n;
    }
 }
};
int main(int argc,char**argv){
 assert(argc==6);
 auto *base=std::fopen(argv[1],"rb"),*variant=std::fopen(argv[2],"rb"),*out=std::fopen(argv[3],"wb");
 assert(base&&variant&&out);
 unsigned first=std::atoi(argv[4]);std::string mode=argv[5];
 bool seen[256]{},written[256]{};unsigned n=0,changed_class=0,diff_raw=0,diff_parent=0,diff_byte=0,first_split=0,reads=0,first_mismatch=0;
 Alias orig{},mapped{};
 u8 nseen=0,nwritten=0;Instr a{},b{};
 while(std::fread(&a,sizeof(a),1,base)){
   assert(std::fread(&b,sizeof(b),1,variant)==1);
   assert(!std::memcmp(&a,&b,10)&&!std::memcmp(a.addresses,b.addresses,sizeof(a.addresses)));
   if(mode!="full")assert(!std::memcmp(a.dst,b.dst,2));
   changed_class+=classify(a)!=classify(b);
   if(n>=first){
     fold(a);fold(b);
     Producers raw,parent,exact,actual,dummy1,dummy2;
     orig.consume(a,raw,parent,exact);mapped.consume(b,actual,dummy1,dummy2);
     if(!(actual==raw))diff_raw++;
     if(!(actual==parent))diff_parent++;
     if(!(actual==exact)){diff_byte++;if(!first_mismatch)first_mismatch=n+1;}
     if(!(parent==exact)&&!first_split)first_split=n+1;
     reads+=exact.n;
     for(auto x:b.src)if(x&&!seen[x]){seen[x]=true;nseen++;}
     for(auto x:b.dst)if(x){
       if(!seen[x]){seen[x]=true;nseen++;}
       if(!written[x]){written[x]=true;nwritten++;}
     }
     orig.update(a,n+1);mapped.update(b,n+1);
   }
   assert(std::fwrite(&nseen,1,1,out)==1);n++;
 }
 assert(std::fgetc(variant)==EOF&&std::feof(base)&&std::fclose(out)==0);
 std::printf("%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",n,nseen,nwritten,changed_class,diff_raw,diff_parent,diff_byte,first_split,reads,first_mismatch);
}
