#pragma once
#include "b11.h"
namespace b11 {
inline U seed=std::strtoull(std::getenv("B11_SEED"),nullptr,10);
inline U current_draw_key=0;
inline std::array<unsigned,6> counts{};
inline U mix64(U x){
 x ^= x>>30;
 x *= 0xbf58476d1ce4e5b9ULL;
 x ^= x>>27;
 x *= 0x94d049bb133111ebULL;
 return x^(x>>31);
}
inline void phase(U id,unsigned stage){
  auto &q=inflight[id%4096];
  if(q.id!=id||!q.ordinal||(stage!=1&&stage!=2)||seed>1)std::abort();
  current_draw_key=((q.ordinal-1)<<16)|(U(stage)<<12);
  counts.fill(0);
}
inline int draw(unsigned site){
  if(!current_draw_key||site>=counts.size()||counts[site]>=255u)std::abort();
  auto key=current_draw_key|(site<<8)|counts[site]++;
  return int(mix64(mix64(0x851a13ebd5ULL+seed)^key));
}
}
