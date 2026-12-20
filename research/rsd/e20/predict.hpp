#pragma once
#include <cstdint>
#include <algorithm>
#include <array>
#include "../compact/tage.hpp"
using U=uint32_t;
using H=uint64_t;
using B=uint8_t;
inline void sat2(B &v,bool y){ if(y) v+=v<3; else v-=v>0; }
struct Direct{
  B dir[2048]; U mask;
  Direct(U m=0):mask(m){std::fill_n(dir,2048,2);}
  U idx(U p,H h)const{return ((p>>2)^((h&mask)<<1))&2047;}
  bool predict(U p,H h)const{return dir[idx(p,h)]>=2;}
  void train(U p,H h,bool y){sat2(dir[idx(p,h)],y);}
};
struct Hybrid{
  B l[512],g[1024],c[512];
  Hybrid(){std::fill_n(l,512,2);std::fill_n(g,1024,2);std::fill_n(c,512,1);}
  bool predict(U p,H h)const{U i=(p>>2)&511,j=((p>>2)^h)&1023;return (c[i]>=2?g[j]:l[i])>=2;}
  void train(U p,H h,bool y){
    U i=(p>>2)&511,j=((p>>2)^h)&1023;
    bool a=l[i]>=2,b=g[j]>=2;
    if(a!=b)sat2(c[i],b==y);
    sat2(l[i],y);sat2(g[j],y);
  }
};
struct Tag10:CompactTage {
  bool predict(U p,H h)const{return CompactTage::predict(p,h&1023);}
  void train(U p,H h,bool y){CompactTage::train(p,h&1023,y);}
};
// For each PC, two independent contexts for the two possible prior signs.
// All three hashes use only the PC, history and a possible direction input.
// 512x2 + 3x1024 = 4096 bits.
struct Quorum{
  B base[512],bits[3][1024]{};
  unsigned mode,policy;
  Quorum(unsigned a=0,unsigned b=0):mode(a),policy(b){std::fill_n(base,512,2);}
  struct Read{U id,addr[3]; bool bias,weak; U votes,need,pattern;};
  Read read(U pc,H h)const {
    U w=pc>>2; h&=1023;
    U id=(w^(w>>9)^(w>>18))&511;
    bool bias=base[id]>=2,weak=base[id]==1||base[id]==2;
    Read r{id,{},bias,weak,0,3,0};
    if(mode&1)r.need=weak?2:3;
    if(mode&2)r.need=2;
    U a=h,b=h,c=h;
    if(mode&4){a&=7;b&=63;}
    U sign=(mode&8)&&bias?1:0;
    r.addr[0]=(w^(w>>10)^a^(sign*517))&1023;
    r.addr[1]=(w^(w>>6)^(w>>16)^(b<<3)^(b>>7)^(sign*330))&1023;
    r.addr[2]=(w^(w>>8)^(w>>19)^(c<<7)^(c>>3)^(sign*153))&1023;
    for(int j=0;j<3;j++) {
      bool v=bits[j][r.addr[j]];
      if(mode&16)v=v!=bias; // absolute instead of relative
      r.pattern|=U(v)<<j;
      r.votes+=v;
    }
    return r;
  }
  bool predict(U p,H h)const {auto r=read(p,h); return r.bias^(r.votes>=r.need);}
  void train(U p,H h,bool y) {
    auto r=read(p,h);
    bool want=r.bias!=y, active=r.votes>=r.need;
    if(!(policy&1)||!want||!active) sat2(base[r.id],y);
    if(want!=active||((policy&2)&&want)||((policy&4)&&!want)){
      U start=((p>>4)^U(h>>2))&3;
      if(start==3)start=0;
      U n=r.votes;
      for(int k=0;k<3;k++){
        U j=(start+k)%3;
        if(((r.pattern>>j)&1)==want)continue;
        bits[j][r.addr[j]]=(mode&16)?y:want;
        if(want){++n;if((policy&8)&&n>=r.need)break;}
        else {--n;if(!(policy&4)&&n<r.need)break;}
      }
    }
  }
};
