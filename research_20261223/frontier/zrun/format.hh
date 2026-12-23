#pragma once
#include "source.hh"
namespace packed {
// One 16-byte group has at most 14 possible next-link states for a
// length-3 or longer descriptor. A header word also encodes whether the
// match extends to 4+ bytes. Old dictionary references (>1MiB) never
// need to wait for the prior block if block lengths already known.
constexpr U span=1<<20, codes=span+12, stop=13, radix=14;
static_assert((radix+1)*codes<=(1<<24));
struct Entry {U x=0,m=0,word=0;};
U size(Entry e){return e.m==3?3:e.m<21?4:7;}
void store3(unsigned char* p,U x){
 assert(x<(1<<24));
 p[0]=x;p[1]=x>>8;p[2]=x>>16;
}
U load3(const unsigned char* p){return U(p[0])+(U(p[1])<<8)+(U(p[2])<<16);}
void encode(unsigned char* p,Entry e,U next){
 U gap=next==~0u?stop:next-e.x-e.m;
 assert(e.word<codes&&e.m>=3&&e.m<=131072);
 assert(gap<=stop&&(next==~0u||gap<stop));
 if(e.m==3){store3(p,e.word+gap*codes);return;}
 store3(p,e.word+radix*codes);
 p[3]=radix*min(17u,e.m-4)+gap;
 if(e.m>=21)store3(p+4,e.m-21);
}
Entry decode(const unsigned char* p,U x,U& next){
 U z=load3(p);U g=z/codes;U m=3;
 if(g==radix){g=p[3]%radix;m=4+p[3]/radix;if(m==21)m+=load3(p+4);}
 assert(g<=stop&&m<=131072);
 next=g==stop?~0u:x+m+g;return{x,m,z%codes};
}
// Unknown incoming offsets are private slot references. The reorder
// permutation lives at the producing lane. It never requires a replay
// action. Inserting a new decremented value overwrites the departing
// slot. Replaying only the symbolic events in original order suffices.
using Reg=array<U,3>;
struct Rotate {
 struct Val{U offset,slot;};
 array<Val,3> v={Val{0,0},Val{0,1},Val{0,2}};
 U consume(U c,U explicit_d){
  assert(c<=4);
  Val e=c==0?Val{explicit_d,v[2].slot}:c==4?Val{v[0].offset? v[0].offset-1:0,v[2].slot}:v[c-1];
  assert(c!=4||v[0].offset!=1);
  U code=e.offset?e.offset-1:c==4?span+3+3*v[0].slot+e.slot:span+e.slot;
  if(c!=1)v={e,v[0],v[c==2?2:1]};
  return code;
 }
 Reg result(const Reg& in)const{
  Reg r;for(U i=0;i<3;i++)r[i]=v[i].offset?v[i].offset:in[v[i].slot];
  return r;
 }
};
U bind(U z,Reg& r){
 if(z<span)return z+1;
 if(z<span+3)return r[z-span];
 U j=z-span-3;assert(j<9&&j/3!=j%3&&r[j/3]>1);
 return r[j%3]=r[j/3]-1;
}
}
