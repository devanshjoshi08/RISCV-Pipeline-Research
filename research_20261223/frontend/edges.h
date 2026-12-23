#pragma once
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <vector>
#include <iostream>
#include <algorithm>
#include <array>
#include <stdexcept>
#include <string>
#include <map>
#include <cstring>
#include <unordered_map>
#include <unordered_set>
#include <fstream>
#include <bit>
using u64=uint64_t;
using u32=uint32_t;
using u8=uint8_t;
enum Kind:u8 {JMP,IJMP,COND,CALL,ICALL,RET,OTHER,NONE};
struct Edge {u64 pc,next,start;u32 id;u8 kind,taken,broken,pad;};
static_assert(sizeof(Edge)==32);
inline u64 mix(u64 x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
inline std::vector<Edge> read_edges(const char* file){
    std::ifstream f(file,std::ios::binary|std::ios::ate);
    if(!f||f.tellg()<=0||static_cast<size_t>(f.tellg())%sizeof(Edge))throw std::runtime_error(file);
    std::vector<Edge> a(f.tellg()/sizeof(Edge));f.seekg(0);
    if(!f.read(reinterpret_cast<char*>(a.data()),a.size()*sizeof(Edge)))throw std::runtime_error("short file");
    return a;
}
