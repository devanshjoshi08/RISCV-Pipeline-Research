#pragma once
#include <cassert>
#include <vector>
#include <cstdio>
#include <algorithm>
#include <cstdint>
using U=uint32_t;
struct Life {
 U pc,word,rd,dest,tagA,tagB,fu;
 U rn,ex,wb,lane,a,b,value,epoch;
};
struct Retired{Life life;U retire,redirect,count;};
inline bool alu(U w){
 U o=w&127;
 return o==19 || (o==51 && (!(w>>25)||w>>25==32)) || o==23 || o==55;
}
inline bool scalar(const Life& t){
 return t.rd&&t.fu==0&&t.dest<64&&alu(t.word);
}
