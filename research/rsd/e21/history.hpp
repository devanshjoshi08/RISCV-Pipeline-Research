#pragma once
#include <cstdint>
#include <algorithm>
// Advance using only the current ten bits and the resolved or predicted outcome.
// Mode 0 raw, 1 retain, 2 reconstruct, 3 collapse, 4 fixed split, 5 wrap, 6 reserved, 7 fixed RLE.
inline uint32_t advance(uint32_t h, bool y, unsigned k, unsigned mode, unsigned motif=0){
  const unsigned raw=((h<<1)|unsigned(y))&1023u;
  if(mode==0)return raw;
  const unsigned mask=(1u<<k)-1, lim=1023u>>k;
  const unsigned s=h&mask, t=raw&mask, phase=h>>k;
  if(mode==4)return (((h&1)==y?std::min(phase+1,lim):0)<<k)|t;
  if(mode==7){
    unsigned len=h&31,prior=(h>>5)&15;
    if((h>>9)==y)return unsigned(y)*512+prior*32+std::min(len+1,31u);
    return unsigned(y)*512+std::min(len,15u)*32;
  }
  // Period one or two. Low bits always retain the actual suffix.
  auto matches=[&](unsigned a){
    return a==0 || a==mask || (motif && (a==((0x555u)&mask)||a==((0xaaau)&mask)));
  };
  if(matches(t)){
    if(!matches(s)||mode==3)return t;
    unsigned next=std::min(phase+1,lim);
    if(mode==5)next=(phase+1)&lim;
    return (next<<k)|t;
  }
  if(mode==2&&matches(s)){
    unsigned repeat=(s==0||s==mask)?((h&1)?1023:0):((h&1)?0x155:0x2aa);
    return ((repeat<<1)|y)&1023;
  }
  return raw;
}
