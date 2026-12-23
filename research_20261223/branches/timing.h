#pragma once
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <array>
#include <vector>
#include <deque>
#include <map>
#include <set>
#include <cstdio>
#include <cstring>
#include <string>
#include <iostream>
#include <unordered_map>
using u64 = uint64_t;
using u32 = uint32_t;
struct Timed{
 u64 pc,fields,addr,val,times,avail,cost;
 uint8_t token(unsigned i)const{return fields >> (i*8);}
 uint8_t kind()const{return token(4);}
 bool end()const{return (fields>>48)&1;}
 bool load()const{return (fields>>49)&1;}
 bool store()const{return (fields>>50)&1;}
 bool miss()const{return (fields>>51)&1;}
 bool taken()const{return (fields>>52)&1;}
 bool pred()const{return taken()^miss();}
 u32 f()const{return times >> 32;}
 u32 x()const{return times;}
 u32 ready()const{return avail >> 32;}
 u32 issue()const{return avail;}
};
static_assert(sizeof(Timed)==56);
template<class F> inline void stream(std::string path, F fn){
 FILE *file=fopen(path.c_str(),"rb"); assert(file);
 std::array<Timed, 4096> buf;
 int n=0, pieces=0; u32 f=0;
 while(int count=fread(buf.data(),sizeof(Timed),buf.size(),file)){
  for(int i=0;i<count;i++){
   const auto &e=buf[i];
   assert(e.f()>=f && e.x()>=e.f());
   assert(!e.miss() || e.cost>=e.x()-e.f());
   fn(e,n,pieces);
   n+=e.end(); pieces++; f=e.f();
  }
 }
 assert(feof(file)&&!ferror(file)&&n==2400000&&ftell(file)==long(pieces)*56);
 fclose(file);
}
